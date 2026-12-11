"""Generate local review-only trials from checksum-verified Tamil pilot PCM."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import parselmouth
import scipy
from scipy.signal import stft
import soundfile as sf

from audit_edge_noise import measure
from audit_loudness import WEB, analyze, meter

TRIALS = {"tam-001": (80, 40), "tam-002": (100, 40)}
RAMP_MS = 10


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(url, expected):
    relative = Path(url)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe source path")
    path = (WEB / relative).resolve()
    if not path.is_relative_to(WEB) or sha(path) != expected:
        raise ValueError(f"Source checksum mismatch: {url}")
    return path


def pcm(path):
    with sf.SoundFile(path) as wav:
        if (wav.format, wav.subtype, wav.channels, wav.samplerate) != ("WAV", "PCM_16", 1, 44100):
            raise ValueError("Expected mono 44.1 kHz PCM16 WAV")
        data = wav.read(dtype="int16")
    if not data.size:
        raise ValueError("Empty WAV")
    return data


def cleanup(data, start, end, ramp):
    if data.ndim != 1 or data.dtype != np.int16:
        raise ValueError("Expected mono PCM16 samples")
    if not all(type(value) is int for value in (start, end, ramp)):
        raise ValueError("Expected integer sample indices")
    if not 2 <= ramp <= start < end <= len(data)-ramp:
        raise ValueError("Invalid protected interval or ramp")
    result = data.copy()
    fade = (1-np.cos(np.linspace(0, np.pi, ramp)))/2
    result[:start-ramp] = 0
    result[start-ramp:start] = np.rint(data[start-ramp:start] * fade)
    result[end:end+ramp] = np.rint(data[end:end+ramp] * fade[::-1])
    result[end+ramp:] = 0
    return result


def tracks(signal, rate):
    sound = parselmouth.Sound(signal, sampling_frequency=rate)
    pitch = sound.to_pitch(time_step=.01, pitch_floor=75, pitch_ceiling=500)
    formants = sound.to_formant_burg(time_step=.01)
    result = []
    for time, f0 in zip(pitch.xs(), pitch.selected_array["frequency"]):
        if not f0:
            continue
        values = [formants.get_value_at_time(n, time) for n in (1, 2, 3)]
        result.append(dict(ms=round(time*1000, 2), f0_hz=round(float(f0), 1),
                           formants_hz=[round(v, 1) if np.isfinite(v) else None for v in values]))
    return result


def spectrum(signal, rate, seconds, max_hz):
    window = round(rate*seconds)
    hop = round(rate*.005)
    hz, _, values = stft(signal, rate, nperseg=window, noverlap=window-hop)
    levels = np.rint(np.clip(20*np.log10(np.maximum(abs(values[hz <= max_hz]), 1e-6)), -100, -20))
    return dict(hop_ms=hop/rate*1000, max_hz=max_hz, bins_db=levels.astype(int).T.tolist())


def metrics(path, data, rate):
    values = analyze(data[:, None].astype(np.float64)/32768, rate)
    values.update(meter(path, len(data)/rate))
    return values


def generate(out):
    pack = json.loads((WEB / "data/packs/tam-in-pilot.json").read_text(encoding="utf-8"))
    inputs = []
    for category in pack["categories"]:
        for item in category["items"]:
            if item["id"] not in {f"tam-{n:03}" for n in range(1, 7)}:
                raise ValueError("Unexpected token ID")
            original = source(item["audio"]["originalPath"], item["processing"]["original_sha256"])
            normalized = source(item["audio"]["normalizedPath"], item["processing"]["processed_sha256"])
            pcm(original)
            inputs.append((item, original, normalized, pcm(normalized)))
    out.mkdir(parents=True, exist_ok=True)
    records = []
    for item, original, normalized, data in inputs:
        token = item["id"]
        rate = sf.info(normalized).samplerate
        signal = data.astype(np.float64)/32768
        edge = measure(signal, rate)
        row = dict(id=token, word=item["orthography"], attribution=item["attribution"], edge=edge,
                   original=dict(path="../"+item["audio"]["originalPath"][2:], sha256=sha(original)),
                   baseline=dict(path="../"+item["audio"]["normalizedPath"][2:], sha256=sha(normalized)),
                   sample_rate=rate, confidence="Low; quiet regions may contain speech or breath.",
                   estimate="Possible edge intervals outside 20 ms activity gate; not speech boundaries.",
                   possible_edge_intervals_ms=[[0, edge["first_gate_ms"]],
                                              [edge["last_gate_end_ms"], len(data)/rate*1000]],
                   pitch_formants=tracks(signal, rate))
        diagnostic = dict(duration_ms=len(data)/rate*1000, energy_dbfs=edge["frame_rms_dbfs"],
                          waveform=[[round(float(s.min()), 5), round(float(s.max()), 5)]
                                    for s in np.array_split(signal, 600)],
                          spectra=[spectrum(signal, rate, .008, 8000), spectrum(signal, rate, .04, 4000)])
        if token in TRIALS:
            lead, tail = TRIALS[token]
            ramp = round(rate*RAMP_MS/1000)
            start, end = round(rate*lead/1000), len(data)-round(rate*tail/1000)
            candidate = cleanup(data, start, end, ramp)
            residue = data.astype(np.int32)-candidate
            protected = data[start:end].astype("<i2").tobytes()
            row.update(protected_samples=[start, end], ramp_samples=ramp,
                       protected_pcm_sha256=hashlib.sha256(protected).hexdigest(),
                       treatment="Experimental only. Wide margin around burst and decay; preserve original time axis.")
            diagnostic["protected_ms"] = [start/rate*1000, end/rate*1000]
            for key, samples in (("candidate", candidate), ("leading", residue[:start]), ("trailing", residue[end:])):
                path = out / f"{token}-{key}.wav"
                sf.write(path, samples.astype(np.int16), rate, subtype="PCM_16")
                decoded = pcm(path)
                if not np.array_equal(decoded, samples):
                    raise ValueError(f"PCM round-trip failed: {path.name}")
                row[key] = dict(path=f"generated/{path.name}", sha256=sha(path),
                                measurements=metrics(path, decoded, rate))
            row["baseline"]["measurements"] = metrics(normalized, data, rate)
        name = f"{token}-diagnostic.json"
        (out / name).write_text(json.dumps(diagnostic, allow_nan=False), encoding="utf-8")
        row["diagnostic"] = f"generated/{name}"
        records.append(row)
    report = dict(method="Unity gain; half-cosine edge ramps; no time shift; residue is source minus candidate.",
                  candidate_b="Skipped: no defensible stationary noise-only region.",
                  versions=dict(numpy=np.__version__, scipy=scipy.__version__, soundfile=sf.__version__,
                                parselmouth=parselmouth.__version__, praat=parselmouth.PRAAT_VERSION),
                  records=records)
    temporary = out / "review.json.tmp"
    temporary.write_text(json.dumps(report, allow_nan=False, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    temporary.replace(out / "review.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=WEB / "qa/generated")
    generate(parser.parse_args().output)

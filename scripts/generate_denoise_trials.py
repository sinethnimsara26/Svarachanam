"""Review-only FFT denoising trials; never overwrites training audio.
Run after generate_edge_qa.py; integrate denoise_review.json into QA UI.
"""
import argparse
import hashlib
import json
from math import gcd
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.io.wavfile import write as write_wav
from scipy.signal import correlate, correlation_lags, resample_poly
import soundfile as sf

RATE = 44100
# Fixed generic white-noise prior; NOT an independently identified noise profile.
TRIALS = {"fft_moderate": (12, -55), "fft_strong": (24, -48)}
IDS = ("tam-001", "tam-002")
DFN_SHA256 = "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fft_trial(data, reduction, floor):
    """Return aligned, finite, length-preserving float candidate and evidence."""
    x = np.asarray(data, dtype=np.float64)
    if x.ndim != 1 or x.size < RATE // 10 or not np.isfinite(x).all() or not np.any(x) or np.max(np.abs(x)) > 1:
        raise ValueError("Expected finite, nonzero, mono audio in [-1,1], >=100 ms")
    pad = RATE // 4
    with tempfile.TemporaryDirectory() as d:
        inp, out = Path(d)/"input.wav", Path(d)/"output.wav"
        sf.write(inp, np.pad(x, pad), RATE, subtype="FLOAT")
        spec = f"afftdn=nr={reduction}:nf={floor}:nt=w:tn=0"
        cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", str(inp), "-af", spec, "-c:a", "pcm_f32le", str(out)]
        subprocess.run(cmd, check=True, capture_output=True, timeout=30)
        y, rate = sf.read(out, dtype="float64")
    if rate != RATE or y.ndim != 1 or not np.isfinite(y).all():
        raise ValueError("Invalid filter output")
    aligned, evidence = align(x, y, pad)
    return aligned, dict(filter=spec, **evidence)


def align(x, y, pad, rate=RATE):
    if y.ndim != 1 or not np.isfinite(y).all() or not np.any(y):
        raise ValueError("Invalid enhancement output")
    # Bound alignment search; record rather than silently assume filter latency.
    corr = correlate(y, x, mode="full", method="fft")
    lags = correlation_lags(len(y), len(x), mode="full")
    valid = (lags >= pad - rate//10) & (lags <= pad + rate//10) & (lags >= 0) & (lags+len(x) <= len(y))
    if not valid.any():
        raise ValueError("Cannot align candidate within padded output")
    start = int(lags[valid][np.argmax(corr[valid])])
    aligned = y[start:start+len(x)]
    similarity = float(np.dot(x, aligned) / (np.linalg.norm(x)*max(np.linalg.norm(aligned), 1e-15)))
    if similarity < .8:
        raise ValueError(f"Unreliable alignment: correlation {similarity:.3f}")
    # Unity gain unless headroom requires attenuation; never hard clip.
    peak = np.max(np.abs(aligned))
    gain = min(1., 10**(-1.5/20)/max(peak, 1e-15))
    aligned = aligned*gain
    return aligned, dict(delay_samples=start-pad, similarity=similarity, gain=float(gain), padding_samples=pad)


def deepfilter_trial(x, binary, attenuation_db=18, *, rate=RATE):
    """Run the pinned offline CLI on a padded 48 kHz copy."""
    if attenuation_db not in (18, 30, 45):
        raise ValueError("Unsupported review attenuation limit")
    x = np.asarray(x, dtype=np.float64)
    if not isinstance(rate, int) or not 8000 <= rate <= 192000 or x.ndim != 1 or len(x) < rate // 10 or not np.isfinite(x).all() or not np.any(x) or np.max(np.abs(x)) > 1:
        raise ValueError("Expected finite, nonzero mono audio at a supported sample rate")
    pad = rate // 4
    divisor = gcd(rate, 48000)
    up, down = 48000 // divisor, rate // divisor
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        inp = work / "input.wav"
        output = work / "enhanced"
        sf.write(inp, resample_poly(np.pad(x, pad), up, down), 48000, subtype="PCM_16")
        flags = ["--compensate-delay", "--atten-lim-db", str(attenuation_db), "--output-dir", str(output)]
        subprocess.run([str(binary), *flags, str(inp)], check=True, capture_output=True, timeout=45)
        files = list(output.glob("*.wav"))
        if len(files) != 1:
            raise ValueError("Expected one offline enhancement output")
        y, work_rate = sf.read(files[0], dtype="float64")
    if work_rate != 48000 or y.ndim != 1 or np.any((y <= -1) | (y >= 32767/32768)):
        raise ValueError("Unexpected DeepFilterNet output rate, channels or clipping")
    aligned, evidence = align(x, resample_poly(y, down, up), pad, rate)
    return aligned, dict(model="DeepFilterNet3 embedded", attenuation_limit_db=attenuation_db,
                         cli_delay_compensated=True, work_rate_hz=48000,
                         resampling=f"SciPy polyphase {up}/{down} and {down}/{up}",
                         **evidence)


def comparison(x, y, original_tracks, candidate_tracks, voiced_start_ms):
    from audit_loudness import db, power
    from audit_nasal_noise import window

    residual = x-y
    windows = {}
    for name, lo, hi in (
        ("early", 100, int(voiced_start_ms)-30),
        ("voiced_transition", int(voiced_start_ms), int(voiced_start_ms)+250),
        ("tail", len(x)*1000/RATE-100, len(x)*1000/RATE),
    ):
        start, end = round(lo*RATE/1000), round(hi*RATE/1000)
        hop = RATE // 50
        envelope = []
        for frame in range(start, end-hop+1, hop):
            before, after = (window(signal[frame:frame+hop], RATE) for signal in (x, y))
            envelope.append({"start_sample": frame,
                             "rms_dbfs": [before["rms_dbfs"], after["rms_dbfs"]],
                             "band_fractions": [before["band_fractions"], after["band_fractions"]]})
        windows[name] = dict(samples=[start, end], baseline=window(x[start:end], RATE),
                             candidate=window(y[start:end], RATE),
                             residue=window(residual[start:end], RATE), envelope_20ms=envelope)
    before = {frame["ms"]: frame for frame in original_tracks}
    after = {frame["ms"]: frame for frame in candidate_tracks}
    pairs = [(before[ms], after[ms]) for ms in before.keys() & after.keys()]
    metrics = {}
    for index in range(4):
        a = [row["f0_hz"] if index == 0 else row["formants_hz"][index-1] for row, _ in pairs]
        b = [row["f0_hz"] if index == 0 else row["formants_hz"][index-1] for _, row in pairs]
        delta = [abs(i-j) for i,j in zip(a,b) if i is not None and j is not None]
        metrics[("f0","f1","f2","f3")[index]] = float(np.median(delta)) if delta else None
    return dict(windows=windows, full_residue_rms_dbfs=db(power(residual)),
                shared_voiced_frames=len(pairs), median_absolute_track_delta_hz=metrics)


def write_trial(out, token, key, x, baseline_pcm, baseline_tracks, y, evidence):
    from generate_edge_qa import metrics, pcm, tracks

    p = out/f"{token}-{key}.wav"
    sf.write(p, y, RATE, subtype="PCM_16")
    actual = pcm(p)
    if len(actual) != len(x) or not np.any(actual) or np.array_equal(actual, baseline_pcm):
        raise ValueError("Candidate unchanged or wrong length")
    measurement = metrics(p, actual, RATE)
    true_peak = measurement["true_peak_dbtp"]
    if true_peak is None:
        raise ValueError("No usable true-peak measurement")
    if true_peak > -1.5:
        correction = 10**((-1.6-true_peak)/20)
        evidence["gain"] *= correction
        sf.write(p, y*correction, RATE, subtype="PCM_16")
        actual = pcm(p)
        measurement = metrics(p, actual, RATE)
    if measurement["true_peak_dbtp"] is None or measurement["true_peak_dbtp"] > -1.5:
        raise ValueError("True peak above review ceiling")
    residue = x - actual.astype(np.float64)/32768
    # FLOAT avoids clipping the signed difference; scale only if needed and record it.
    residue_gain = min(1., .99/max(float(np.max(np.abs(residue))), 1e-15))
    rp = out/f"{token}-{key}-residue.wav"
    write_wav(rp, RATE, (residue*residue_gain).astype(np.float32))
    aligned_pcm = actual.astype(np.float64)/32768
    candidate_tracks = tracks(aligned_pcm, RATE)
    comparison_data = comparison(x, aligned_pcm, baseline_tracks, candidate_tracks, baseline_tracks[0]["ms"])
    return dict(comparison=comparison_data, path=f"generated/{p.name}", sha256=sha(p), residue_path=f"generated/{rp.name}", residue_sha256=sha(rp), residue_gain=residue_gain, evidence=evidence, measurements=measurement, pitch_formants=candidate_tracks, status="experimental; speech may be modified; no promotion")


def generate(out=None, deepfilter=None):
    from generate_edge_qa import source, pcm, metrics, tracks
    from audit_loudness import WEB
    out = out if out is not None else WEB / "qa/generated"
    model_version = None
    if deepfilter is not None:
        deepfilter = deepfilter.resolve(strict=True)
        if sha(deepfilter) != DFN_SHA256:
            raise ValueError("DeepFilterNet binary differs from the verified Windows release asset")
        model_version = subprocess.run([str(deepfilter), "--version"], capture_output=True, text=True,
                                       check=True, timeout=10).stdout.strip()
    out.mkdir(parents=True, exist_ok=True)
    pack = json.loads((WEB/"data/packs/tam-in-pilot.json").read_text(encoding="utf-8"))
    items = {i["id"]: i for c in pack["categories"] for i in c["items"]}
    records = []
    for token in IDS:
        item = items[token]
        original = source(item["audio"]["originalPath"], item["processing"]["original_sha256"])
        baseline = source(item["audio"]["normalizedPath"], item["processing"]["processed_sha256"])
        x = pcm(baseline).astype(np.float64)/32768
        baseline_pcm = pcm(baseline)
        baseline_tracks = tracks(x, RATE)
        row = dict(baseline_measurements=metrics(baseline, baseline_pcm, RATE),
                   baseline_pitch_formants=baseline_tracks, id=token, word=item["orthography"], original_sha256=sha(original), baseline_sha256=sha(baseline), attribution=item["attribution"], variants={})
        candidates = {key: fft_trial(x, *settings) for key, settings in TRIALS.items()}
        if deepfilter is not None:
            candidates["deepfilter"] = deepfilter_trial(x, deepfilter)
        if len({np.floor(y*32768).tobytes() for y, _ in candidates.values()}) != len(candidates):
            raise ValueError("Treatment versions are not distinct")
        for key, (y, evidence) in candidates.items():
            row["variants"][key] = write_trial(out, token, key, x, baseline_pcm, baseline_tracks, y, evidence)
        # Recheck sources after all processing.
        if sha(original)!=row["original_sha256"] or sha(baseline)!=row["baseline_sha256"]:
            raise ValueError("Source changed during generation")
        records.append(row)
    report = dict(method="FFT trials using generic fixed noise-floor assumptions; not verified noise profiles or guaranteed phonetic preservation", ffmpeg=subprocess.run(["ffmpeg","-version"],capture_output=True,text=True,check=True,timeout=10).stdout.splitlines()[0], records=records)
    if model_version is not None:
        report["deepfilter"] = dict(version=model_version, binary_sha256=sha(deepfilter),
                                    upstream="https://github.com/Rikorose/DeepFilterNet/releases/tag/v0.5.6")
    tmp = out/"denoise_review.json.tmp"
    tmp.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)+"\n", encoding="utf-8")
    tmp.replace(out/"denoise_review.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deepfilter", type=Path, help="Verified v0.5.6 Windows CLI")
    args = parser.parse_args()
    generate(deepfilter=args.deepfilter)

"""Review-only FFT denoising trials; never overwrites training audio.
Run after generate_edge_qa.py; integrate denoise_review.json into QA UI.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.signal import correlate, correlation_lags
import soundfile as sf

RATE = 44100
# Fixed generic white-noise prior; NOT an independently identified noise profile.
TRIALS = {"fft_moderate": (12, -55), "fft_strong": (24, -48)}
IDS = ("tam-001", "tam-002")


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
    # Bound alignment search; record rather than silently assume filter latency.
    corr = correlate(y, x, mode="full", method="fft")
    lags = correlation_lags(len(y), len(x), mode="full")
    valid = (lags >= pad - RATE//10) & (lags <= pad + RATE//10) & (lags >= 0) & (lags+len(x) <= len(y))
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
    return aligned, dict(filter=spec, delay_samples=start-pad, similarity=similarity, gain=float(gain), padding_samples=pad)


def generate():
    from generate_edge_qa import source, pcm, metrics, tracks
    from audit_loudness import WEB
    out = WEB / "qa/generated"
    out.mkdir(parents=True, exist_ok=True)
    pack = json.loads((WEB/"data/packs/tam-in-pilot.json").read_text(encoding="utf-8"))
    items = {i["id"]: i for c in pack["categories"] for i in c["items"]}
    records = []
    for token in IDS:
        item = items[token]
        original = source(item["audio"]["originalPath"], item["processing"]["original_sha256"])
        baseline = source(item["audio"]["normalizedPath"], item["processing"]["processed_sha256"])
        x = pcm(baseline).astype(np.float64)/32768
        row = dict(id=token, word=item["orthography"], original_sha256=sha(original), baseline_sha256=sha(baseline), attribution=item["attribution"], variants={})
        for key, (reduction, floor) in TRIALS.items():
            y, evidence = fft_trial(x, reduction, floor)
            p = out/f"{token}-{key}.wav"
            sf.write(p, y, RATE, subtype="PCM_16")
            actual = pcm(p)
            if len(actual) != len(x) or sha(p) == sha(baseline) or np.array_equal(actual, pcm(baseline)):
                raise ValueError("Candidate unchanged or wrong length")
            residue = x - actual.astype(np.float64)/32768
            # FLOAT avoids clipping the signed difference; scale only if needed and record it.
            residue_gain = min(1., .99/max(float(np.max(np.abs(residue))), 1e-15))
            rp = out/f"{token}-{key}-residue.wav"
            sf.write(rp, residue*residue_gain, RATE, subtype="FLOAT")
            row["variants"][key] = dict(path=f"generated/{p.name}", sha256=sha(p), residue_path=f"generated/{rp.name}", residue_sha256=sha(rp), residue_gain=residue_gain, evidence=evidence, measurements=metrics(p, actual, RATE), pitch_formants=tracks(actual.astype(np.float64)/32768, RATE), status="experimental; speech may be modified; no promotion")
        # Recheck sources after all processing.
        if sha(original)!=row["original_sha256"] or sha(baseline)!=row["baseline_sha256"]:
            raise ValueError("Source changed during generation")
        records.append(row)
    report = dict(method="FFT trials using generic fixed noise-floor assumptions; not verified noise profiles or guaranteed phonetic preservation", ffmpeg=subprocess.run(["ffmpeg","-version"],capture_output=True,text=True,check=True,timeout=10).stdout.splitlines()[0], records=records)
    tmp = out/"denoise_review.json.tmp"
    tmp.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2)+"\n", encoding="utf-8")
    tmp.replace(out/"denoise_review.json")


if __name__ == "__main__":
    generate()

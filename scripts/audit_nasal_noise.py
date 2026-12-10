"""Read-only fine-time audit of the two Goal #016 N-pair trials."""
import json

import numpy as np
from scipy.signal import periodogram

from audit_loudness import WEB, db, power
from generate_edge_qa import pcm, sha, source, spectrum

WINDOWS_MS = [(0, 100), (100, 160), (160, 220), (220, 270), (270, 300),
              (300, 320), (320, 340), (340, 380), (720, 780), (780, 900),
              (900, 990), (990, 1035)]


def window(samples, rate):
    hz, density = periodogram(samples, rate, window="hann")
    total = density.sum()
    bands = None
    if total:
        bands = [float(density[(hz >= low) & (hz < high)].sum() / total)
                 for low, high in ((0, 500), (500, 2000), (2000, rate))]
    return {"rms_dbfs": db(power(samples)), "peak_dbfs": db(np.max(abs(samples))**2),
            "peak_hz": float(hz[density.argmax()]) if total else None, "band_fractions": bands}


def inspect(generated=WEB / "qa/generated"):
    report = json.loads((generated / "review.json").read_text(encoding="utf-8"))
    results = []
    for row in report["records"]:
        if row["id"] not in ("tam-001", "tam-002"):
            continue
        baseline = row["baseline"]
        candidate = row["candidate"]
        original_pcm = pcm(source(baseline["path"].removeprefix("../"), baseline["sha256"]))
        filename = row["id"] + "-candidate.wav"
        path = generated / filename
        if candidate["path"] != "generated/"+filename or sha(path) != candidate["sha256"]:
            raise ValueError("Candidate path or checksum mismatch")
        trial_pcm = pcm(path)
        rate = row["sample_rate"]
        start, end = row["protected_samples"]
        if len(original_pcm) != len(trial_pcm) or not np.array_equal(original_pcm[start:end], trial_pcm[start:end]):
            raise ValueError("Protected PCM or duration changed")
        original = original_pcm.astype(np.float64) / 32768
        trial = trial_pcm.astype(np.float64) / 32768
        def at(ms):
            return round(ms*rate/1000)
        windows = []
        for lo, hi in WINDOWS_MS:
            if len(original) <= at(lo):
                continue
            a, b = original[at(lo):at(hi)], trial[at(lo):at(hi)]
            windows.append({"ms": [lo, min(hi, len(original)*1000/rate)], "baseline": window(a, rate),
                            "candidate": window(b, rate), "delta_rms_dbfs": db(power(a-b))})
        early = min(at(380), len(original))
        changed = np.flatnonzero(original_pcm != trial_pcm)
        split = [changed[changed < start], changed[changed >= end]]
        early_frames = []
        for ms in range(0, 380, 5):
            a, b = original[at(ms):at(ms+5)], trial[at(ms):at(ms+5)]
            early_frames.append({"start_ms": ms, "baseline": window(a, rate), "candidate": window(b, rate)})
        spectra = {}
        for name, samples in (("baseline", original), ("candidate", trial)):
            spectra[name] = [spectrum(samples[:early], rate, .008, 8000), spectrum(samples[:early], rate, .04, 4000)]
        results.append({"id": row["id"], "sample_rate": rate, "protected_samples": [start, end],
                        "changed_intervals_samples": [[int(part[0]), int(part[-1])+1] for part in split if part.size],
                        "baseline_sha256": baseline["sha256"], "candidate_sha256": candidate["sha256"],
                        "windows": windows, "early_frames": early_frames, "early_spectra": spectra})
    return {"method": "5 ms energy and peak, Hann periodograms, 8/40 ms STFT; no speech-boundary inference",
            "records": results}


if __name__ == "__main__":
    print(json.dumps(inspect(), allow_nan=False))

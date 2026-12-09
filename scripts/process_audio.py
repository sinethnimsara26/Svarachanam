#!/usr/bin/env python3
"""
Reproducible audio inspection and peak-normalization pipeline for Svarachanam.
Requires: Python 3, numpy, scipy, ffmpeg, ffprobe.
"""
import argparse
import json
import math
import subprocess
import tempfile
import os
import numpy as np
from scipy.io import wavfile


def measure_wav(path):
    sr, data = wavfile.read(path)
    if data.dtype == np.int16:
        samples = data.astype(np.float64) / 32768.0
        clipped = int(np.sum((data >= 32767) | (data <= -32768)))
    else:
        samples = data.astype(np.float64)
        clipped = int(np.sum(np.abs(samples) >= 1.0))

    peak_lin = float(np.max(np.abs(samples)))
    rms_lin = float(np.sqrt(np.mean(samples ** 2)))
    return {
        "sample_rate_hz": int(sr),
        "channels": 1 if samples.ndim == 1 else int(samples.shape[1]),
        "num_samples": int(len(samples)),
        "duration_sec": round(len(samples) / sr, 6),
        "peak_linear": round(peak_lin, 6),
        "peak_dbfs": round(20.0 * math.log10(peak_lin), 2) if peak_lin > 0 else float("-inf"),
        "rms_linear": round(rms_lin, 6),
        "rms_dbfs": round(20.0 * math.log10(rms_lin), 2) if rms_lin > 0 else float("-inf"),
        "clipped_samples": clipped,
    }


def normalize_wav(input_path, output_path, target_peak_dbfs=-1.0, metadata=None):
    sr, data = wavfile.read(input_path)
    samples = data.astype(np.float64) / 32768.0
    current_peak = float(np.max(np.abs(samples)))
    target_peak_lin = 10.0 ** (target_peak_dbfs / 20.0)
    gain = target_peak_lin / current_peak
    norm_int16 = np.clip(np.round(samples * gain * 32767.0), -32767, 32767).astype(np.int16)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        wavfile.write(tmp_path, sr, norm_int16)
        cmd = ["ffmpeg", "-y", "-i", tmp_path, "-c:a", "pcm_s16le"]
        for k, v in (metadata or {}).items():
            cmd.extend(["-metadata", f"{k}={v}"])
        cmd.append(output_path)
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    # Verify decodability
    dec = subprocess.run(["ffmpeg", "-v", "error", "-i", output_path, "-f", "null", "-"], capture_output=True, text=True)
    if dec.returncode != 0 or dec.stderr.strip():
        raise RuntimeError(f"FFmpeg decode verification failed: {dec.stderr}")

    return {
        "gain_linear": round(gain, 6),
        "gain_db": round(20.0 * math.log10(gain), 2),
        "before": measure_wav(input_path),
        "after": measure_wav(output_path),
    }


def main():
    parser = argparse.ArgumentParser(description="Inspect and peak-normalize a PCM WAV file.")
    parser.add_argument("input_wav")
    parser.add_argument("output_wav")
    parser.add_argument("--target-dbfs", type=float, default=-1.0)
    args = parser.parse_args()
    result = normalize_wav(args.input_wav, args.output_wav, target_peak_dbfs=args.target_dbfs)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

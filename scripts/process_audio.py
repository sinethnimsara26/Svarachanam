#!/usr/bin/env python3
"""Measure and normalize short recordings without changing their timing."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import soundfile as sf


def checksum(path, algorithm="sha256"):
    with Path(path).open("rb") as source:
        return hashlib.file_digest(source, algorithm).hexdigest()


def ffmpeg(*args):
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-xerror", *map(str, args)],
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode or result.stderr:
        raise ValueError(f"FFmpeg failed: {result.stderr.strip()}")


def read_audio(path):
    # Validate the entire stream even when libsndfile can open its header.
    ffmpeg("-i", path, "-map", "0:a:0", "-f", "null", "-")
    try:
        samples, rate = sf.read(path, dtype="float64", always_2d=True)
    except sf.LibsndfileError:
        with tempfile.TemporaryDirectory() as directory:
            decoded = Path(directory) / "decoded.wav"
            ffmpeg("-i", path, "-map", "0:a:0", "-c:a", "pcm_f64le", decoded)
            samples, rate = sf.read(decoded, dtype="float64", always_2d=True)
    if not samples.size:
        raise ValueError("Empty audio")
    if not np.isfinite(samples).all():
        raise ValueError("Non-finite audio samples")
    return samples, rate


def dbfs(value):
    return 20 * math.log10(value) if value > 0 else None


def rms(samples):
    # Scale before squaring to avoid overflow on out-of-range float input.
    peak = float(np.max(np.abs(samples)))
    return peak * float(np.sqrt(np.mean((samples / peak) ** 2))) if peak else 0.0


def measurements(samples, rate):
    peak = float(np.max(np.abs(samples)))
    level = rms(samples)
    return {
        "sample_rate_hz": rate,
        "channels": samples.shape[1],
        "num_samples": len(samples),
        "duration_sec": len(samples) / rate,
        "peak_linear": peak,
        "peak_dbfs": dbfs(peak),
        "rms_linear": level,
        "rms_dbfs": dbfs(level),
        "clipped_samples": int(np.count_nonzero(np.abs(samples) >= 1)),
    }


def measure_wav(path):
    return measurements(*read_audio(path))


def active_rms(samples, rate, frame_ms, relative_gate_db, floor_dbfs):
    frame_length = max(1, round(rate * frame_ms / 1000))
    frames = np.split(samples, np.arange(frame_length, len(samples), frame_length))
    levels = [rms(frame) for frame in frames]
    threshold = max(10 ** (floor_dbfs / 20), max(levels) * 10 ** (relative_gate_db / 20))
    active = [frame for frame, level in zip(frames, levels) if level >= threshold]
    return rms(np.concatenate(active)) if active else 0.0


def process_audio(input_path, output_path, *, mode="speech-rms", target_rms_dbfs=-20.0,
                  peak_ceiling_dbfs=-1.0, frame_ms=20.0, relative_gate_db=-25.0,
                  floor_dbfs=-70.0, metadata=None):
    """Apply one constant gain, then quantize to PCM16 within a sample-peak ceiling."""
    source, output = Path(input_path), Path(output_path)
    if source.resolve() == output.resolve() or (output.exists() and source.samefile(output)):
        raise ValueError("Input and output must be different files")
    if mode not in {"speech-rms", "peak"}:
        raise ValueError("Unknown normalization mode")
    if not (-90 <= target_rms_dbfs < 0 and -90 <= peak_ceiling_dbfs < 0
            and 1 <= frame_ms <= 100 and -90 <= relative_gate_db <= 0
            and -120 <= floor_dbfs < 0):
        raise ValueError("Invalid normalization parameters")

    original_hash = checksum(source)
    samples, rate = read_audio(source)
    before = measurements(samples, rate)
    active = active_rms(samples, rate, frame_ms, relative_gate_db, floor_dbfs)
    peak = before["peak_linear"]
    if not peak or (mode == "speech-rms" and not active):
        raise ValueError("Silent audio or no frames above the speech activity floor")

    ceiling = 10 ** (peak_ceiling_dbfs / 20)
    desired_peak = ceiling
    if mode == "speech-rms":
        desired_peak = (10 ** (target_rms_dbfs / 20)) * (peak / active)
    applied_peak = min(desired_peak, ceiling)
    gain = applied_peak / peak
    max_code = min(32767, int(ceiling * 32768))
    if checksum(source) != original_hash:
        raise ValueError("Input changed during processing")

    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        raw = Path(directory) / "pcm.wav"
        tagged = Path(directory) / "tagged.wav"
        codes = np.clip(np.rint((samples / peak) * (applied_peak * 32768)),
                        -max_code, max_code).astype(np.int16)
        sf.write(raw, codes, rate, subtype="PCM_16")
        tags = [argument for key, value in (metadata or {}).items()
                for argument in ("-metadata", f"{key}={value}")]
        ffmpeg("-i", raw, "-i", source, "-map", "0:a:0", "-map_metadata", "1",
               "-c:a", "copy", "-fflags", "+bitexact", *tags, tagged)
        processed, processed_rate = read_audio(tagged)
        after = measurements(processed, processed_rate)
        if not after["peak_linear"]:
            raise ValueError("Normalization produced silent output")
        report = {
            "method": mode,
            "parameters": {
                "target_rms_dbfs": target_rms_dbfs if mode == "speech-rms" else None,
                "peak_ceiling_dbfs": peak_ceiling_dbfs,
                "frame_ms": frame_ms,
                "relative_gate_db": relative_gate_db,
                "floor_dbfs": floor_dbfs,
            },
            "gain_linear": gain,
            "gain_db": dbfs(gain),
            "peak_ceiling_limited": desired_peak > ceiling,
            "before": {**before, "speech_active_rms_dbfs": dbfs(active)},
            "after": {
                **after, "speech_active_rms_dbfs": dbfs(active_rms(
                    processed, processed_rate, frame_ms, relative_gate_db,
                    floor_dbfs + dbfs(applied_peak) - dbfs(peak),
                )),
            },
            "original_sha256": original_hash,
            "processed_sha256": checksum(tagged),
        }
        json.dumps(report, allow_nan=False)
        tagged.replace(output)
    return report


def normalize_wav(input_path, output_path, target_peak_dbfs=-1.0, metadata=None):
    """Compatibility entry point for peak-only normalization."""
    return process_audio(input_path, output_path, mode="peak",
                         peak_ceiling_dbfs=target_peak_dbfs, metadata=metadata)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_wav")
    parser.add_argument("output_wav")
    parser.add_argument("--mode", choices=("speech-rms", "peak"))
    parser.add_argument("--target-dbfs", type=float, help="Legacy peak-only target")
    parser.add_argument("--target-rms-dbfs", type=float, default=-20.0)
    parser.add_argument("--peak-ceiling-dbfs", type=float, default=-1.0)
    parser.add_argument("--frame-ms", type=float, default=20.0)
    parser.add_argument("--relative-gate-db", type=float, default=-25.0)
    parser.add_argument("--floor-dbfs", type=float, default=-70.0)
    args = parser.parse_args()
    if args.target_dbfs is not None and args.mode == "speech-rms":
        parser.error("--target-dbfs is a peak-only option")
    try:
        report = process_audio(
            args.input_wav, args.output_wav,
            mode=args.mode or ("peak" if args.target_dbfs is not None else "speech-rms"),
            peak_ceiling_dbfs=args.peak_ceiling_dbfs if args.target_dbfs is None else args.target_dbfs,
            target_rms_dbfs=args.target_rms_dbfs, frame_ms=args.frame_ms,
            relative_gate_db=args.relative_gate_db, floor_dbfs=args.floor_dbfs,
        )
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

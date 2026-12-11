#!/usr/bin/env python3
"""Offline comparison of the bundled short speech tokens (Goal #014)."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen

import numpy as np
import scipy
from scipy.signal import lfilter, periodogram, resample_poly
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
PACKS = ("tam-in-pilot", "tam-in-sample")
RATE = 48_000
# ITU-R BS.1770-5, Annex 1 tables 1 and 2, for exactly 48 kHz.
K_FILTERS = (
    ([1.53512485958697, -2.69169618940638, 1.19839281085285],
     [1, -1.69065929318241, 0.73248077421585]),
    ([1, -2, 1], [1, -1.99004745483398, 0.99007225036621]),
)
PAIRS = {"nasal": ("tam-001", "tam-002"), "lateral": ("tam-004", "tam-005")}


def db(energy):
    return float(10 * np.log10(energy)) if np.isfinite(energy) and energy > 0 else None


def power(samples):
    return float(np.mean(np.square(samples)))


def quantiles(energies):
    finite = [level for energy in energies if (level := db(energy)) is not None]
    return {f"p{pct}": float(np.percentile(finite, pct)) if finite else None
            for pct in (50, 80, 90)}


def meter(path, duration):
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-xerror", "-i", str(path),
         "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode:
        return {
            "true_peak_dbtp": None, "true_peak_unavailable": "FFmpeg metering failed.",
            "integrated_lufs": None, "integrated_unavailable": "FFmpeg metering failed.",
            "meter_error": result.stderr.strip().splitlines()[-1:] or ["No FFmpeg diagnostic."],
        }
    summary = result.stderr.rpartition("Summary:")[2]
    number = r"([+-]?[0-9]+(?:\.[0-9]+)?)"
    peak = re.search(r"True peak:\s*Peak:\s*" + number + r"\s+dBFS", summary)
    integrated = re.search(r"Integrated loudness:\s*I:\s*" + number + r"\s+LUFS", summary)
    level = float(integrated[1]) if integrated else None
    return {
        "true_peak_dbtp": float(peak[1]) if peak else None,
        "true_peak_unavailable": None if peak else "FFmpeg provided no finite true peak.",
        "integrated_lufs": level if duration >= .4 and level is not None and level > -70 else None,
        "integrated_unavailable": ("Shorter than one 400 ms block." if duration < .4 else
                                   "No usable gated block or meter reading."
                                   if level is None or level <= -70 else None),
    }


def analyze(samples, rate, floor_db=-70, *, activity_reference=None):
    if not samples.size or not np.isfinite(samples).all() or rate <= 0:
        raise ValueError("Expected nonempty, finite audio and a positive sample rate.")
    length = max(1, round(rate * .02))
    edges = np.r_[np.arange(0, len(samples), length), len(samples)]
    frames = np.split(samples, edges[1:-1], axis=0)
    energy = np.array([power(frame) for frame in frames])
    if not np.isfinite(energy).all():
        raise ValueError("Frame energy exceeds finite measurement range.")
    gate_energy = energy
    if activity_reference is not None:
        if activity_reference.shape != samples.shape or not np.isfinite(activity_reference).all():
            raise ValueError("Expected an aligned finite activity reference")
        gate_energy = np.array([power(frame) for frame in np.split(activity_reference, edges[1:-1], axis=0)])
    threshold = max(10 ** (floor_db / 10), gate_energy.max() * 10 ** (-25 / 10))
    active = np.flatnonzero(gate_energy >= threshold)
    frame_sizes = np.diff(edges)
    active_samples = int(frame_sizes[active].sum())
    overall = db(power(samples))
    peak = db(np.max(np.abs(samples)) ** 2)

    divisor = math.gcd(RATE, rate)
    weighted = resample_poly(samples, RATE // divisor, rate // divisor, axis=0)
    for numerator, denominator in K_FILTERS:
        weighted = lfilter(numerator, denominator, weighted, axis=0)
    edges_k = np.rint(edges * (RATE / rate)).astype(int)
    k_frames = [weighted[edges_k[i]:edges_k[i + 1]] for i in active
                if edges_k[i + 1] > edges_k[i]]

    active_ms = 1000 * active_samples / rate
    # Keep the energy/peak audit for short inputs, but decline a comparative
    # speech estimate when the mask does not cover 100 ms of the token.
    weighted_available = active_ms >= 100 and bool(k_frames)
    leading = 1000 * int(edges[active[0]]) / rate if active.size else None
    trailing = 1000 * (len(samples) - int(edges[active[-1] + 1])) / rate if active.size else None
    # Frames excluded from the activity set may contain quiet speech, breath or padding.
    inactive = np.setdiff1d(np.arange(len(frames)), active)
    bands = None
    if active.size:
        full_frames = [frames[i] for i in active if len(frames[i]) == length]
        if full_frames:
            hz, psd = periodogram(np.stack(full_frames), rate, window="hann", axis=1)
            spectrum = psd.mean(axis=(0, 2))
            total = spectrum.sum()
            if total > 0:
                bands = {f"{low}-{high}_hz": float(spectrum[(hz >= low) & (hz < high)].sum() / total)
                         for low, high in ((0, 500), (500, 2000), (2000, 8000))}
    return {
        "samples": len(samples),
        "channels": samples.shape[1],
        "sample_rate_hz": rate,
        "duration_s": len(samples) / rate,
        "sample_peak_dbfs": peak,
        "sample_headroom_db": -peak if peak is not None else None,
        "samples_at_or_past_full_scale": int(np.count_nonzero((samples <= -1) | (samples >= 32767 / 32768))),
        "full_rms_dbfs": overall,
        "crest_db": peak - overall if peak is not None and overall is not None else None,
        "active_rms_dbfs": db(np.average(energy[active], weights=frame_sizes[active])) if active.size else None,
        "active_ms": active_ms,
        "gate_dbfs": db(threshold),
        "floor_dbfs": floor_db,
        "active_frames": int(active.size),
        "total_frames": len(frames),
        "leading_below_gate_ms": leading,
        "trailing_below_gate_ms": trailing,
        "interior_below_gate_ms": 1000 * len(samples) / rate - active_ms - leading - trailing if active.size else None,
        "below_gate_rms_dbfs": db(np.average(energy[inactive], weights=frame_sizes[inactive])) if inactive.size else None,
        "frame_rms_dbfs": quantiles(energy[active]),
        "active_k_rms_db_re_fs": db(power(np.concatenate(k_frames))) if weighted_available else None,
        "active_k_frame_db_re_fs": quantiles([power(frame) for frame in k_frames] if weighted_available else []),
        "active_k_unavailable": None if weighted_available else "Less than 100 ms of gated audio.",
        "active_band_energy_fraction": bands,
        "envelope_20_ms_dbfs": [round(level, 2) if (level := db(value)) is not None else None
                                for value in energy],
    }


def file_metrics(path, floor_db, live_url):
    raw = path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    samples, rate = sf.read(path, dtype="float64", always_2d=True)
    stats = analyze(samples, rate, floor_db)
    stats.update(meter(path, stats["duration_s"]))
    stats.update(path=path.relative_to(WEB).as_posix(), sha256=sha256,
                 sha1=hashlib.sha1(raw).hexdigest(), subtype=sf.info(path).subtype)
    if live_url:
        url = live_url.rstrip("/") + "/" + stats["path"]
        with urlopen(Request(url, headers={"Cache-Control": "no-cache"}), timeout=5) as response:
            live_hash = hashlib.sha256(response.read()).hexdigest()
            if live_hash != sha256:
                raise ValueError(f"Served bytes differ for {url}")
            etag = response.headers.get("ETag")
            modified = response.headers.get("Last-Modified")
            cache_control = response.headers.get("Cache-Control")
        stats["http"] = {"sha256": live_hash, "last_modified": modified, "etag": etag,
                         "cache_control": cache_control}
    return stats, samples


def evaluate(records):
    pilot = [record for record in records if record["id"].startswith("tam-00")]
    methods = (
        ("active_k_rms", lambda stats: stats["active_k_rms_db_re_fs"]),
        ("active_k_frame_p80", lambda stats: stats["active_k_frame_db_re_fs"]["p80"]),
    )
    results = {}
    for name, metric in methods:
        # Evaluate an analytic gain-only change. Never write a training asset here.
        # Caps on the seven current tokens are hypotheses for review, not a loudness standard.
        available = [rec for rec in pilot if metric(rec["original"]) is not None
                     and rec["original"]["true_peak_dbtp"] is not None]
        if len(available) != len(pilot):
            results[name] = {"unavailable": "Some pilot clips lack a level or reliable true-peak reading."}
            continue
        limits = [metric(rec["original"]) + min(6., -1.5 - rec["original"]["true_peak_dbtp"],
                                                  -1.5 - rec["original"]["sample_peak_dbfs"])
                  for rec in available]
        target = min(float(np.median([metric(rec["normalized"]) for rec in available])), *limits)
        gains = {}
        for rec in available:
            orig = rec["original"]
            gain = target - metric(orig)
            gains[rec["id"]] = {
                "gain_db_from_original": gain,
                "change_db_from_current": gain - rec["measured_gain_db"],
                "predicted_true_peak_dbtp": orig["true_peak_dbtp"] + gain,
                "predicted_sample_peak_dbfs": orig["sample_peak_dbfs"] + gain,
            }
        results[name] = {"target_db_re_fs": target, "predictions": gains}
    return results


def pair_differences(records, candidates):
    by_id = {record["id"]: record for record in records}
    metrics = {
        "full_rms_dbfs": lambda stats: stats["full_rms_dbfs"],
        "active_rms_dbfs": lambda stats: stats["active_rms_dbfs"],
        "active_k_rms_db_re_fs": lambda stats: stats["active_k_rms_db_re_fs"],
        "active_k_frame_p80_db_re_fs": lambda stats: stats["active_k_frame_db_re_fs"]["p80"],
        "integrated_lufs": lambda stats: stats["integrated_lufs"],
    }
    differences = {}
    for name, (first, second) in PAIRS.items():
        a, b = by_id[first], by_id[second]
        pair = {"ids": [first, second]}
        for kind in ("original", "normalized"):
            pair[kind] = {}
            for metric, read in metrics.items():
                left, right = read(a[kind]), read(b[kind])
                pair[kind][metric] = right - left if left is not None and right is not None else None
        for method, candidate in candidates.items():
            if "predictions" not in candidate:
                continue
            gain_gap = (candidate["predictions"][second]["gain_db_from_original"]
                        - candidate["predictions"][first]["gain_db_from_original"])
            # Uniform gain translates a relative-gate frame metric. Integrated
            # LUFS is omitted because its absolute gate can change which blocks count.
            pair[method + "_predicted"] = {
                metric: delta + gain_gap if delta is not None else None
                for metric, delta in pair["original"].items() if metric != "integrated_lufs"
            }
        differences[name] = pair
    return differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--live-url", help="Optional localhost preview to verify every served WAV")
    args = parser.parse_args()
    records = []
    for pack_id in PACKS:
        pack = json.loads((WEB / f"data/packs/{pack_id}.json").read_text(encoding="utf8"))
        for item in (item for category in pack["categories"] for item in category["items"]):
            assets = item["audio"]
            report = item.get("processing")
            original, raw = file_metrics(WEB / assets["originalPath"], -70, args.live_url)
            staged_gain = report["gain_db"] if report else assets["normalizedRmsDbfs"] - assets["originalRmsDbfs"]
            normalized, processed = file_metrics(WEB / assets["normalizedPath"], -70 + staged_gain, args.live_url)
            if raw.shape != processed.shape or original["sample_rate_hz"] != normalized["sample_rate_hz"]:
                raise ValueError(f"Frame, channel or sample-rate mismatch: {item['id']}")
            gain = float(np.sum(raw * processed) / np.sum(raw * raw))
            if gain <= 0:
                raise ValueError(f"Expected a positive gain: {item['id']}")
            if original["sha1"] != item["attribution"]["sha1Original"]:
                raise ValueError(f"Original SHA-1 mismatch: {item['id']}")
            if report and (original["sha256"], normalized["sha256"]) != (report["original_sha256"], report["processed_sha256"]):
                raise ValueError(f"Manifest SHA-256 mismatch: {item['id']}")
            records.append({
                "id": item["id"], "word": item["orthography"], "original": original,
                "normalized": normalized, "manifest_sha256_verified": bool(report),
                "recorded_peak_ceiling_limited": report.get("peak_ceiling_limited") if report else None,
                "measured_gain_db": db(gain ** 2),
                "gain_fit_max_abs_error_fs": float(np.max(np.abs(raw * gain - processed))),
            })
    candidates = evaluate(records)
    document = {
        "method": "Goal 014 audit v1: Phase 01A frame gate, independent K-weighted measurements and FFmpeg ebur128.",
        "versions": {"numpy": np.__version__, "scipy": scipy.__version__, "soundfile": sf.__version__,
                     "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]},
        "pairs_second_minus_first": pair_differences(records, candidates),
        "records": records, "candidates": candidates,
    }
    args.output.write_text(json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                           encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()

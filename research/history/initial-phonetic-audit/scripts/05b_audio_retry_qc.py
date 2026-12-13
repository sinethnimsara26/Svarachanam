#!/usr/bin/env python3
"""Stage 3b: Politely retry HTTP 429 Commons audio downloads (prioritizing primary nasal pairs) + complete DSAL Molesworth Marathi lookup."""

import csv
import hashlib
import json
import math
import os
import subprocess
import time
import wave

import numpy as np
import requests

BASE = "/working_dir/c_99bed2900468abb9"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"
AUDIO_DIR = f"{OUT_DIR}/audio"
PCM_DIR = f"{INT_DIR}/decoded_pcm"

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
S = requests.Session()
S.headers.update({"User-Agent": UA})


def ffprobe_info(path):
    res = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path], capture_output=True, text=True)
    return (json.loads(res.stdout), "") if res.returncode == 0 else (None, res.stderr.strip())


def decode_to_pcm16_mono(src_path, dst_wav):
    res = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src_path, "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", dst_wav], capture_output=True, text=True)
    return res.returncode == 0, res.stderr.strip()


def compute_qc(pcm_wav_path):
    with wave.open(pcm_wav_path, "rb") as wf:
        sr, nframes = wf.getframerate(), wf.getnframes()
        raw = wf.readframes(nframes)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if len(samples) == 0:
        return {}
    dur_s = len(samples) / sr
    dc = float(np.mean(samples))
    zm = samples - dc
    peak = float(np.max(np.abs(zm)))
    peak_dbfs = 20.0 * math.log10(max(peak, 1e-10))
    clip = int(np.sum(np.abs(samples) >= 0.999))
    win, hop = int(0.020 * sr), int(0.010 * sr)
    frms = np.array([float(np.sqrt(np.mean(zm[s:s + win] ** 2))) for s in range(0, max(1, len(zm) - win + 1), hop)])
    fdb = 20.0 * np.log10(np.maximum(frms, 1e-10))
    max_db = float(np.max(fdb))
    amask = fdb >= max(max_db - 25.0, -45.0)
    if np.any(amask):
        arms = float(np.sqrt(np.mean(frms[amask] ** 2)))
        adbfs = 20.0 * math.log10(max(arms, 1e-10))
        aidx = np.where(amask)[0]
        lsil, tsil = int(aidx[0] * 10), int((len(fdb) - 1 - aidx[-1]) * 10)
        sdur = int((aidx[-1] - aidx[0] + 1) * 10)
    else:
        adbfs, lsil, tsil, sdur = -99.0, int(dur_s * 1000), 0, 0
    ndbfs = 20.0 * math.log10(max(float(np.percentile(frms, 10)), 1e-10))
    snr = round(adbfs - ndbfs, 2)
    mdiff = float(np.max(np.abs(np.diff(zm)))) if len(zm) > 1 else 0.0
    flags = []
    if clip > 0: flags.append(f"clipping({clip})")
    if abs(dc) > 0.02: flags.append("dc_offset")
    if snr < 15.0: flags.append("low_snr")
    if lsil < 15 or tsil < 15: flags.append("possible_edge_truncation")
    if mdiff > 0.45: flags.append("transient_spike")
    if dur_s < 0.25 or dur_s > 4.0: flags.append("unusual_duration")
    return {
        "duration_s": round(dur_s, 3), "speech_dur_ms": sdur, "lead_sil_ms": lsil, "trail_sil_ms": tsil,
        "dc_offset": round(dc, 5), "peak_dbfs": round(peak_dbfs, 2), "active_rms_dbfs": round(adbfs, 2),
        "noise_floor_dbfs": round(ndbfs, 2), "snr_est_db": snr, "clip_samples": clip,
        "max_sample_jump": round(mdiff, 4),
        "technical_qc_status": "pass_with_warnings" if flags else "pass",
        "technical_qc_flags": ";".join(flags) if flags else "none",
    }


def main():
    reg = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_FILE_REGISTRY.csv", encoding="utf-8")))
    qc = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_QC.csv", encoding="utf-8")))
    pm = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_PAIR_MATRIX.csv", encoding="utf-8")))

    qc_by_id = {r["asset_id"]: r for r in qc}
    nasal_ids = set()
    for p in pm:
        if p["track_kind"] == "nasal":
            nasal_ids.add(p["asset_id_1"])
            nasal_ids.add(p["asset_id_2"])

    # Sort: nasal first, then secondary; only retry those not decoded_verified
    to_retry = [r for r in reg if r["media_status"] != "decoded_verified"]
    to_retry.sort(key=lambda r: (0 if r["asset_id"] in nasal_ids else 1, r["asset_id"]))

    success = 0
    consecutive_429 = 0
    for r in to_retry:
        aid = r["asset_id"]
        ext = os.path.splitext(r["source_file_title"])[1].lower() or ".bin"
        local_name = f"{aid}{ext}"
        local_path = f"{AUDIO_DIR}/{local_name}"
        ok_dl = False
        for attempt in range(3):
            time.sleep(2.2 if attempt == 0 else 5.0 * attempt)
            try:
                resp = S.get(r["download_url"], timeout=25)
                if resp.status_code == 200 and not resp.headers.get("Content-Type", "").startswith("text/html") and len(resp.content) > 500:
                    open(local_path, "wb").write(resp.content)
                    r["local_rel_path"] = f"audio/{local_name}"
                    r["downloaded_sha256"] = hashlib.sha256(resp.content).hexdigest()
                    sha1_dl = hashlib.sha1(resp.content).hexdigest()
                    r["downloaded_sha1_matches"] = str(sha1_dl.lower() == r["source_sha1"].lower()).lower()
                    ok_dl = True
                    consecutive_429 = 0
                    break
                elif resp.status_code == 429:
                    consecutive_429 += 1
                    r["media_status"] = "http_429_rate_limited"
                    if consecutive_429 >= 4:
                        print(f"Stopping early after {consecutive_429} consecutive 429s to respect Wikimedia rate limits.")
                        break
                else:
                    r["media_status"] = f"http_{resp.status_code}"
                    break
            except Exception as e:
                r["media_status"] = f"error:{str(e)[:30]}"
                break
        if consecutive_429 >= 4:
            break
        if ok_dl:
            pinfo, perr = ffprobe_info(local_path)
            if pinfo and pinfo.get("streams"):
                st = pinfo["streams"][0]
                pcm_path = f"{PCM_DIR}/{aid}.wav"
                ok_dec, derr = decode_to_pcm16_mono(local_path, pcm_path)
                if ok_dec:
                    r["media_status"] = "decoded_verified"
                    m = compute_qc(pcm_path)
                    qrow = qc_by_id[aid]
                    qrow["codec_orig"] = st.get("codec_name", "")
                    qrow["sample_rate_orig"] = st.get("sample_rate", "")
                    qrow["channels_orig"] = st.get("channels", "")
                    qrow.update(m)
                    success += 1
                    print(f"  OK {aid} ({r['source_file_title'][:42]}): {m['duration_s']}s, SNR={m['snr_est_db']}dB, QC={m['technical_qc_status']}")

    # Update AUDIO_PAIR_MATRIX.csv
    reg_by_id = {r["asset_id"]: r for r in reg}
    for p in pm:
        r1, r2 = reg_by_id[p["asset_id_1"]], reg_by_id[p["asset_id_2"]]
        q1, q2 = qc_by_id[p["asset_id_1"]], qc_by_id[p["asset_id_2"]]
        both_dec = (r1["media_status"] == "decoded_verified" and r2["media_status"] == "decoded_verified")
        p["both_decoded"] = str(both_dec).lower()
        p["existing_audio_reuse_ready"] = str(both_dec).lower()
        if q1["duration_s"] != "" and q2["duration_s"] != "":
            p["dur_diff_s"] = round(abs(float(q1["duration_s"]) - float(q2["duration_s"])), 3)
            p["active_rms_diff_db"] = round(abs(float(q1["active_rms_dbfs"]) - float(q2["active_rms_dbfs"])), 2)

    with open(f"{OUT_DIR}/AUDIO_FILE_REGISTRY.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(reg[0].keys()))
        w.writeheader()
        w.writerows(reg)
    with open(f"{OUT_DIR}/AUDIO_QC.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(qc[0].keys()))
        w.writeheader()
        w.writerows(qc)
    with open(f"{OUT_DIR}/AUDIO_PAIR_MATRIX.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pm[0].keys()))
        w.writeheader()
        w.writerows(pm)

    total_dec = sum(1 for r in reg if r["media_status"] == "decoded_verified")
    pairs_dec = sum(1 for p in pm if p["both_decoded"] == "true")
    print(f"\nRetry added {success} files. Total decoded_verified: {total_dec}/{len(reg)} files | Complete decoded pairs: {pairs_dec}/{len(pm)}")


if __name__ == "__main__":
    main()

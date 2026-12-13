#!/usr/bin/env python3
"""Stage 3: Download legally reusable open-license same-contributor Commons audio, decode with ffmpeg/ffprobe, and compute technical QC."""

import csv
import hashlib
import json
import math
import os
import re
import subprocess
import time
import wave
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np
import requests

BASE = "/working_dir/c_99bed2900468abb9"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
EXT_GPT = f"{INT_DIR}/extracted_gpt_nested"
INT_P = f"{INT_DIR}/parsed"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"
AUDIO_DIR = f"{OUT_DIR}/audio"
PCM_DIR = f"{INT_DIR}/decoded_pcm"
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(PCM_DIR, exist_ok=True)

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA})


def is_open_license(lic):
    l = (lic or "").upper()
    return any(k in l for k in ("CC0", "CC BY", "CC-BY", "PUBLIC DOMAIN", "PD"))


def speaker_key(title, m):
    sp_m = re.match(r"File:LL-Q\d+\s*\([^)]+\)-([^-]+)-", title)
    if sp_m:
        return ("LL_credited_speaker", sp_m.group(1).strip())
    return ("commons_uploader", m.get("uploader", "").strip())


def safe_filename(asset_id, title):
    ext = os.path.splitext(title)[1].lower() or ".bin"
    # Keep ASCII-safe deterministic filename
    return f"{asset_id}{ext}"


def ffprobe_info(path):
    cmd = [
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return None, res.stderr.strip()
    return json.loads(res.stdout), ""


def decode_to_pcm16_mono(src_path, dst_wav):
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", src_path,
        "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", dst_wav
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0, res.stderr.strip()


def compute_qc_metrics(pcm_wav_path):
    with wave.open(pcm_wav_path, "rb") as wf:
        sr = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if len(samples) == 0:
        return {"qc_error": "empty_audio"}

    dur_s = len(samples) / sr
    dc_offset = float(np.mean(samples))
    samples_zm = samples - dc_offset
    peak = float(np.max(np.abs(samples_zm)))
    peak_dbfs = 20.0 * math.log10(max(peak, 1e-10))
    clip_samples = int(np.sum(np.abs(samples) >= 0.999))

    # Frame-based RMS (20 ms frames, 10 ms hop)
    win = int(0.020 * sr)
    hop = int(0.010 * sr)
    frames_rms = []
    for start in range(0, max(1, len(samples_zm) - win + 1), hop):
        seg = samples_zm[start:start + win]
        frames_rms.append(float(np.sqrt(np.mean(seg * seg))))
    frames_rms = np.array(frames_rms) if frames_rms else np.array([1e-10])
    frames_db = 20.0 * np.log10(np.maximum(frames_rms, 1e-10))

    max_frame_db = float(np.max(frames_db))
    # Active speech: frames within 25 dB of max frame and above -45 dBFS
    active_mask = frames_db >= max(max_frame_db - 25.0, -45.0)
    if np.any(active_mask):
        active_rms = float(np.sqrt(np.mean(frames_rms[active_mask] ** 2)))
        active_dbfs = 20.0 * math.log10(max(active_rms, 1e-10))
        active_idx = np.where(active_mask)[0]
        lead_sil_ms = int(active_idx[0] * 10)
        trail_sil_ms = int((len(frames_db) - 1 - active_idx[-1]) * 10)
        speech_dur_ms = int((active_idx[-1] - active_idx[0] + 1) * 10)
    else:
        active_dbfs = -99.0
        lead_sil_ms = int(dur_s * 1000)
        trail_sil_ms = 0
        speech_dur_ms = 0

    # Noise floor: 10th percentile frame RMS
    noise_rms = float(np.percentile(frames_rms, 10))
    noise_dbfs = 20.0 * math.log10(max(noise_rms, 1e-10))
    snr_est_db = round(active_dbfs - noise_dbfs, 2)

    # Pop/transient check: max sample-to-sample jump > 0.45
    max_diff = float(np.max(np.abs(np.diff(samples_zm)))) if len(samples_zm) > 1 else 0.0
    truncation_risk = (lead_sil_ms < 15) or (trail_sil_ms < 15)

    flags = []
    if clip_samples > 0:
        flags.append(f"clipping({clip_samples})")
    if abs(dc_offset) > 0.02:
        flags.append("dc_offset")
    if snr_est_db < 15.0:
        flags.append("low_snr")
    if truncation_risk:
        flags.append("possible_edge_truncation")
    if max_diff > 0.45:
        flags.append("transient_spike")
    if dur_s < 0.25 or dur_s > 4.0:
        flags.append("unusual_duration")

    return {
        "duration_s": round(dur_s, 3),
        "speech_dur_ms": speech_dur_ms,
        "lead_sil_ms": lead_sil_ms,
        "trail_sil_ms": trail_sil_ms,
        "dc_offset": round(dc_offset, 5),
        "peak_dbfs": round(peak_dbfs, 2),
        "active_rms_dbfs": round(active_dbfs, 2),
        "noise_floor_dbfs": round(noise_dbfs, 2),
        "snr_est_db": snr_est_db,
        "clip_samples": clip_samples,
        "max_sample_jump": round(max_diff, 4),
        "qc_status": "pass_with_warnings" if flags else "pass",
        "qc_flags": ";".join(flags) if flags else "none",
    }


def main():
    disc = json.load(open(f"{OUT_DIR}/evidence/commons_audio_discovery.json", encoding="utf-8"))
    meta = disc["file_metadata"]
    w2f = disc["word_to_files"]

    word_speakers = defaultdict(list)
    for k, files in w2f.items():
        lc, w = k.split(":", 1)
        for t in files:
            m = meta.get(t, {})
            if m.get("exists"):
                word_speakers[(lc, w)].append((speaker_key(t, m), t, m))

    # Build pair list: nasal (Gemini A + GPT Master) + secondary (Gemini Table 8)
    pairs = []
    seen = set()
    for r in json.load(open(f"{INT_P}/gemini_nasal_A.json", encoding="utf-8")):
        lv = r["language_variety"].lower()
        lc = "mar" if "marathi" in lv else "mal" if "malayalam" in lv else "kan" if "kannada" in lv else "tam"
        w1 = re.sub(r"\s*\([^)]*\)", "", r["word1_script"]).strip()
        w2 = re.sub(r"\s*\([^)]*\)", "", r["word2_script"]).strip()
        if (lc, w1, w2) not in seen:
            seen.add((lc, w1, w2))
            pairs.append(("nasal", r["pair_id"], lc, w1, w2))
    for r in csv.DictReader(open(f"{EXT_GPT}/MASTER_MINIMAL_PAIRS.csv", encoding="utf-8-sig")):
        lv = r["language"].lower()
        lc = "mar" if "marathi" in lv else "mal" if "malayalam" in lv else "kan" if "kannada" in lv else "tam"
        w1 = re.sub(r"\s*\([^)]*\)", "", r["word1"]).strip()
        w2 = re.sub(r"\s*\([^)]*\)", "", r["word2"]).strip()
        if (lc, w1, w2) not in seen:
            seen.add((lc, w1, w2))
            pairs.append(("nasal", r["pair_id"], lc, w1, w2))
    # Secondary pairs/triplets
    for r in json.load(open(f"{INT_P}/gemini_secondary.json", encoding="utf-8")):
        lv = r.get("Language", "").lower()
        lc = "mar" if "marathi" in lv else "mal" if "malayalam" in lv else "kan" if "kannada" in lv else "tam"
        words = [re.sub(r"\s*\([^)]*\)", "", w).strip() for w in re.split(r"\s*/\s*", r.get("Native Script Forms", "")) if w.strip()]
        if len(words) >= 2:
            for i in range(len(words)):
                for j in range(i + 1, len(words)):
                    if (lc, words[i], words[j]) not in seen:
                        seen.add((lc, words[i], words[j]))
                        pairs.append(("secondary", r.get("Set ID", ""), lc, words[i], words[j]))

    # Find all same-contributor matches
    matched_titles = set()
    pair_matches = []
    for kind, pid, lc, w1, w2 in pairs:
        if w1 == w2:
            continue  # skip homographs like എന്നാൽ/എന്നാൽ from same-file matching!
        s1 = word_speakers.get((lc, w1), [])
        s2 = word_speakers.get((lc, w2), [])
        if not s1 or not s2:
            continue
        m1 = defaultdict(list)
        for sk, t, m in s1: m1[sk].append((t, m))
        m2 = defaultdict(list)
        for sk, t, m in s2: m2[sk].append((t, m))
        for sk in sorted(set(m1.keys()) & set(m2.keys())):
            t1, mm1 = m1[sk][0]
            t2, mm2 = m2[sk][0]
            if is_open_license(mm1["license_short"]) and is_open_license(mm2["license_short"]):
                matched_titles.add(t1)
                matched_titles.add(t2)
                pair_matches.append((kind, pid, lc, w1, w2, sk, t1, t2))

    print(f"Found {len(pair_matches)} open-license same-contributor pair matches across {len(matched_titles)} unique files.")

    # Download and QC all matched files!
    title_to_asset = {}
    file_registry_rows = []
    qc_rows = []

    for idx, title in enumerate(sorted(matched_titles), 1):
        m = meta[title]
        asset_id = f"AUD-{idx:03d}"
        title_to_asset[title] = asset_id
        local_name = safe_filename(asset_id, title)
        local_path = f"{AUDIO_DIR}/{local_name}"
        dl_url = m["download_url"]

        dl_status = "download_failed"
        sha256_dl = ""
        sha1_dl = ""
        http_code = 0
        content_type = ""
        try:
            r = SESSION.get(dl_url, timeout=30)
            http_code = r.status_code
            content_type = r.headers.get("Content-Type", "")
            if r.status_code == 200 and not content_type.startswith("text/html") and len(r.content) > 500:
                with open(local_path, "wb") as f:
                    f.write(r.content)
                sha256_dl = hashlib.sha256(r.content).hexdigest()
                sha1_dl = hashlib.sha1(r.content).hexdigest()
                dl_status = "downloaded"
            else:
                dl_status = f"http_{http_code}_invalid"
        except Exception as e:
            dl_status = f"error:{str(e)[:40]}"
        time.sleep(0.12)

        # Probe & decode
        media_status = dl_status
        sr_orig = ch_orig = codec_orig = ""
        qc_res = {}
        if dl_status == "downloaded":
            pinfo, perr = ffprobe_info(local_path)
            if pinfo and pinfo.get("streams"):
                st = pinfo["streams"][0]
                sr_orig = st.get("sample_rate", "")
                ch_orig = st.get("channels", "")
                codec_orig = st.get("codec_name", "")
                pcm_path = f"{PCM_DIR}/{asset_id}.wav"
                ok, dec_err = decode_to_pcm16_mono(local_path, pcm_path)
                if ok:
                    media_status = "decoded_verified"
                    qc_res = compute_qc_metrics(pcm_path)
                else:
                    media_status = f"decode_failed:{dec_err[:30]}"
            else:
                media_status = f"probe_failed:{perr[:30]}"

        sk_type, sk_name = speaker_key(title, m)
        art_clean = re.sub(r"<[^>]+>", "", m.get("artist_raw", "")).strip().replace("\n", " ")
        sha1_match = (sha1_dl.lower() == m.get("sha1", "").lower()) if (sha1_dl and m.get("sha1")) else False

        file_registry_rows.append({
            "asset_id": asset_id,
            "source_platform": "Wikimedia Commons",
            "source_file_title": title,
            "canonical_url": m["canonical_url"],
            "download_url": dl_url,
            "local_rel_path": f"audio/{local_name}" if dl_status == "downloaded" else "",
            "uploader": m["uploader"],
            "artist_credit": art_clean[:120],
            "credited_speaker_type": sk_type,
            "credited_speaker_name": sk_name,
            "speaker_region_provenance": "unverified_region",
            "date_original": (m.get("date_original") or m.get("timestamp"))[:10],
            "license_short": m["license_short"],
            "license_url": m["license_url"],
            "rights_local_analysis": "permitted",
            "rights_redistribution": "permitted_with_attribution" if "BY" in m["license_short"].upper() else "permitted_cc0",
            "source_sha1": m["sha1"],
            "downloaded_sha1_matches": str(sha1_match).lower(),
            "downloaded_sha256": sha256_dl,
            "mime_type": m["mime"],
            "size_bytes": m["size"],
            "media_status": media_status,
            "linguistic_audio_qc_status": "pending_native_listener",
        })

        qc_rows.append({
            "asset_id": asset_id,
            "source_file_title": title,
            "codec_orig": codec_orig,
            "sample_rate_orig": sr_orig,
            "channels_orig": ch_orig,
            "duration_s": qc_res.get("duration_s", ""),
            "speech_dur_ms": qc_res.get("speech_dur_ms", ""),
            "lead_sil_ms": qc_res.get("lead_sil_ms", ""),
            "trail_sil_ms": qc_res.get("trail_sil_ms", ""),
            "dc_offset": qc_res.get("dc_offset", ""),
            "peak_dbfs": qc_res.get("peak_dbfs", ""),
            "active_rms_dbfs": qc_res.get("active_rms_dbfs", ""),
            "noise_floor_dbfs": qc_res.get("noise_floor_dbfs", ""),
            "snr_est_db": qc_res.get("snr_est_db", ""),
            "clip_samples": qc_res.get("clip_samples", ""),
            "max_sample_jump": qc_res.get("max_sample_jump", ""),
            "technical_qc_status": qc_res.get("qc_status", "not_decoded"),
            "technical_qc_flags": qc_res.get("qc_flags", ""),
        })

    # Write AUDIO_FILE_REGISTRY.csv
    with open(f"{OUT_DIR}/AUDIO_FILE_REGISTRY.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(file_registry_rows[0].keys()))
        w.writeheader()
        w.writerows(file_registry_rows)

    # Write AUDIO_QC.csv
    with open(f"{OUT_DIR}/AUDIO_QC.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(qc_rows[0].keys()))
        w.writeheader()
        w.writerows(qc_rows)

    # Write AUDIO_PAIR_MATRIX.csv
    qc_by_id = {r["asset_id"]: r for r in qc_rows}
    reg_by_id = {r["asset_id"]: r for r in file_registry_rows}
    pair_matrix_rows = []
    for idx, (kind, pid, lc, w1, w2, sk, t1, t2) in enumerate(pair_matches, 1):
        a1 = title_to_asset[t1]
        a2 = title_to_asset[t2]
        r1, r2 = reg_by_id[a1], reg_by_id[a2]
        q1, q2 = qc_by_id[a1], qc_by_id[a2]
        d1, d2 = r1["date_original"], r2["date_original"]
        same_day = (d1 == d2 and bool(d1))
        dur_diff = ""
        rms_diff = ""
        if q1["duration_s"] != "" and q2["duration_s"] != "":
            dur_diff = round(abs(float(q1["duration_s"]) - float(q2["duration_s"])), 3)
            rms_diff = round(abs(float(q1["active_rms_dbfs"]) - float(q2["active_rms_dbfs"])), 2)
        both_decoded = (r1["media_status"] == "decoded_verified" and r2["media_status"] == "decoded_verified")
        pair_matrix_rows.append({
            "audio_match_id": f"AM-{idx:03d}",
            "track_kind": kind,
            "source_ref_id": pid,
            "lang_code": lc,
            "word1": w1,
            "word2": w2,
            "asset_id_1": a1,
            "asset_id_2": a2,
            "speaker_match_status": "same_credited_ll_speaker" if sk[0] == "LL_credited_speaker" else "same_uploader_voice_unconfirmed",
            "credited_contributor": sk[1],
            "date_1": d1,
            "date_2": d2,
            "session_match_status": "same_calendar_day" if same_day else "different_dates",
            "license_1": r1["license_short"],
            "license_2": r2["license_short"],
            "rights_status": "open_compatible_mixed" if r1["license_short"] != r2["license_short"] else "open_uniform",
            "both_decoded": str(both_decoded).lower(),
            "dur_diff_s": dur_diff,
            "active_rms_diff_db": rms_diff,
            "existing_audio_reuse_ready": str(both_decoded).lower(),
            "production_scored_ready": "false",
            "production_blocker": "pending_native_perceptual_and_dialect_validation",
        })

    with open(f"{OUT_DIR}/AUDIO_PAIR_MATRIX.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pair_matrix_rows[0].keys()))
        w.writeheader()
        w.writerows(pair_matrix_rows)

    decoded_n = sum(1 for r in file_registry_rows if r["media_status"] == "decoded_verified")
    qc_pass = sum(1 for r in qc_rows if r["technical_qc_status"] == "pass")
    qc_warn = sum(1 for r in qc_rows if r["technical_qc_status"] == "pass_with_warnings")
    print(f"Downloaded & decoded: {decoded_n}/{len(file_registry_rows)} files | QC pass={qc_pass}, pass_with_warnings={qc_warn}")
    print(f"Wrote AUDIO_FILE_REGISTRY.csv ({len(file_registry_rows)}), AUDIO_QC.csv ({len(qc_rows)}), AUDIO_PAIR_MATRIX.csv ({len(pair_matrix_rows)})")


if __name__ == "__main__":
    main()

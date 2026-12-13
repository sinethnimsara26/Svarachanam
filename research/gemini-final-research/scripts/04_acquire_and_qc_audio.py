import os
#!/usr/bin/env python3
"""
Stage D: Lawful Native Audio Acquisition, Review Derivative Generation (16 kHz mono PCM16),
Objective Signal QC, and Pair/Set Confound Audit across BASE + NEW assets.
"""
import csv, hashlib, json, math, os, re, subprocess, time, urllib.parse, urllib.request
import numpy as np

BASE = os.environ.get("SVARACHANAM_BASE_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "final-phonetic-audit-closeout"))
OUT = os.environ.get("SVARACHANAM_OUT_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

ORIG_DIR = os.path.join(OUT, "audio", "original")
REV_DIR = os.path.join(OUT, "audio", "review")
os.makedirs(ORIG_DIR, exist_ok=True)
os.makedirs(REV_DIR, exist_ok=True)

# 1. First apply the 2 precision adjustments to LEAD_DISPOSITION.csv:
#    - LEAD-011 (കൂന് / കൂണ്: hunchback / mushroom) -> new_V1 (everyday distinct Malayalam nouns, same-credit audio)
#    - LEAD-009 (എൻപത് / എൺപത്: archaic nominal 'that which is said' / 'eighty') -> new_V2 (distinct archaic vs everyday)
def patch_lead_disposition():
    p = os.path.join(OUT, "LEAD_DISPOSITION.csv")
    with open(p, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    flds = list(rows[0].keys())
    for r in rows:
        if r["lead_id"] == "LEAD-011":
            r["disposition"] = "new_V1"
            r["target_tier"] = "V1"
            r["member_glosses_preview"] = "hunchback, bend (മുതുകിലുള്ള വളവ്) / mushroom (കുമിൾ)"
            r["rationale"] = "Strict V1 verified via ml.wikt wikitext + base lexicon: everyday distinct Malayalam nouns (hunchback vs mushroom) with exact final nasal frame and same-credit Commons audio."
        elif r["lead_id"] == "LEAD-009":
            r["disposition"] = "new_V2"
            r["target_tier"] = "V2"
            r["member_glosses_preview"] = "archaic nominal 'that which is said' (ആഖ്യാതനാമം, എന്നത്) / eighty (80)"
            r["rationale"] = "Reclassified to V2 (exploratory): ml.wikt confirms distinct senses (archaic participial nominal vs everyday numeral 'eighty'), but archaic register requires native naturalness confirmation."
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=flds)
        w.writeheader()
        w.writerows(rows)

def build_target_list():
    """Build deduplicated list of high-priority Commons titles not already in BASE AUDIO_FILE_REGISTRY."""
    with open(os.path.join(BASE, "AUDIO_FILE_REGISTRY.csv"), encoding="utf-8-sig") as f:
        base_audio = list(csv.DictReader(f))
    base_titles = {r["title"] for r in base_audio}

    # Explicit high-priority BASE V1 completion targets (exact Commons titles verified in BASE indexes)
    targets = [
        # Priority 1: BASE Primary Nasal V1 completions
        ("SV-NAS-005", "tam", "ஆனை", "File:LL-Q5885 (tam)-Sriveenkat-ஆனை.wav"),
        ("SV-NAS-005", "tam", "ஆணை", "File:Ta-ஆணை.ogg"),
        ("SV-NAS-036", "tam", "மனம்", "File:Ta-மனம்.ogg"),
        ("SV-NAS-124", "mar", "कोन", "File:LL-Q1571 (mar)-Vj18081991-कोन.wav"),
        ("SV-NAS-124", "mar", "कोण", "File:LL-Q1571 (mar)-Manjusha Gore-कोण.wav"),
        ("ML-N11", "mal", "ആനി", "File:LL-Q36236 (mal)-BhagyaMohan-ആനി.wav"),
        ("ML-N13", "mal", "വയനം", "File:LL-Q36236 (mal)-BhagyaMohan-വയനം.wav"),
        ("ML-N13", "mal", "വയണം", "File:LL-Q36236 (mal)-BhagyaMohan-വയണം.wav"),
        # Priority 3: BASE Secondary V1 completions (same-credit pairs + Indian Tamil 3-way triplet)
        ("SV-SEC-045", "kan", "ಮಲೆ", "File:LL-Q33673 (kan)-AnshulBhagwat-ಮಲೆ.wav"),
        ("SV-SEC-045", "kan", "ಮಳೆ", "File:LL-Q33673 (kan)-AnshulBhagwat-ಮಳೆ.wav"),
        ("SV-SEC-013", "tam", "தலை", "File:LL-Q5885 (tam)-Sriveenkat-தலை.wav"),
        ("SV-SEC-001", "tam", "அலகு", "File:LL-Q5885 (tam)-Sriveenkat-அலகு.wav"),
        ("SV-SEC-001", "tam", "அழகு", "File:LL-Q5885 (tam)-Sriveenkat-அழகு.wav"),
        ("SV-SEC-009", "tam", "காலை", "File:LL-Q5885 (tam)-Sriveenkat-காலை.wav"),
        ("SV-SEC-009", "tam", "காளை", "File:LL-Q5885 (tam)-Sriveenkat-காளை.wav"),
        ("SV-SEC-017", "tam", "பலம்", "File:LL-Q5885 (tam)-Sriveenkat-பலம்.wav"),
        ("SV-SEC-017", "tam", "பழம்", "File:LL-Q5885 (tam)-Sriveenkat-பழம்.wav"),
        ("SV-SEC-020", "tam", "மலை", "File:LL-Q5885 (tam)-Sriveenkat-மலை.wav"),
        ("SV-SEC-020", "tam", "மழை", "File:LL-Q5885 (tam)-Sriveenkat-மழை.wav"),
        ("IN-L02", "tam", "ஆல்", "File:LL-Q5885 (tam)-Sriveenkat-ஆல்.wav"),
        ("IN-L02", "tam", "ஆள்", "File:LL-Q5885 (tam)-Sriveenkat-ஆள்.wav"),
        ("SV-SEC-056", "mal", "കല്ല്", "File:LL-Q36236 (mal)-Vis M-കല്ല്.wav"),
        ("SV-SEC-056", "mal", "കള്ള്", "File:LL-Q36236 (mal)-Vis M-കള്ള്.wav"),
        ("SV-SEC-057", "mal", "കിളി", "File:LL-Q36236 (mal)-Vis M-കിളി.wav"),
        ("SV-SEC-057", "mal", "കിഴി", "File:LL-Q36236 (mal)-Vis M-കിഴി.wav"),
        ("SV-SEC-058", "mal", "കുലം", "File:LL-Q36236 (mal)-Vis M-കുലം.wav"),
        ("SV-SEC-058", "mal", "കുളം", "File:LL-Q36236 (mal)-Vis M-കുളം.wav"),
        ("SV-SEC-059", "mal", "കുളി", "File:LL-Q36236 (mal)-Vis M-കുളി.wav"),
        ("SV-SEC-059", "mal", "കുഴി", "File:LL-Q36236 (mal)-Vis M-കുഴി.wav"),
        ("SV-SEC-061", "mal", "നീലം", "File:LL-Q36236 (mal)-Vis M-നീലം.wav"),
        ("SV-SEC-061", "mal", "നീളം", "File:LL-Q36236 (mal)-Vis M-നീളം.wav"),
        ("ML-L06", "mal", "കുഴിക്കുക", "File:LL-Q36236 (mal)-Vis M-കുഴിക്കുക.wav"),
        ("ML-L07", "mal", "ആൽ", "File:LL-Q36236 (mal)-BhagyaMohan-ആൽ.wav"),
        ("SV-SEC-075", "mar", "काल", "File:LL-Q1571 (mar)-Manjusha Gore-काल.wav"),
        ("SV-SEC-075", "mar", "काळ", "File:LL-Q1571 (mar)-Ujjwala (Ujjwala Barve)-काळ.wav"),
    ]

    # Priority 2 & 4: Newly promoted V1 leads from LEAD_DISPOSITION.csv (same-credit!)
    lead_targets = ["LEAD-007", "LEAD-011", "LEAD-031", "LEAD-114", "LEAD-055", "LEAD-056", "LEAD-060", "LEAD-107"]
    with open(os.path.join(OUT, "LEAD_DISPOSITION.csv"), encoding="utf-8") as f:
        leads = {r["lead_id"]: r for r in csv.DictReader(f)}

    for lid in lead_targets:
        r = leads.get(lid)
        if not r or not r.get("open_same_credit_json"):
            continue
        try:
            matches = json.loads(r["open_same_credit_json"])
        except Exception:
            continue
        if not matches:
            continue
        # Take first same-credit group
        m0 = matches[0]
        # m0 may be dict with 'files' or 'members'
        files_map = m0.get("files") or m0.get("members") or {}
        if isinstance(files_map, dict):
            for word, info in files_map.items():
                title = info.get("title") if isinstance(info, dict) else str(info)
                if title and title not in base_titles:
                    targets.append((lid, r["code"], word, title))
        elif isinstance(files_map, list):
            for item in files_map:
                if isinstance(item, dict) and item.get("title"):
                    targets.append((lid, r["code"], item.get("word", ""), item["title"]))

    # Deduplicate by Commons title while keeping candidate links
    dedup = {}
    for cid, lang, word, title in targets:
        if title in base_titles:
            continue
        if title not in dedup:
            dedup[title] = {"title": title, "lang": lang, "word": word, "candidate_refs": [cid]}
        else:
            if cid not in dedup[title]["candidate_refs"]:
                dedup[title]["candidate_refs"].append(cid)
    return list(dedup.values())

def fetch_commons_imageinfo(titles):
    meta = {}
    for i in range(0, len(titles), 25):
        batch = titles[i:i+25]
        params = urllib.parse.urlencode({
            "action": "query",
            "titles": "|".join(batch),
            "prop": "imageinfo",
            "iiprop": "url|sha1|size|mime|timestamp|user|extmetadata",
            "format": "json",
            "formatversion": "2",
        })
        url = f"https://commons.wikimedia.org/w/api.php?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for p in data.get("query", {}).get("pages", []):
            t = p.get("title", "")
            if p.get("missing") or not p.get("imageinfo"):
                meta[t] = {"exists": False}
                continue
            ii = p["imageinfo"][0]
            ext = ii.get("extmetadata", {})
            def extval(k):
                v = ext.get(k, {}).get("value", "")
                return re.sub(r"<[^>]+>", "", str(v)).strip()
            meta[t] = {
                "exists": True,
                "pageid": p.get("pageid"),
                "title": t,
                "canonical_url": f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(t.replace(' ', '_'))}",
                "download_url": ii.get("url", ""),
                "source_sha1": ii.get("sha1", ""),
                "size": ii.get("size", 0),
                "mime": ii.get("mime", ""),
                "upload_time": ii.get("timestamp", ""),
                "uploader": ii.get("user", ""),
                "artist": extval("Artist"),
                "license": extval("LicenseShortName"),
                "license_url": extval("LicenseUrl"),
                "record_date": extval("DateTimeOriginal"),
            }
        time.sleep(0.35)
    return meta

def is_open_license(lic):
    l = (lic or "").lower()
    return any(x in l for x in ("cc0", "cc-by", "cc by", "public domain", "pd-"))

def download_file(url, dest_path):
    backoff = 3.0
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            with open(dest_path, "wb") as f:
                f.write(data)
            return True, len(data), None
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                ra = e.headers.get("Retry-After")
                wait = float(ra) if ra and ra.isdigit() else backoff
                time.sleep(min(wait, 15.0))
                backoff *= 2
                continue
            return False, 0, f"HTTP {e.code}"
        except Exception as e:
            if attempt < 3:
                time.sleep(backoff)
                backoff *= 2
                continue
            return False, 0, str(e)
    return False, 0, "max_retries"

def analyze_and_make_review(orig_path, rev_path):
    """Decode original via ffprobe/ffmpeg, generate conservative 16 kHz mono PCM16 review WAV, compute QC metrics."""
    # 1. ffprobe original
    probe_cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size,bit_rate:stream=codec_name,sample_rate,channels,bits_per_sample",
        "-of", "json", orig_path
    ]
    pr = subprocess.run(probe_cmd, capture_output=True, text=True)
    if pr.returncode != 0:
        return {"decodable": False, "error": pr.stderr.strip()[:200]}
    pdata = json.loads(pr.stdout)
    st = (pdata.get("streams") or [{}])[0]
    fmt = pdata.get("format") or {}

    # 2. Decode original to raw float32 mono at native sample rate for exact QC
    sr_orig = int(st.get("sample_rate") or 16000)
    dec_cmd = ["ffmpeg", "-v", "error", "-i", orig_path, "-ac", "1", "-f", "f32le", "-"]
    dr = subprocess.run(dec_cmd, capture_output=True)
    if dr.returncode != 0 or not dr.stdout:
        return {"decodable": False, "error": "ffmpeg_decode_failed"}
    sig = np.frombuffer(dr.stdout, dtype=np.float32)
    if len(sig) == 0:
        return {"decodable": False, "error": "empty_pcm"}

    # Decoded PCM hash (16-bit LE normalized deterministic hash)
    pcm16_orig = np.clip(sig * 32767.0, -32768, 32767).astype("<i2")
    decoded_sha256 = hashlib.sha256(pcm16_orig.tobytes()).hexdigest()

    # Objective QC metrics on original
    dur = len(sig) / float(sr_orig)
    dc_offset = float(np.mean(sig))
    sig_zm = sig - dc_offset
    peak = float(np.max(np.abs(sig_zm)))
    peak_dbfs = 20.0 * math.log10(max(peak, 1e-9))
    rms = float(np.sqrt(np.mean(sig_zm ** 2)))
    rms_dbfs = 20.0 * math.log10(max(rms, 1e-9))
    clip_samples = int(np.sum(np.abs(sig) >= 0.999))
    near_clip_samples = int(np.sum(np.abs(sig) >= 0.98))

    # Frame-based (20 ms) active speech & noise floor estimation
    flen = max(1, int(0.02 * sr_orig))
    n_frames = len(sig_zm) // flen
    if n_frames >= 3:
        frames = sig_zm[:n_frames * flen].reshape(n_frames, flen)
        frms = np.sqrt(np.mean(frames ** 2, axis=1))
        thr = max(float(np.max(frms)) * 0.12, 1e-4)
        active = frms[frms >= thr]
        quiet = frms[frms < thr]
        active_rms = float(np.sqrt(np.mean(active ** 2))) if len(active) else rms
        noise_rms = float(np.percentile(quiet, 50)) if len(quiet) >= 2 else float(np.percentile(frms, 10))
        active_rms_dbfs = 20.0 * math.log10(max(active_rms, 1e-9))
        noise_dbfs = 20.0 * math.log10(max(noise_rms, 1e-9))
        snr_est_db = active_rms_dbfs - noise_dbfs
        active_idx = np.where(frms >= thr)[0]
        lead_sil = float(active_idx[0] * 0.02) if len(active_idx) else 0.0
        trail_sil = float((n_frames - 1 - active_idx[-1]) * 0.02) if len(active_idx) else 0.0
    else:
        active_rms_dbfs = rms_dbfs
        noise_dbfs = -60.0
        snr_est_db = 0.0
        lead_sil = 0.0
        trail_sil = 0.0

    abrupt_start = bool(np.max(np.abs(sig_zm[:min(len(sig_zm), int(0.005 * sr_orig))])) > max(peak * 0.25, 0.05))
    abrupt_end = bool(np.max(np.abs(sig_zm[-min(len(sig_zm), int(0.005 * sr_orig)):])) > max(peak * 0.25, 0.05))

    flags = []
    if clip_samples > 0: flags.append("clipping")
    elif near_clip_samples > 5: flags.append("near_clipping")
    if abs(dc_offset) > 0.01: flags.append("dc_offset")
    if abrupt_start: flags.append("abrupt_onset")
    if abrupt_end: flags.append("abrupt_end")
    if dur < 0.25: flags.append("very_short_clip")
    if snr_est_db < 12.0 and n_frames >= 5: flags.append("low_snr_est")
    if active_rms_dbfs < -32.0: flags.append("quiet_level")

    # 3. Generate conservative 16 kHz mono PCM16 review derivative (if rev_path requested)
    #    Conservative constant-gain target -18 dBFS active RMS, capped to prevent clipping (peak <= -1.5 dBFS),
    #    preserving natural speech dynamics & vowel transitions without denoising or trimming.
    rev_sha256 = ""
    gain_db = 0.0
    if rev_path:
        target_active_db = -18.0
        desired_gain_db = target_active_db - active_rms_dbfs
        max_safe_gain_db = -1.5 - peak_dbfs
        gain_db = round(max(-12.0, min(18.0, desired_gain_db, max_safe_gain_db)), 2)
        rev_cmd = [
            "ffmpeg", "-y", "-v", "error", "-i", orig_path,
            "-af", f"volume={gain_db}dB",
            "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
            rev_path
        ]
        rr = subprocess.run(rev_cmd, capture_output=True, text=True)
        if rr.returncode == 0 and os.path.exists(rev_path):
            with open(rev_path, "rb") as rf:
                rev_sha256 = hashlib.sha256(rf.read()).hexdigest()

    return {
        "decodable": True,
        "codec": st.get("codec_name", ""),
        "sample_rate": sr_orig,
        "channels": int(st.get("channels") or 1),
        "duration_s": round(dur, 4),
        "peak_dbfs": round(peak_dbfs, 2),
        "rms_dbfs": round(rms_dbfs, 2),
        "active_rms_dbfs": round(active_rms_dbfs, 2),
        "noise_floor_dbfs": round(noise_dbfs, 2),
        "snr_est_db": round(snr_est_db, 2),
        "dc_offset": round(dc_offset, 5),
        "clip_samples": clip_samples,
        "near_clip_samples": near_clip_samples,
        "lead_silence_s": round(lead_sil, 3),
        "trail_silence_s": round(trail_sil, 3),
        "abrupt_start": abrupt_start,
        "abrupt_end": abrupt_end,
        "decoded_pcm_sha256": decoded_sha256,
        "review_gain_db": gain_db,
        "review_sha256": rev_sha256,
        "flags": ";".join(flags) if flags else "clean",
    }

def main():
    patch_lead_disposition()
    targets = build_target_list()
    print(f"Prepared {len(targets)} high-priority NEW Commons audio targets.")

    meta = fetch_commons_imageinfo([t["title"] for t in targets])
    with open(os.path.join(OUT, "evidence/new_audio_commons_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    # Determine next asset_id number after BASE (BASE has A001..A100 or similar; inspect first)
    with open(os.path.join(BASE, "AUDIO_FILE_REGISTRY.csv"), encoding="utf-8-sig") as f:
        base_audio = list(csv.DictReader(f))
    print(f"BASE audio count: {len(base_audio)}, sample asset_id: {base_audio[0]['asset_id']} .. {base_audio[-1]['asset_id']}")

    acquired = []
    failed = []
    idx_num = 101
    for t in targets:
        title = t["title"]
        m = meta.get(title, {})
        if not m.get("exists"):
            failed.append({"title": title, "reason": "missing_on_commons", "candidates": t["candidate_refs"]})
            continue
        if not is_open_license(m.get("license", "")):
            failed.append({"title": title, "reason": f"non_open_license:{m.get('license')}", "candidates": t["candidate_refs"]})
            continue

        ext = ".ogg" if title.lower().endswith(".ogg") else ".wav"
        asset_id = f"GEM-A{idx_num:03d}"
        idx_num += 1
        orig_name = f"{asset_id}_{t['lang']}{ext}"
        rev_name = f"{asset_id}_{t['lang']}_review16k.wav"
        orig_path = os.path.join(ORIG_DIR, orig_name)
        rev_path = os.path.join(REV_DIR, rev_name)

        if not os.path.exists(orig_path):
            ok, nbytes, err = download_file(m["download_url"], orig_path)
            time.sleep(2.2)
            if not ok:
                failed.append({"title": title, "reason": f"download_error:{err}", "candidates": t["candidate_refs"]})
                continue
        else:
            nbytes = os.path.getsize(orig_path)

        with open(orig_path, "rb") as f:
            raw = f.read()
        sha256 = hashlib.sha256(raw).hexdigest()
        sha1 = hashlib.sha1(raw).hexdigest()
        sha1_match = (sha1.lower() == (m.get("source_sha1") or "").lower()) if m.get("source_sha1") else None

        qc = analyze_and_make_review(orig_path, rev_path)
        if not qc.get("decodable"):
            failed.append({"title": title, "reason": f"decode_error:{qc.get('error')}", "candidates": t["candidate_refs"]})
            continue

        # Parse speaker credit from Lingua Libre title pattern if present
        speaker = ""
        mt = re.match(r"File:LL-Q\d+\s*\([^)]+\)-([^-]+)-", title)
        if mt:
            speaker = mt.group(1).strip()

        rec = {
            "asset_id": asset_id,
            "origin": "gemini_new",
            "title": title,
            "lookup": t["word"],
            "language_code": t["lang"],
            "candidate_refs": t["candidate_refs"],
            "pageid": str(m.get("pageid", "")),
            "canonical_url": m["canonical_url"],
            "download_url": m["download_url"],
            "source_sha1": m["source_sha1"],
            "downloaded_sha1": sha1,
            "sha1_verified": sha1_match,
            "mime": m["mime"],
            "size": nbytes,
            "uploader": m["uploader"],
            "artist": m["artist"],
            "speaker": speaker or m["artist"] or m["uploader"],
            "credit_kind": "explicit_speaker_credit" if speaker else "author_or_uploader_only",
            "recorder": speaker,
            "record_date": m["record_date"],
            "upload_time": m["upload_time"],
            "license": m["license"],
            "license_url": m["license_url"],
            "local_rel_path": f"audio/original/{orig_name}",
            "sha256": sha256,
            "review_path": f"audio/review/{rev_name}",
            "review_sha256": qc["review_sha256"],
            "qc": qc,
        }
        acquired.append(rec)
        print(f"  [OK] {asset_id} {t['lang']} {t['word']} ({qc['duration_s']}s, {qc['active_rms_dbfs']} dBFS, sha1_ok={sha1_match}, flags={qc['flags']})")

    # Also run uniform QC on all 100 BASE originals (read-only, no new derivatives written)
    base_qc = []
    for r in base_audio:
        bp = os.path.join(BASE, r["local_rel_path"])
        if os.path.exists(bp):
            qc = analyze_and_make_review(bp, None)
            base_qc.append({"asset_id": r["asset_id"], "origin": "baseline_inherited", "title": r["title"], "lookup": r["lookup"], "local_rel_path": r["local_rel_path"], "qc": qc})

    summary = {
        "acquired_count": len(acquired),
        "failed_count": len(failed),
        "base_qc_count": len(base_qc),
        "acquired": acquired,
        "failed": failed,
        "base_qc": base_qc,
    }
    with open(os.path.join(OUT, "evidence/audio_acquisition_and_qc.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n=== Stage D Complete: {len(acquired)} NEW originals acquired & decoded, {len(failed)} failed, {len(base_qc)} BASE originals QC-verified ===")
    if failed:
        print("Failed items:", failed[:10])

if __name__ == "__main__":
    main()

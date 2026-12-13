#!/usr/bin/env python3
"""
Stage D.2: Acquire same-credit open-license Commons audio for the top newly promoted V1 leads
from the 211-lead queue using exact verified pageids + cached imageinfo.
"""
import csv, hashlib, json, os, re, sys, time, importlib.util

spec = importlib.util.spec_from_file_location("acq", os.path.join(os.path.dirname(__file__), "04_acquire_and_qc_audio.py"))
acq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acq)

OUT = acq.OUT
BASE = acq.BASE

def main():
    with open(os.path.join(OUT, "evidence/audio_acquisition_and_qc.json"), encoding="utf-8") as f:
        summary = json.load(f)
    with open(os.path.join(OUT, "evidence/queue_commons_pageids.json"), encoding="utf-8") as f:
        pid_cache = json.load(f)
    with open(os.path.join(BASE, "AUDIO_FILE_REGISTRY.csv"), encoding="utf-8-sig") as f:
        existing_titles = {r["title"] for r in csv.DictReader(f)}
    existing_titles.update(r["title"] for r in summary["acquired"])

    with open(os.path.join(OUT, "LEAD_DISPOSITION.csv"), encoding="utf-8") as f:
        leads = {r["lead_id"]: r for r in csv.DictReader(f)}

    lead_ids = ["LEAD-007", "LEAD-011", "LEAD-031", "LEAD-114", "LEAD-055", "LEAD-056", "LEAD-060", "LEAD-107"]
    targets = []
    for lid in lead_ids:
        r = leads.get(lid)
        if not r or not r.get("open_same_credit_json"):
            continue
        matches = json.loads(r["open_same_credit_json"])
        if not matches:
            continue
        m0 = matches[0]
        forms = [w.strip() for w in r["forms_nfc"].split("/")]
        for idx, pid in enumerate(m0.get("pageids", [])):
            info = pid_cache.get(str(pid), {})
            title = info.get("title", "")
            if not title or title in existing_titles:
                continue
            w = forms[idx] if idx < len(forms) else ""
            targets.append({"title": title, "lang": r["code"], "word": w, "candidate_refs": [lid], "pageid": str(pid)})

    dedup = {}
    for t in targets:
        if t["title"] not in dedup:
            dedup[t["title"]] = t
        else:
            dedup[t["title"]]["candidate_refs"].extend(t["candidate_refs"])
    targets = list(dedup.values())
    print(f"Acquiring {len(targets)} same-credit audio files for newly promoted 211-queue V1 pairs/triplets...")

    meta = acq.fetch_commons_imageinfo([t["title"] for t in targets])
    idx_num = 101 + len(summary["acquired"])
    for t in targets:
        title = t["title"]
        m = meta.get(title, {})
        if not m.get("exists") or not acq.is_open_license(m.get("license", "")):
            summary["failed"].append({"title": title, "reason": "missing_or_non_open", "candidates": t["candidate_refs"]})
            continue
        ext = ".ogg" if title.lower().endswith(".ogg") else ".wav"
        asset_id = f"GEM-A{idx_num:03d}"
        idx_num += 1
        orig_name = f"{asset_id}_{t['lang']}{ext}"
        rev_name = f"{asset_id}_{t['lang']}_review16k.wav"
        orig_path = os.path.join(acq.ORIG_DIR, orig_name)
        rev_path = os.path.join(acq.REV_DIR, rev_name)

        if not os.path.exists(orig_path):
            ok, nbytes, err = acq.download_file(m["download_url"], orig_path)
            time.sleep(2.2)
            if not ok:
                summary["failed"].append({"title": title, "reason": f"download_error:{err}", "candidates": t["candidate_refs"]})
                continue
        else:
            nbytes = os.path.getsize(orig_path)

        with open(orig_path, "rb") as f:
            raw = f.read()
        sha256 = hashlib.sha256(raw).hexdigest()
        sha1 = hashlib.sha1(raw).hexdigest()
        sha1_match = (sha1.lower() == (m.get("source_sha1") or "").lower()) if m.get("source_sha1") else None
        qc = acq.analyze_and_make_review(orig_path, rev_path)
        if not qc.get("decodable"):
            summary["failed"].append({"title": title, "reason": f"decode_error:{qc.get('error')}", "candidates": t["candidate_refs"]})
            continue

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
        summary["acquired"].append(rec)
        print(f"  [OK] {asset_id} {t['lang']} {t['word']} ({qc['duration_s']}s, {qc['active_rms_dbfs']} dBFS, sha1_ok={sha1_match}, flags={qc['flags']})")

    summary["acquired_count"] = len(summary["acquired"])
    summary["failed_count"] = len(summary["failed"])
    with open(os.path.join(OUT, "evidence/audio_acquisition_and_qc.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n=== Stage D.2 Complete: Total NEW originals = {summary['acquired_count']}, failed = {summary['failed_count']} ===")

if __name__ == "__main__":
    main()

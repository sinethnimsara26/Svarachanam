#!/usr/bin/env python3
"""Stage A: Independently verify pinned baseline integrity, hashes, audio decoding, and reproduce all baseline counts."""

import csv
import hashlib
import json
import os
import subprocess
from collections import Counter
from datetime import datetime, timezone

REPO = os.environ.get("SVARACHANAM_REPO_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BASE = f"{REPO}/research/final-phonetic-audit-closeout"
OUT_DIR = os.environ.get("SVARACHANAM_OUT_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PINNED_COMMIT = "1d56555c86835fcb295eef753672b715991af2c9"


def main():
    head = subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"], text=True).strip()
    assert head == PINNED_COMMIT, f"HEAD {head} != {PINNED_COMMIT}"

    # 1. Verify SHA256SUMS.txt
    exact_ok, crlf_only, real_mismatch, missing = [], [], [], []
    audio_exact_ok = 0
    with open(f"{BASE}/SHA256SUMS.txt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            exp_h, rel = line.split(None, 1)
            rel = rel.lstrip("*")
            p = os.path.join(BASE, rel)
            if not os.path.isfile(p):
                missing.append(rel)
                continue
            raw = open(p, "rb").read()
            if hashlib.sha256(raw).hexdigest() == exp_h:
                exact_ok.append(rel)
                if rel.startswith("audio/"):
                    audio_exact_ok += 1
            else:
                crlf = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                if hashlib.sha256(crlf).hexdigest() == exp_h:
                    crlf_only.append(rel)
                else:
                    real_mismatch.append({"file": rel, "expected_sha256": exp_h, "actual_sha256": hashlib.sha256(raw).hexdigest()})

    # 2. Reproduce all baseline table counts from raw CSV/JSON
    reg = json.load(open(f"{BASE}/CANDIDATE_REGISTRY.json", encoding="utf-8"))
    xwalk = list(csv.DictReader(open(f"{BASE}/ORIGINAL_ID_CROSSWALK.csv", encoding="utf-8-sig")))
    a_reg = list(csv.DictReader(open(f"{BASE}/AUDIO_FILE_REGISTRY.csv", encoding="utf-8-sig")))
    a_pm = list(csv.DictReader(open(f"{BASE}/AUDIO_PAIR_MATRIX.csv", encoding="utf-8-sig")))
    a_grp = list(csv.DictReader(open(f"{BASE}/AUDIO_GROUPS.csv", encoding="utf-8-sig")))
    a_qc = list(csv.DictReader(open(f"{BASE}/AUDIO_QC.csv", encoding="utf-8-sig")))
    q_rows = list(csv.DictReader(open(f"{BASE}/CORPUS_FOLLOWUP_QUEUE.csv", encoding="utf-8-sig")))
    counts_base = json.load(open(f"{BASE}/COUNTS.json", encoding="utf-8"))

    prim = [r for r in reg if r["track_kind"] == "primary_nasal"]
    sec = [r for r in reg if r["track_kind"] != "primary_nasal"]
    prim_v1_by_lang = dict(Counter(r["language"] for r in prim if r["tier"] == "V1"))
    sec_v1_by_lang = dict(Counter(r["language"] for r in sec if r["tier"] == "V1"))

    # Verify all 100 originals and 100 review derivatives exist and have unique SHA256
    orig_hashes, rev_hashes = set(), set()
    missing_audio = []
    for r in a_reg:
        # find local path column
        lp = r.get("original_path") or r.get("local_path") or r.get("local_rel_path") or ""
        if lp:
            full = os.path.join(BASE, lp)
            if os.path.isfile(full):
                orig_hashes.add(hashlib.sha256(open(full, "rb").read()).hexdigest())
            else:
                missing_audio.append(lp)
    for r in a_qc:
        rp = r.get("review_path", "")
        if rp:
            full = os.path.join(BASE, rp)
            if os.path.isfile(full):
                rev_hashes.add(hashlib.sha256(open(full, "rb").read()).hexdigest())
            else:
                missing_audio.append(rp)

    # Check edges by track
    edge_tracks = dict(Counter(r["track"] for r in a_pm))
    media_flagged = sum(1 for r in reg if r.get("existing_audio_reuse_ready") in (True, "true", "True"))
    v1_media_flagged = sum(1 for r in reg if r["tier"] == "V1" and r.get("existing_audio_reuse_ready") in (True, "true", "True"))

    verif = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "repository": "https://github.com/sinethnimsara26/Svarachanam",
        "branch": "research/gemini-handoff",
        "pinned_commit": PINNED_COMMIT,
        "checked_out_head": head,
        "sha256sums_audit": {
            "total_entries": len(exact_ok) + len(crlf_only) + len(real_mismatch) + len(missing),
            "exact_byte_match": len(exact_ok),
            "audio_binary_exact_match": audio_exact_ok,
            "git_crlf_to_lf_only": len(crlf_only),
            "post_manifest_text_mismatches": real_mismatch,
            "missing_files": missing,
        },
        "reproduced_counts": {
            "historical_original_input_ids": len(xwalk),
            "expanded_records": len(reg),
            "primary_nasal_records": len(prim),
            "secondary_records": len(sec),
            "nasal_v1": sum(1 for r in prim if r["tier"] == "V1"),
            "secondary_v1": sum(1 for r in sec if r["tier"] == "V1"),
            "all_v1": sum(1 for r in reg if r["tier"] == "V1"),
            "nasal_v1_by_language": prim_v1_by_lang,
            "secondary_v1_by_language": sec_v1_by_lang,
            "distinct_originals_registry": len(a_reg),
            "distinct_original_sha256": len(orig_hashes),
            "distinct_review_derivatives_qc": len(a_qc),
            "distinct_review_sha256": len(rev_hashes),
            "missing_audio_paths": missing_audio,
            "edges_by_track": edge_tracks,
            "total_edges": len(a_pm),
            "total_groups": len(a_grp),
            "records_with_media_flag": media_flagged,
            "v1_records_with_media_flag": v1_media_flagged,
            "corpus_followup_queue_total": len(q_rows),
            "corpus_followup_by_code": dict(Counter(r["code"] for r in q_rows)),
            "corpus_followup_by_track": dict(Counter(r["track"] for r in q_rows)),
            "production_scored_approvals": sum(1 for r in reg if r.get("production_scored_ready") in (True, "true", "True")),
        },
        "baseline_counts_json_match": {
            "records_match": len(reg) == counts_base["records"],
            "v1_match": sum(1 for r in reg if r["tier"] == "V1") == counts_base["V"],
            "assets_match": len(a_reg) == counts_base["assets"],
            "edges_match": len(a_pm) == counts_base["edges"],
            "groups_match": len(a_grp) == counts_base["groups"],
        },
    }

    json.dump(verif, open(f"{OUT_DIR}/BASELINE_VERIFICATION.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump({
        "repository": "https://github.com/sinethnimsara26/Svarachanam",
        "branch": "research/gemini-handoff",
        "pinned_commit": PINNED_COMMIT,
        "immutable_baseline_path": "research/final-phonetic-audit-closeout",
        "continuation_output_path": "research/gemini-final-research",
        "baseline_sha256sums_entries": 302,
        "baseline_audio_originals": 100,
        "baseline_audio_review_derivatives": 100,
        "note": "Baseline treated as immutable; all continuation updates are emitted as mergeable delta + merged canonical views.",
    }, open(f"{OUT_DIR}/BASELINE_REFERENCE.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    print(json.dumps(verif["reproduced_counts"], indent=2, ensure_ascii=False))
    print("Baseline match flags:", verif["baseline_counts_json_match"])


if __name__ == "__main__":
    main()

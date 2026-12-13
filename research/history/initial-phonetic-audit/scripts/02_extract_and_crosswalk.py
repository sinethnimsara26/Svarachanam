#!/usr/bin/env python3
"""Stage 0.5: Extract all structured datasets from Gemini & GPT, check internal consistency, and build deterministic crosswalk."""

import csv
import io
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict

BASE = "/working_dir/c_99bed2900468abb9"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
EXT_OUTER = f"{INT_DIR}/extracted_outer"
EXT_GPT = f"{INT_DIR}/extracted_gpt_nested"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"


def nfc(s):
    return unicodedata.normalize("NFC", (s or "").strip())


def norm_track(lang_str):
    s = (lang_str or "").lower()
    if "marathi" in s:
        return "Marathi"
    if "malayalam" in s:
        return "Malayalam"
    if "kannada" in s:
        return "Kannada"
    if "sri lankan" in s or "jaffna" in s or "batticaloa" in s or "ta-lk" in s or "sl_ta" in s:
        return "Sri Lankan Tamil"
    if "tamil" in s:
        return "Indian Tamil"
    return lang_str.strip()


def clean_word(w):
    """Strip parenthetical notes for matching key only, while keeping raw original intact."""
    w = nfc(w)
    # Remove trailing parenthetical explanations like " (noun)" or " (verb)"
    w_clean = re.sub(r"\s*\([^)]*\)", "", w).strip()
    # Remove leading/trailing quotes or asterisks
    w_clean = w_clean.strip("*\"'` ")
    return w_clean


def extract_gemini_blocks():
    md_path = f"{EXT_OUTER}/Gemini/Svarachanam_Gemini.md"
    text = open(md_path, "r", encoding="utf-8").read()
    blocks = re.findall(r"```(\w*)\n(.*?)```", text, re.DOTALL)

    # Block 0: 83 A-category nasal CSV
    b0_rows = list(csv.DictReader(io.StringIO(blocks[0][1].strip())))
    # Block 1: 83 A-category nasal JSON
    b1_json = json.loads(blocks[1][1].strip())
    # Block 2: 74 B/C/D nasal CSV
    b2_rows = list(csv.DictReader(io.StringIO(blocks[2][1].strip())))
    # Block 3: 21 audio matrix CSV
    b3_rows = list(csv.DictReader(io.StringIO(blocks[3][1].strip())))

    # Extract Table 8 (Secondary Lateral and Approximant Contrasts)
    lines = text.splitlines()
    sec_rows = []
    in_t8 = False
    t8_header = None
    for i, line in enumerate(lines):
        if line.startswith("### Table 8:"):
            in_t8 = True
            continue
        if in_t8:
            if line.strip().startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if t8_header is None:
                    t8_header = cells
                elif re.match(r"^[-:\s]+$", cells[0]):
                    continue
                else:
                    sec_rows.append(dict(zip(t8_header, cells)))
            elif t8_header is not None and not line.strip().startswith("|"):
                break

    # Check JSON vs CSV round-trip for Gemini Block 0 vs Block 1
    b0_ids = [r["pair_id"] for r in b0_rows]
    b1_ids = [e.get("pair_id", e.get("id")) for e in b1_json["entries"]]
    json_csv_diffs = []
    if b0_ids != b1_ids:
        json_csv_diffs.append(f"ID list mismatch: csv={len(b0_ids)} json={len(b1_ids)}")
    b0_by_id = {r["pair_id"]: r for r in b0_rows}
    for e in b1_json["entries"]:
        pid = e.get("pair_id", e.get("id"))
        r = b0_by_id.get(pid)
        if not r:
            json_csv_diffs.append(f"Missing in CSV: {pid}")
            continue
        w1_j = e.get("word1_script", e.get("word1", e.get("w1", "")))
        if nfc(w1_j) != nfc(r["word1_script"]):
            json_csv_diffs.append(f"{pid} word1 mismatch: json={w1_j} csv={r['word1_script']}")
    print(f"Gemini Block 0 CSV rows: {len(b0_rows)}")
    print(f"Gemini Block 1 JSON entries: {len(b1_json['entries'])}, keys={list(b1_json['entries'][0].keys())}")
    print(f"Gemini JSON vs CSV check diffs: {len(json_csv_diffs)}")
    for d in json_csv_diffs[:10]:
        print("  DIFF:", d)
    print(f"Gemini Block 2 B/C/D CSV rows: {len(b2_rows)}, classes={dict(Counter(r['confidence_class'] for r in b2_rows))}")
    print(f"Gemini Block 3 Audio CSV rows: {len(b3_rows)}")
    print(f"Gemini Table 8 Secondary rows: {len(sec_rows)}, classes={dict(Counter(r.get('Class', '') for r in sec_rows))}")
    print(f"Gemini Table 8 header: {t8_header}")

    # Save parsed Gemini files to intermediate
    os.makedirs(f"{INT_DIR}/parsed", exist_ok=True)
    json.dump(b0_rows, open(f"{INT_DIR}/parsed/gemini_nasal_A.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump(b1_json, open(f"{INT_DIR}/parsed/gemini_nasal_A_block1.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump(b2_rows, open(f"{INT_DIR}/parsed/gemini_nasal_BCD.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump(b3_rows, open(f"{INT_DIR}/parsed/gemini_audio_matrix.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump(sec_rows, open(f"{INT_DIR}/parsed/gemini_secondary.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return b0_rows, b2_rows, b3_rows, sec_rows


def inspect_gpt_overlaps():
    master_csv = list(csv.DictReader(open(f"{EXT_GPT}/MASTER_MINIMAL_PAIRS.csv", encoding="utf-8-sig")))
    master_json = json.load(open(f"{EXT_GPT}/MASTER_MINIMAL_PAIRS.json", encoding="utf-8"))
    laterals = list(csv.DictReader(open(f"{EXT_GPT}/FUTURE_LATERALS.csv", encoding="utf-8-sig")))
    rejected = list(csv.DictReader(open(f"{EXT_GPT}/REJECTED_AND_UNCERTAIN.csv", encoding="utf-8-sig")))
    district = list(csv.DictReader(open(f"{EXT_GPT}/DISTRICT_REVIEW.csv", encoding="utf-8-sig")))
    audio_inv = list(csv.DictReader(open(f"{EXT_GPT}/EXISTING_AUDIO_INVENTORY.csv", encoding="utf-8-sig")))

    m_ids = {r["pair_id"] for r in master_csv}
    m_nonA = {r["pair_id"] for r in master_csv if r["grade"] != "A"}
    l_ids = {r["pair_id"] for r in laterals}
    r_ids = {r["pair_id"] for r in rejected}
    print(f"\n=== GPT INTERNAL CONSISTENCY ===")
    print(f"MASTER CSV={len(master_csv)}, MASTER JSON={len(master_json)}, same IDs={m_ids == {x['pair_id'] for x in master_json}}")
    print(f"MASTER non-A ({len(m_nonA)}) + FUTURE_LATERALS ({len(l_ids)}) = {len(m_nonA | l_ids)}")
    print(f"REJECTED_AND_UNCERTAIN ({len(r_ids)}) == (MASTER non-A | FUTURE_LATERALS): {r_ids == (m_nonA | l_ids)}")
    if r_ids != (m_nonA | l_ids):
        print("  Only in REJECTED:", r_ids - (m_nonA | l_ids))
        print("  Missing from REJECTED:", (m_nonA | l_ids) - r_ids)
    print(f"DISTRICT_REVIEW rows: {len(district)}, IDs in MASTER: {sum(1 for d in district if d['id'] in m_ids)}")
    print(f"EXISTING_AUDIO_INVENTORY rows: {len(audio_inv)}, unique URLs: {len({a['url'] for a in audio_inv})}")
    return master_csv, laterals, rejected, district, audio_inv


def build_crosswalk(gem_A, gem_BCD, gem_sec, gpt_master, gpt_lat):
    print("\n=== PRIMARY NASAL CROSSWALK ===")
    # Normalize Gemini primary (83 A + 74 BCD = 157)
    gem_primary = []
    for r in gem_A:
        track = norm_track(r["language_variety"])
        w1 = clean_word(r["word1_script"])
        w2 = clean_word(r["word2_script"])
        gem_primary.append({
            "id": r["pair_id"],
            "grade": r["confidence_class"].strip(),
            "track": track,
            "variety": r["language_variety"].strip(),
            "contrast": r["target_contrast"].strip(),
            "w1": w1, "w2": w2,
            "raw_w1": r["word1_script"], "raw_w2": r["word2_script"],
            "s1": r["word1_meaning"], "s2": r["word2_meaning"],
            "key": (track, tuple(sorted([w1, w2]))),
            "raw": r,
        })
    for r in gem_BCD:
        track = norm_track(r["language_variety"])
        w1 = clean_word(r["word1_script"])
        w2 = clean_word(r["word2_script"])
        # Check if triplet or multi-word
        gem_primary.append({
            "id": r["candidate_id"],
            "grade": r["confidence_class"].strip(),
            "track": track,
            "variety": r["language_variety"].strip(),
            "contrast": r["target_contrast"].strip(),
            "w1": w1, "w2": w2,
            "raw_w1": r["word1_script"], "raw_w2": r["word2_script"],
            "s1": "", "s2": "",
            "key": (track, tuple(sorted([w1, w2]))),
            "raw": r,
        })

    gpt_primary = []
    for r in gpt_master:
        track = norm_track(r["language"])
        w1 = clean_word(r["word1"])
        w2 = clean_word(r["word2"])
        gpt_primary.append({
            "id": r["pair_id"],
            "grade": r["grade"].strip(),
            "track": track,
            "variety": r["variety"].strip(),
            "contrast": r["contrast"].strip(),
            "w1": w1, "w2": w2,
            "raw_w1": r["word1"], "raw_w2": r["word2"],
            "s1": r["gloss1"], "s2": r["gloss2"],
            "key": (track, tuple(sorted([w1, w2]))),
            "raw": r,
        })

    # Check internal duplicate keys within each model
    gem_key_map = defaultdict(list)
    for x in gem_primary:
        gem_key_map[x["key"]].append(x)
    gpt_key_map = defaultdict(list)
    for x in gpt_primary:
        gpt_key_map[x["key"]].append(x)

    print("Gemini internal duplicate keys (same track & sorted NFC words):")
    for k, v in gem_key_map.items():
        if len(v) > 1:
            print(f"  {k}: {[(x['id'], x['grade'], x['variety'], x['contrast']) for x in v]}")

    print("GPT internal duplicate keys (same track & sorted NFC words):")
    for k, v in gpt_key_map.items():
        if len(v) > 1:
            print(f"  {k}: {[(x['id'], x['grade'], x['variety'], x['contrast']) for x in v]}")

    all_keys = sorted(set(gem_key_map.keys()) | set(gpt_key_map.keys()))
    stats = Counter()
    grade_matrix = Counter()
    disagreements = []
    for k in all_keys:
        g_list = gem_key_map.get(k, [])
        p_list = gpt_key_map.get(k, [])
        if g_list and p_list:
            stats["both"] += 1
            g_grades = "/".join(sorted({x["grade"] for x in g_list}))
            p_grades = "/".join(sorted({x["grade"] for x in p_list}))
            grade_matrix[(g_grades, p_grades)] += 1
            if g_grades != p_grades:
                disagreements.append((k, [(x["id"], x["grade"]) for x in g_list], [(x["id"], x["grade"]) for x in p_list]))
        elif g_list:
            stats["gemini_only"] += 1
            g_grades = "/".join(sorted({x["grade"] for x in g_list}))
            grade_matrix[(g_grades, "NONE")] += 1
        else:
            stats["gpt_only"] += 1
            p_grades = "/".join(sorted({x["grade"] for x in p_list}))
            grade_matrix[("NONE", p_grades)] += 1

    print(f"\nUnique (track, word-pair) keys: {len(all_keys)} | {dict(stats)}")
    print("Grade Matrix (Gemini vs GPT):")
    for (gg, pg), cnt in sorted(grade_matrix.items()):
        print(f"  Gem={gg:5s} | GPT={pg:5s} : {cnt}")

    print(f"\nMatched Disagreements ({len(disagreements)}):")
    for k, gl, pl in disagreements:
        print(f"  {k[0]:16s} {k[1][0]} / {k[1][1]}  | Gem={gl} vs GPT={pl}")

    # Also print GPT A items vs Gemini
    print("\n=== ALL 17 GPT A ITEMS VS GEMINI ===")
    for p in [x for x in gpt_primary if x["grade"] == "A"]:
        g_hits = gem_key_map.get(p["key"], [])
        g_str = [(x["id"], x["grade"]) for x in g_hits] if g_hits else "NOT IN GEMINI"
        print(f"  {p['id']:12s} {p['track']:16s} {p['w1']} / {p['w2']} ({p['s1']} / {p['s2']}) -> Gem: {g_str}")

    # Secondary crosswalk
    print("\n=== SECONDARY LATERALS / APPROXIMANTS CROSSWALK ===")
    gem_sec_keys = defaultdict(list)
    for r in gem_sec:
        track = norm_track(r.get("Language", ""))
        forms_raw = r.get("Native Script Forms", "")
        words = [clean_word(w) for w in re.split(r"\s*/\s*", forms_raw) if clean_word(w)]
        key = (track, tuple(sorted(words)))
        gem_sec_keys[key].append((r.get("Set ID"), r.get("Class", ""), words))

    gpt_lat_keys = defaultdict(list)
    for r in gpt_lat:
        track = norm_track(r["language"])
        words = [clean_word(r["word1"]), clean_word(r["word2"])]
        key = (track, tuple(sorted(words)))
        gpt_lat_keys[key].append((r["pair_id"], r["grade"], words))

    both_sec = set(gem_sec_keys.keys()) & set(gpt_lat_keys.keys())
    # Also check if GPT pairs are subsets of Gemini triplets!
    subset_matches = []
    for k_gpt, v_gpt in gpt_lat_keys.items():
        if k_gpt in gem_sec_keys:
            continue
        t_gpt, w_gpt = k_gpt
        for k_gem, v_gem in gem_sec_keys.items():
            t_gem, w_gem = k_gem
            if t_gpt == t_gem and set(w_gpt).issubset(set(w_gem)):
                subset_matches.append((k_gpt, v_gpt, k_gem, v_gem))
    print(f"Gemini secondary sets: {len(gem_sec)} (unique keys={len(gem_sec_keys)})")
    print(f"GPT secondary pairs: {len(gpt_lat)} (unique keys={len(gpt_lat_keys)})")
    print(f"Exact secondary matches: {len(both_sec)}")
    print(f"GPT pair is subset of Gemini triplet: {len(subset_matches)}")
    for sm in subset_matches:
        print(f"  SUBSET: GPT {sm[1]} subset of Gem {sm[3]}")


if __name__ == "__main__":
    gA, gBCD, gAud, gSec = extract_gemini_blocks()
    pM, pL, pR, pD, pAud = inspect_gpt_overlaps()
    build_crosswalk(gA, gBCD, gSec, pM, pL)

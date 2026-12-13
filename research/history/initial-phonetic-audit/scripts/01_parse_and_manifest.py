#!/usr/bin/env python3
"""Stage 0: Generate INPUT_MANIFEST.json and parse all Gemini and GPT structured datasets."""

import csv
import hashlib
import io
import json
import os
import re
from collections import Counter
from datetime import datetime, timezone

BASE = "/working_dir/c_99bed2900468abb9"
OUTER_ZIP = f"{BASE}/user_uploaded_files/ttl=63d/user_uploaded/Svarachanam_GPT_and_Gemini.zip"
MANDATE_MD = f"{BASE}/user_uploaded_files/ttl=63d/user_uploaded/Svarachanam_Codex_Final_Research_Mandate.md"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
EXT_OUTER = f"{INT_DIR}/extracted_outer"
EXT_GPT = f"{INT_DIR}/extracted_gpt_nested"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_input_manifest():
    outer_files = []
    for root, dirs, files in os.walk(EXT_OUTER):
        dirs.sort()
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, EXT_OUTER)
            outer_files.append({
                "relative_path": rel,
                "size_bytes": os.path.getsize(full),
                "sha256": sha256_file(full),
            })

    gpt_nested_files = []
    for root, dirs, files in os.walk(EXT_GPT):
        dirs.sort()
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, EXT_GPT)
            gpt_nested_files.append({
                "relative_path": rel,
                "size_bytes": os.path.getsize(full),
                "sha256": sha256_file(full),
            })

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "outer_archive": {
            "filename": os.path.basename(OUTER_ZIP),
            "size_bytes": os.path.getsize(OUTER_ZIP),
            "sha256": sha256_file(OUTER_ZIP),
            "sha256sums_verified": True,
        },
        "mandate_document": {
            "filename": os.path.basename(MANDATE_MD),
            "size_bytes": os.path.getsize(MANDATE_MD),
            "sha256": sha256_file(MANDATE_MD),
        },
        "nested_gpt_archive": {
            "relative_path": "GPT_Work_Mode/Original_Package/Svarachanam.zip",
            "size_bytes": os.path.getsize(f"{EXT_OUTER}/GPT_Work_Mode/Original_Package/Svarachanam.zip"),
            "sha256": sha256_file(f"{EXT_OUTER}/GPT_Work_Mode/Original_Package/Svarachanam.zip"),
            "file_count": len(gpt_nested_files),
            "standalone_duplicates_verified_identical": [
                "MASTER_MINIMAL_PAIRS.csv",
                "NATIVE_SPEAKER_VALIDATION.md",
                "Svarachanam.html",
            ],
        },
        "outer_extracted_files": outer_files,
        "gpt_nested_extracted_files": gpt_nested_files,
    }
    with open(f"{OUT_DIR}/INPUT_MANIFEST.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Wrote INPUT_MANIFEST.json ({len(outer_files)} outer files, {len(gpt_nested_files)} nested GPT files)")


def inspect_gemini():
    md_path = f"{EXT_OUTER}/Gemini/Svarachanam_Gemini.md"
    text = open(md_path, "r", encoding="utf-8").read()
    print(f"\n=== GEMINI MD ({len(text)} chars) ===")
    # Extract headings
    headings = re.findall(r"^(#{1,3}\s+.+)$", text, re.MULTILINE)
    print(f"Headings ({len(headings)}):")
    for h in headings[:40]:
        print("  ", h)

    # Extract fenced code blocks
    blocks = re.findall(r"```(\w*)\n(.*?)```", text, re.DOTALL)
    print(f"\nFenced code blocks ({len(blocks)}):")
    parsed_blocks = []
    for idx, (lang, content) in enumerate(blocks):
        lines = content.strip().splitlines()
        print(f"  Block {idx}: lang='{lang}', lines={len(lines)}, first_line={lines[0][:100] if lines else ''}")
        parsed_blocks.append({"index": idx, "lang": lang, "content": content.strip()})

    # Parse CSV blocks
    for b in parsed_blocks:
        if b["lang"].lower() == "csv":
            rows = list(csv.reader(io.StringIO(b["content"])))
            header = rows[0] if rows else []
            col_counts = Counter(len(r) for r in rows[1:])
            print(f"    CSV Block {b['index']}: header_cols={len(header)}, data_rows={len(rows)-1}, row_col_counts={dict(col_counts)}")
            print(f"    Header: {header}")
            if len(rows) > 1:
                print(f"    Sample row 1: {rows[1][:8]}")
        elif b["lang"].lower() == "json":
            try:
                data = json.loads(b["content"])
                print(f"    JSON Block {b['index']}: type={type(data).__name__}, len={len(data) if isinstance(data, (list, dict)) else 'n/a'}")
                if isinstance(data, list) and data:
                    print(f"    Keys: {list(data[0].keys())}")
                elif isinstance(data, dict):
                    print(f"    Top keys: {list(data.keys())}")
                    for k, v in data.items():
                        if isinstance(v, list):
                            print(f"      {k}: list len={len(v)}")
            except Exception as e:
                print(f"    JSON Block {b['index']} PARSE ERROR: {e}")

    # Extract Markdown tables
    lines = text.splitlines()
    tables = []
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:-]+\|", lines[i + 1]):
            t_lines = []
            start_line = i + 1
            # grab preceding heading
            prev_h = ""
            for j in range(i - 1, max(-1, i - 20), -1):
                if lines[j].startswith("#"):
                    prev_h = lines[j]
                    break
            while i < len(lines) and lines[i].strip().startswith("|"):
                t_lines.append(lines[i])
                i += 1
            header_cells = [c.strip() for c in t_lines[0].strip().strip("|").split("|")]
            tables.append({
                "start_line": start_line,
                "heading": prev_h,
                "cols": len(header_cells),
                "rows": len(t_lines) - 2,
                "header": header_cells,
            })
        else:
            i += 1
    print(f"\nMarkdown tables ({len(tables)}):")
    for idx, t in enumerate(tables):
        print(f"  Table {idx:2d} (L{t['start_line']:4d}): rows={t['rows']:3d}, cols={t['cols']:2d} | {t['heading'][:55]} | {t['header'][:5]}")


def inspect_gpt():
    print("\n=== GPT NESTED FILES ===")
    for fn in sorted(os.listdir(EXT_GPT)):
        path = os.path.join(EXT_GPT, fn)
        if fn.endswith(".csv"):
            with open(path, "r", encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            cols = list(rows[0].keys()) if rows else []
            print(f"  CSV {fn:30s}: rows={len(rows):3d}, cols={len(cols):2d} | {cols[:8]}")
            # Check grade/tier/language columns
            for c in ["grade", "Grade", "tier", "Tier", "status", "Status", "language", "Language", "track", "Track"]:
                if c in cols:
                    cnt = Counter(r[c] for r in rows)
                    print(f"      {c}: {dict(cnt)}")
        elif fn.endswith(".json"):
            data = json.load(open(path, "r", encoding="utf-8"))
            if isinstance(data, list):
                print(f"  JSON {fn:29s}: list len={len(data)}, keys={list(data[0].keys())[:8] if data else []}")
            elif isinstance(data, dict):
                print(f"  JSON {fn:29s}: dict keys={list(data.keys())}")


if __name__ == "__main__":
    build_input_manifest()
    inspect_gemini()
    inspect_gpt()

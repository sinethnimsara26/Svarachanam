#!/usr/bin/env python3
"""Stage 2 & 4: Batch lexical verification of ALL candidate words via live English Wiktionary API + parsing UCLA 1973 & Funetics j3."""

import csv
import json
import os
import re
import time
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

BASE = "/working_dir/c_99bed2900468abb9"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
EXT_GPT = f"{INT_DIR}/extracted_gpt_nested"
INT_P = f"{INT_DIR}/parsed"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA})
WIKT_API = "https://en.wiktionary.org/w/api.php"
SEARCH_LOG = f"{OUT_DIR}/SEARCH_LOG.jsonl"


def log_search(entry):
    entry["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    with open(SEARCH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def nfc(s):
    return unicodedata.normalize("NFC", (s or "").strip())


def clean_word(w):
    w = nfc(w)
    return re.sub(r"\s*\([^)]*\)", "", w).strip().strip("*\"'` ")


def parse_ucla_and_funetics():
    print("=== UCLA 1973 MALAYALAM WORD LIST ===")
    ucla_html = open(f"{OUT_DIR}/evidence/ucla_1973.html", encoding="utf-8").read()
    soup = BeautifulSoup(ucla_html, "lxml")
    rows = []
    for tr in soup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        if cells:
            rows.append(cells)
    for i, r in enumerate(rows[:25]):
        print(f"  Row {i:2d}: {r}")

    print("\n=== FUNETICS J3 JAFFNA TAMIL ===")
    fun_html = open(f"{OUT_DIR}/evidence/funetics_j3.html", encoding="utf-8").read()
    fsoup = BeautifulSoup(fun_html, "lxml")
    for tr in fsoup.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        if cells:
            print("  Table:", cells)
    audio_tags = fsoup.find_all(["audio", "source"])
    print(f"  Audio tags found: {len(audio_tags)}")
    for a in audio_tags[:10]:
        print("   ", a.attrs)
    # Also find any mp3/wav/ogg links in funetics HTML
    media_urls = sorted(set(re.findall(r'https?://[^\s"\'<>]+\.(?:mp3|wav|ogg|m4a)', fun_html, re.I)))
    rel_media = sorted(set(re.findall(r'["\']([^"\']+\.(?:mp3|wav|ogg|m4a))["\']', fun_html, re.I)))
    print("  Media URLs in Funetics HTML:", media_urls[:10], rel_media[:10])


def fetch_wiktionary_batch(words):
    """Fetch wikitext for up to 50 titles per request from en.wiktionary.org."""
    results = {}
    unique_words = sorted(set(w for w in words if w and len(w) <= 35 and "/" not in w))
    for i in range(0, len(unique_words), 45):
        batch = unique_words[i:i + 45]
        try:
            r = SESSION.get(WIKT_API, params={
                "action": "query",
                "titles": "|".join(batch),
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "format": "json",
            }, timeout=25)
            data = r.json() if r.status_code == 200 else {}
        except Exception as e:
            data = {"error": str(e)}
        log_search({
            "source": "en_wiktionary_api",
            "query_type": "revisions_batch",
            "count": len(batch),
            "status": "ok" if "query" in data else "error",
        })
        pages = data.get("query", {}).get("pages", {})
        for pid, pinfo in pages.items():
            title = nfc(pinfo.get("title", ""))
            if "missing" in pinfo:
                results[title] = {"exists": False, "sections": {}}
                continue
            revs = pinfo.get("revisions", [])
            wikitext = revs[0].get("slots", {}).get("main", {}).get("*", "") if revs else ""
            # Split by top-level language sections ==Language==
            sec_matches = list(re.finditer(r"^==\s*([^=\n]+?)\s*==\s*$", wikitext, re.MULTILINE))
            sections = {}
            for idx, m in enumerate(sec_matches):
                lang_name = m.group(1).strip()
                start = m.end()
                end = sec_matches[idx + 1].start() if idx + 1 < len(sec_matches) else len(wikitext)
                sec_body = wikitext[start:end]
                # Extract IPA templates/lines
                ipas = re.findall(r"\{\{(?:mr-IPA|ml-IPA|kn-IPA|ta-IPA|IPA\|[^}]+)\}\}", sec_body)
                # Extract definition lines starting with # (not #* or #:)
                defs = []
                for dl in re.findall(r"^#\s+([^\n]+)$", sec_body, re.MULTILINE):
                    if not dl.startswith(("*", ":")):
                        # strip simple wiki markup
                        clean_d = re.sub(r"\[\[(?:[^|\]]+\|)?([^\]]+)\]\]", r"\1", dl)
                        clean_d = re.sub(r"\{\{lb\|[^|]+\|([^}]+)\}\}", r"[\1]", clean_d)
                        clean_d = re.sub(r"\{\{[^}]+\}\}", "", clean_d).strip()
                        if clean_d:
                            defs.append(clean_d[:140])
                # Check audio links
                audios = re.findall(r"\{\{audio\|[^}]+\}\}", sec_body)
                sections[lang_name] = {
                    "has_section": True,
                    "ipa_templates": ipas[:6],
                    "definitions": defs[:6],
                    "audio_templates": audios[:6],
                    "length_chars": len(sec_body),
                }
            results[title] = {
                "exists": True,
                "url": f"https://en.wiktionary.org/wiki/{title}",
                "languages_present": list(sections.keys()),
                "sections": sections,
            }
        time.sleep(0.12)
    return results


def main():
    parse_ucla_and_funetics()

    # Collect ALL unique words from Gemini A, Gemini BCD, Gemini Secondary, GPT Master, GPT Laterals
    all_words = set()
    for r in json.load(open(f"{INT_P}/gemini_nasal_A.json", encoding="utf-8")):
        all_words.add(clean_word(r["word1_script"]))
        all_words.add(clean_word(r["word2_script"]))
    for r in json.load(open(f"{INT_P}/gemini_nasal_BCD.json", encoding="utf-8")):
        for w in re.split(r"\s*/\s*", r["word1_script"]): all_words.add(clean_word(w))
        for w in re.split(r"\s*/\s*", r["word2_script"]): all_words.add(clean_word(w))
    for r in json.load(open(f"{INT_P}/gemini_secondary.json", encoding="utf-8")):
        for w in re.split(r"\s*/\s*", r.get("Native Script Forms", "")): all_words.add(clean_word(w))
    for r in csv.DictReader(open(f"{EXT_GPT}/MASTER_MINIMAL_PAIRS.csv", encoding="utf-8-sig")):
        all_words.add(clean_word(r["word1"]))
        all_words.add(clean_word(r["word2"]))
    for r in csv.DictReader(open(f"{EXT_GPT}/FUTURE_LATERALS.csv", encoding="utf-8-sig")):
        all_words.add(clean_word(r["word1"]))
        all_words.add(clean_word(r["word2"]))

    # Filter out non-words or long prose descriptions
    clean_words = sorted(w for w in all_words if w and len(w) <= 25 and not re.search(r"[A-Za-z]", w))
    print(f"\nQuerying English Wiktionary API for {len(clean_words)} unique native-script words...")
    wikt_data = fetch_wiktionary_batch(clean_words)

    out_path = f"{OUT_DIR}/evidence/wiktionary_lexical_audit.json"
    json.dump({
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "total_words_queried": len(clean_words),
        "entries": wikt_data,
    }, open(out_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    found = sum(1 for v in wikt_data.values() if v.get("exists"))
    print(f"Saved {out_path}: {found}/{len(wikt_data)} words have an English Wiktionary page.")

    # Quick check on key disputed Marathi words (Hindi vs Marathi!)
    print("\n=== KEY DISPUTED WORDS CHECK (WIKTIONARY LANGUAGES) ===")
    for w in ["मन", "मण", "घन", "घण", "तन", "तण", "काना", "काणा", "कोन", "कोण", "खून", "खूण", "सन", "सण", "तान", "ताण", "वन", "वण", "पेन", "पेण", "जन", "जण", "आण", "ആണ", "ആണ്", "പനം", "பனம்", "பணம்", "என்", "எண்", "உன்", "உண்"]:
        e = wikt_data.get(nfc(w), {})
        if e.get("exists"):
            langs = e.get("languages_present", [])
            defs_map = {L: e["sections"][L]["definitions"][:2] for L in langs if L in ("Marathi", "Hindi", "Malayalam", "Kannada", "Tamil")}
            print(f"  {w:8s}: langs={langs[:6]} | defs={defs_map}")
        else:
            print(f"  {w:8s}: NOT ON EN.WIKTIONARY")


if __name__ == "__main__":
    main()

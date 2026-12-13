#!/usr/bin/env python3
"""Stage 1 & 3 (Fixed): Inspect 40 verified Commons leads, run working CirrusSearch audio discovery, and fetch Funetics/UCLA/OpenSLR metadata."""

import csv
import json
import os
import re
import time
import unicodedata
import urllib.parse
from collections import defaultdict
from datetime import datetime, timezone

import requests

BASE = "/working_dir/c_99bed2900468abb9"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
EXT_GPT = f"{INT_DIR}/extracted_gpt_nested"
INT_P = f"{INT_DIR}/parsed"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA})
API_URL = "https://commons.wikimedia.org/w/api.php"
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


def api_get(params, retries=3):
    params = dict(params)
    params["format"] = "json"
    for attempt in range(retries):
        try:
            r = SESSION.get(API_URL, params=params, timeout=20)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503):
                time.sleep(1.5 * (attempt + 1))
                continue
            return {"error": f"HTTP {r.status_code}"}
        except Exception as e:
            time.sleep(1.0 * (attempt + 1))
            if attempt == retries - 1:
                return {"error": str(e)}
    return {"error": "max_retries"}


def fetch_file_metadata(titles):
    results = {}
    unique_titles = sorted(set(titles))
    for i in range(0, len(unique_titles), 40):
        batch = unique_titles[i:i + 40]
        data = api_get({
            "action": "query",
            "titles": "|".join(batch),
            "prop": "imageinfo",
            "iiprop": "url|sha1|mime|size|timestamp|user|extmetadata",
            "redirects": 1,
        })
        q = data.get("query", {})
        for pid, pinfo in q.get("pages", {}).items():
            title = pinfo.get("title", "")
            if "missing" in pinfo:
                results[title] = {"exists": False, "title": title}
                continue
            ii = (pinfo.get("imageinfo") or [{}])[0]
            ext = ii.get("extmetadata", {})
            def get_ext(k):
                return ext.get(k, {}).get("value", "") if isinstance(ext.get(k), dict) else ""
            results[title] = {
                "exists": True,
                "pageid": pinfo.get("pageid"),
                "title": title,
                "canonical_url": f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
                "download_url": ii.get("url", ""),
                "sha1": ii.get("sha1", ""),
                "mime": ii.get("mime", ""),
                "size": ii.get("size", 0),
                "timestamp": ii.get("timestamp", ""),
                "uploader": ii.get("user", ""),
                "artist_raw": get_ext("Artist"),
                "license_short": get_ext("LicenseShortName"),
                "license_url": get_ext("LicenseUrl"),
                "usage_terms": get_ext("UsageTerms"),
                "attribution": get_ext("Attribution"),
                "date_original": get_ext("DateTimeOriginal"),
                "description_raw": get_ext("ImageDescription"),
            }
        time.sleep(0.15)
    return results


def search_commons_audio_exact(lang_code, word):
    """Use simple CirrusSearch filetype:audio + exact word, then filter exact filename match."""
    lang_markers = {
        "mar": ["LL-Q1571", "Mr-", "Marathi"],
        "mal": ["LL-Q36236", "Ml-", "Malayalam"],
        "kan": ["LL-Q33673", "Kn-", "Kannada"],
        "tam": ["LL-Q5885", "Ta-", "Tamil"],
    }[lang_code]
    q_str = f'filetype:audio "{word}"'
    data = api_get({
        "action": "query",
        "list": "search",
        "srnamespace": 6,
        "srsearch": q_str,
        "srlimit": 30,
    })
    hits = []
    for item in data.get("query", {}).get("search", []):
        t = item.get("title", "")
        if not re.search(r"\.(wav|ogg|oga|flac|mp3|opus)$", t, re.I):
            continue
        # Must match language marker (or script is unique for ml/kn/ta; Devanagari needs mar marker!)
        if lang_code == "mar":
            if not any(m.lower() in t.lower() for m in lang_markers):
                continue
        base = re.sub(r"\.(wav|ogg|oga|flac|mp3|opus)$", "", t, flags=re.I)
        # Extract final token after '-' or ':'
        parts = re.split(r"[-:]", base)
        last_part = nfc(parts[-1].strip().replace("_", " "))
        # Also allow trailing " 1" or " (1)"
        last_clean = re.sub(r"\s*\(\d+\)$|\s+\d+$", "", last_part).strip()
        if last_clean == nfc(word):
            hits.append(t)
    log_search({
        "source": "wikimedia_commons_api",
        "query_type": "filetype_audio_word",
        "lang": lang_code,
        "word": word,
        "raw_hits": len(data.get("query", {}).get("search", [])),
        "exact_hits": len(hits),
    })
    return hits


def main():
    prev = json.load(open(f"{OUT_DIR}/evidence/commons_audio_discovery.json", encoding="utf-8"))
    meta = prev["file_metadata"]
    print("=== 40 EXPLICIT LEADS VERIFIED ON COMMONS ===")
    for t, m in sorted(meta.items()):
        art = re.sub(r"<[^>]+>", "", m.get("artist_raw", "")).strip().replace("\n", " ")[:45]
        print(f"  {t[:52]:52s} | {m['license_short']:14s} | up={m['uploader'][:18]:18s} | art={art} | {m['date_original'][:10] or m['timestamp'][:10]}")

    # Now run working search for all unique words across Gemini A + GPT Master + Priority Secondary
    words_by_lang = defaultdict(set)
    for r in json.load(open(f"{INT_P}/gemini_nasal_A.json", encoding="utf-8")):
        lv = r["language_variety"].lower()
        lc = "mar" if "marathi" in lv else "mal" if "malayalam" in lv else "kan" if "kannada" in lv else "tam"
        words_by_lang[lc].add(clean_word(r["word1_script"]))
        words_by_lang[lc].add(clean_word(r["word2_script"]))
    for r in csv.DictReader(open(f"{EXT_GPT}/MASTER_MINIMAL_PAIRS.csv", encoding="utf-8-sig")):
        lv = r["language"].lower()
        lc = "mar" if "marathi" in lv else "mal" if "malayalam" in lv else "kan" if "kannada" in lv else "tam"
        words_by_lang[lc].add(clean_word(r["word1"]))
        words_by_lang[lc].add(clean_word(r["word2"]))
    # Priority secondary triplets + Tamil/Malayalam lateral pairs
    for r in json.load(open(f"{INT_P}/gemini_secondary.json", encoding="utf-8")):
        lv = r.get("Language", "").lower()
        lc = "mar" if "marathi" in lv else "mal" if "malayalam" in lv else "kan" if "kannada" in lv else "tam"
        sid = r.get("Set ID", "")
        if "T0" in sid or sid.endswith(("01", "02", "03")):
            for w in re.split(r"\s*/\s*", r.get("Native Script Forms", "")):
                cw = clean_word(w)
                if cw:
                    words_by_lang[lc].add(cw)

    word_to_files = {}
    all_titles = set(meta.keys())
    for lc, wset in sorted(words_by_lang.items()):
        for w in sorted(wset):
            if not w or len(w) > 30:
                continue
            hits = search_commons_audio_exact(lc, w)
            word_to_files[f"{lc}:{w}"] = hits
            all_titles.update(hits)
            time.sleep(0.06)

    new_titles = sorted(all_titles - set(meta.keys()))
    print(f"\nDiscovered {len(new_titles)} NEW Commons audio files beyond the 40 explicit leads!")
    if new_titles:
        new_meta = fetch_file_metadata(new_titles)
        meta.update(new_meta)

    out_path = f"{OUT_DIR}/evidence/commons_audio_discovery.json"
    json.dump({
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "explicit_lead_titles": prev["explicit_lead_titles"],
        "word_to_files": word_to_files,
        "file_metadata": meta,
    }, open(out_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    # Summarize hits per language
    for lc in ("mar", "mal", "kan", "tam"):
        hits_w = [k.split(":", 1)[1] for k, v in word_to_files.items() if k.startswith(f"{lc}:") and v]
        total_f = sum(len(v) for k, v in word_to_files.items() if k.startswith(f"{lc}:"))
        print(f"  {lc}: {len(hits_w)} words with hits ({total_f} file matches)")


if __name__ == "__main__":
    main()

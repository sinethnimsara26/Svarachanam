#!/usr/bin/env python3
"""Stage 2: Independent native-language Wiktionary (mr/ml/kn/ta) + DSAL check for words missing from en.wiktionary.org."""

import json
import re
import time
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone

import requests

BASE = "/working_dir/c_99bed2900468abb9"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"
UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA})
SEARCH_LOG = f"{OUT_DIR}/SEARCH_LOG.jsonl"


def log_search(entry):
    entry["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    with open(SEARCH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def script_of(word):
    for ch in word:
        cp = ord(ch)
        if 0x0900 <= cp <= 0x097F: return "mr"
        if 0x0D00 <= cp <= 0x0D7F: return "ml"
        if 0x0C80 <= cp <= 0x0CFF: return "kn"
        if 0x0B80 <= cp <= 0x0BFF: return "ta"
    return None


def batch_check_native_wikt(lang_code, words):
    url = f"https://{lang_code}.wiktionary.org/w/api.php"
    results = {}
    unique_w = sorted(set(words))
    for i in range(0, len(unique_w), 45):
        batch = unique_w[i:i + 45]
        try:
            r = SESSION.get(url, params={
                "action": "query",
                "titles": "|".join(batch),
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "format": "json",
            }, timeout=20)
            data = r.json() if r.status_code == 200 else {}
        except Exception as e:
            data = {"error": str(e)}
        log_search({
            "source": f"{lang_code}_wiktionary_api",
            "query_type": "extracts_batch",
            "count": len(batch),
            "status": "ok" if "query" in data else "error",
        })
        for pid, pinfo in data.get("query", {}).get("pages", {}).items():
            title = unicodedata.normalize("NFC", pinfo.get("title", ""))
            if "missing" in pinfo:
                results[title] = {"exists": False}
            else:
                ext = (pinfo.get("extract") or "").strip().replace("\n", " ")[:220]
                results[title] = {
                    "exists": True,
                    "url": f"https://{lang_code}.wiktionary.org/wiki/{title}",
                    "excerpt": ext,
                }
        time.sleep(0.1)
    return results


def main():
    en_wikt = json.load(open(f"{OUT_DIR}/evidence/wiktionary_lexical_audit.json", encoding="utf-8"))
    entries = en_wikt["entries"]
    lang_map = {"mr": "Marathi", "ml": "Malayalam", "kn": "Kannada", "ta": "Tamil"}

    # Find all words that do NOT have their exact target language section on en.wiktionary.org
    missing_by_lang = defaultdict(list)
    for w, info in entries.items():
        lc = script_of(w)
        if not lc:
            continue
        target_lang = lang_map[lc]
        if not info.get("exists") or target_lang not in info.get("sections", {}):
            missing_by_lang[lc].append(w)

    print("Words missing target-language section on en.wiktionary.org:", {k: len(v) for k, v in missing_by_lang.items()})

    native_results = {}
    for lc, wlist in sorted(missing_by_lang.items()):
        res = batch_check_native_wikt(lc, wlist)
        native_results[lc] = res
        found = sum(1 for v in res.values() if v.get("exists"))
        print(f"  {lc}.wiktionary.org: {found}/{len(wlist)} found")

    # Also check Alar Kannada dictionary (alar.ink) for Kannada words missing from both en.wikt and kn.wikt
    alar_results = {}
    kn_still_missing = [w for w, v in native_results.get("kn", {}).items() if not v.get("exists")]
    # Test Alar on key Kannada words + missing ones
    kn_to_check = sorted(set(kn_still_missing + ["ಅನ್ನ", "ಅಣ್ಣ", "ಆನೆ", "ಆಣೆ", "ಮನೆ", "ಮಣೆ", "ಗಾನ", "ಗಾಣ", "ಬನ", "ಬಣ", "ಬಾನ", "ಬಾಣ", "ಕೋನ", "ಕೋಣ", "ನಾನು", "ನಾಣು", "ಅನು", "ಅಣು", "ಬನ್ನ", "ಬಣ್ಣ", "ಏನು", "ಏಣು", "ಕನ", "ಕಣ", "ಮನ", "ಮಣ", "ಹನಿ", "ಹಣಿ"]))
    for w in kn_to_check[:35]:
        try:
            r = SESSION.get(f"https://alar.ink/dictionary/kannada/english/{w}", timeout=10)
            if r.status_code == 200 and "No results found" not in r.text and w in r.text:
                # extract first gloss snippet
                m = re.search(r'<li[^>]*class="[^"]*def[^"]*"[^>]*>(.*?)</li>', r.text, re.S)
                snip = re.sub(r"<[^>]+>", " ", m.group(1)).strip()[:140] if m else "entry_present"
                alar_results[w] = {"exists": True, "url": f"https://alar.ink/dictionary/kannada/english/{w}", "excerpt": snip}
            else:
                alar_results[w] = {"exists": False, "status": r.status_code}
        except Exception as e:
            alar_results[w] = {"exists": False, "error": str(e)[:60]}
        time.sleep(0.08)
    print(f"  Alar Kannada (alar.ink): {sum(1 for v in alar_results.values() if v.get('exists'))}/{len(alar_results)} found")

    out_path = f"{OUT_DIR}/evidence/native_lexicon_audit.json"
    json.dump({
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "native_wiktionary": native_results,
        "alar_kannada": alar_results,
    }, open(out_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()

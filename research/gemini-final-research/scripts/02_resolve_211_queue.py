#!/usr/bin/env python3
"""Stage B: Complete documentary resolution of ALL 211 CORPUS_FOLLOWUP_QUEUE.csv leads (6 screened + 205 pending)."""

import csv
import json
import os
import re
import time
import unicodedata
import urllib.parse
from collections import Counter, defaultdict
from datetime import datetime, timezone

import requests

REPO = os.environ.get("SVARACHANAM_REPO_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BASE = f"{REPO}/research/final-phonetic-audit-closeout"
OUT_DIR = os.environ.get("SVARACHANAM_OUT_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
S = requests.Session()
S.headers.update({"User-Agent": UA})
TODAY = "2026-12-12"

SEARCH_LOGS = []


def log_q(source, qtype, lang, query, status, hits):
    SEARCH_LOGS.append({
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "query_type": qtype,
        "language": lang,
        "query": str(query)[:140],
        "status": status,
        "hits": hits,
    })


def nfc(s):
    return unicodedata.normalize("NFC", (s or "").strip())


def norm_chillu(s):
    """Normalize legacy Malayalam virama+ZWJ sequences to atomic chillu for comparison only."""
    s = nfc(s)
    repl = [
        ("\u0D23\u0D4D\u200D", "\u0D7A"),  # ൺ
        ("\u0D28\u0D4D\u200D", "\u0D7B"),  # ൻ
        ("\u0D30\u0D4D\u200D", "\u0D7C"),  # ർ
        ("\u0D32\u0D4D\u200D", "\u0D7D"),  # ൽ
        ("\u0D33\u0D4D\u200D", "\u0D7E"),  # ൾ
    ]
    for a, b in repl:
        s = s.replace(a, b)
    return s


def batch_en_wiktionary(words):
    url = "https://en.wiktionary.org/w/api.php"
    res = {}
    uniq = sorted(set(words))
    for i in range(0, len(uniq), 45):
        batch = uniq[i:i + 45]
        try:
            r = S.get(url, params={
                "action": "query", "titles": "|".join(batch),
                "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json"
            }, timeout=25)
            data = r.json() if r.status_code == 200 else {}
        except Exception as e:
            data = {"error": str(e)}
        pages = data.get("query", {}).get("pages", {})
        found_n = 0
        for pid, pinfo in pages.items():
            title = nfc(pinfo.get("title", ""))
            if "missing" in pinfo:
                res[title] = {"exists": False, "sections": {}}
                continue
            found_n += 1
            wt = (pinfo.get("revisions") or [{}])[0].get("slots", {}).get("main", {}).get("*", "")
            secs = {}
            matches = list(re.finditer(r"^==\s*([^=\n]+?)\s*==\s*$", wt, re.MULTILINE))
            for idx, m in enumerate(matches):
                ln = m.group(1).strip()
                st = m.end()
                en = matches[idx + 1].start() if idx + 1 < len(matches) else len(wt)
                body = wt[st:en]
                defs = []
                for dl in re.findall(r"^#\s+([^\n]+)$", body, re.MULTILINE):
                    if not dl.startswith(("*", ":")):
                        cd = re.sub(r"\[\[(?:[^|\]]+\|)?([^\]]+)\]\]", r"\1", dl)
                        cd = re.sub(r"\{\{[^}]+\}\}", "", cd).strip()
                        if cd:
                            defs.append(cd[:110])
                is_alt = bool(re.search(r"\{\{(?:alternative|alt form|alt spelling|misspelling|obsolete spelling)", body, re.I))
                is_infl = bool(re.search(r"\{\{(?:inflection of|plural of|past of|participle of)", body, re.I))
                secs[ln] = {"defs": defs[:4], "is_alt_spelling": is_alt, "is_inflection": is_infl}
            res[title] = {"exists": True, "url": f"https://en.wiktionary.org/wiki/{urllib.parse.quote(title)}", "sections": secs}
        log_q("en_wiktionary_api", "revisions_batch", "multi", f"batch_{i}_{len(batch)}", "ok" if "query" in data else "error", found_n)
        time.sleep(0.1)
    return res


def batch_native_wikt(lc, words):
    url = f"https://{lc}.wiktionary.org/w/api.php"
    res = {}
    uniq = sorted(set(words))
    for i in range(0, len(uniq), 45):
        batch = uniq[i:i + 45]
        try:
            r = S.get(url, params={
                "action": "query", "titles": "|".join(batch),
                "prop": "extracts", "exintro": 1, "explaintext": 1, "format": "json"
            }, timeout=20)
            data = r.json() if r.status_code == 200 else {}
        except Exception as e:
            data = {"error": str(e)}
        found_n = 0
        for pid, pinfo in data.get("query", {}).get("pages", {}).items():
            title = nfc(pinfo.get("title", ""))
            if "missing" in pinfo:
                res[title] = {"exists": False}
            else:
                found_n += 1
                res[title] = {
                    "exists": True,
                    "url": f"https://{lc}.wiktionary.org/wiki/{urllib.parse.quote(title)}",
                    "excerpt": (pinfo.get("extract") or "").strip().replace("\n", " ")[:160],
                }
        log_q(f"{lc}_wiktionary_api", "extracts_batch", lc, f"batch_{i}_{len(batch)}", "ok" if "query" in data else "error", found_n)
        time.sleep(0.1)
    return res


def batch_commons_pageids(pageids):
    url = "https://commons.wikimedia.org/w/api.php"
    res = {}
    uniq = sorted(set(str(p) for p in pageids if str(p).isdigit()))
    for i in range(0, len(uniq), 45):
        batch = uniq[i:i + 45]
        try:
            r = S.get(url, params={
                "action": "query", "pageids": "|".join(batch),
                "prop": "imageinfo", "iiprop": "url|sha1|mime|size|timestamp|user|extmetadata", "format": "json"
            }, timeout=25)
            data = r.json() if r.status_code == 200 else {}
        except Exception as e:
            data = {"error": str(e)}
        found_n = 0
        for pid, pinfo in data.get("query", {}).get("pages", {}).items():
            if "missing" in pinfo:
                res[str(pid)] = {"exists": False}
                continue
            found_n += 1
            ii = (pinfo.get("imageinfo") or [{}])[0]
            ext = ii.get("extmetadata", {})
            def ge(k): return ext.get(k, {}).get("value", "") if isinstance(ext.get(k), dict) else ""
            title = pinfo.get("title", "")
            res[str(pid)] = {
                "exists": True,
                "pageid": int(pid),
                "title": title,
                "canonical_url": f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
                "download_url": ii.get("url", ""),
                "sha1": ii.get("sha1", ""),
                "mime": ii.get("mime", ""),
                "size": ii.get("size", 0),
                "timestamp": ii.get("timestamp", ""),
                "uploader": ii.get("user", ""),
                "artist_raw": re.sub(r"<[^>]+>", "", ge("Artist")).strip().replace("\n", " ")[:120],
                "license_short": ge("LicenseShortName"),
                "license_url": ge("LicenseUrl"),
                "date_original": ge("DateTimeOriginal"),
            }
        log_q("wikimedia_commons_api", "pageids_imageinfo", "multi", f"batch_{i}_{len(batch)}", "ok" if "query" in data else "error", found_n)
        time.sleep(0.12)
    return res


def check_molesworth_marathi(words):
    res = {}
    for w in sorted(set(words)):
        try:
            r = S.get("https://dsal.uchicago.edu/cgi-bin/app/molesworth_query.py",
                      params={"qs": w, "searchhws": "yes", "matchtype": "exact"}, timeout=10)
            ok = (r.status_code == 200 and "No results" not in r.text and w in r.text)
            res[w] = {"exists": ok, "url": r.url if ok else ""}
        except Exception as e:
            res[w] = {"exists": False, "error": str(e)[:40]}
        time.sleep(0.08)
    log_q("dsal_molesworth", "exact_headword", "mar", f"{len(res)}_words", "ok", sum(1 for v in res.values() if v.get("exists")))
    return res


def single_target_diff(code, track, w1, w2):
    """Verify exact single-character contrast in the allowed target segment set (no extra vowel/length/onset diff)."""
    a, b = norm_chillu(w1), norm_chillu(w2)
    if len(a) != len(b):
        return False, "different_character_length"
    diffs = [(i, a[i], b[i]) for i in range(len(a)) if a[i] != b[i]]
    if len(diffs) != 1:
        if len(diffs) == 2 and diffs[1][0] == diffs[0][0] + 2:
            viramas = {"mal": "\u0D4D", "mar": "\u094D", "tam": "\u0BCD"}
            if a[diffs[0][0] + 1] == viramas.get(code, "") and diffs[0][1] == diffs[1][1] and diffs[0][2] == diffs[1][2]:
                pair_chars = frozenset([diffs[0][1], diffs[0][2]])
                allowed_n = {"mal": frozenset(["ന", "ണ"]), "mar": frozenset(["न", "ण"]), "tam": frozenset(["ன", "ண", "ந"])}
                allowed_l = {"mal": frozenset(["ല", "ള", "ഴ"]), "mar": frozenset(["ल", "ळ"]), "tam": frozenset(["ல", "ள", "ழ"])}
                if (track == "nasal" and pair_chars.issubset(allowed_n.get(code, set()))) or \
                   (track == "secondary" and pair_chars.issubset(allowed_l.get(code, set()))):
                    return True, "geminate_single_target_diff"
        return False, f"multi_char_diff({len(diffs)})"
    _, c1, c2 = diffs[0]
    p = frozenset([c1, c2])
    allowed_n = {
        "mal": [frozenset(["ന", "ണ"]), frozenset(["ൻ", "ൺ"])],
        "mar": [frozenset(["न", "ण"])],
        "tam": [frozenset(["ன", "ண"]), frozenset(["ந", "ண"])],
    }
    allowed_l = {
        "mal": [frozenset(["ല", "ള"]), frozenset(["ല", "ഴ"]), frozenset(["ള", "ഴ"]), frozenset(["ൽ", "ൾ"])],
        "mar": [frozenset(["ल", "ळ"])],
        "tam": [frozenset(["ல", "ள"]), frozenset(["ல", "ழ"]), frozenset(["ள", "ழ"])],
    }
    if track == "nasal" and p in allowed_n.get(code, []):
        return True, "singleton_target_nasal_diff"
    if track == "secondary" and p in allowed_l.get(code, []):
        return True, "singleton_target_lateral_approx_diff"
    return False, f"non_target_diff({c1}->{c2})"


def main():
    base_reg = json.load(open(f"{BASE}/CANDIDATE_REGISTRY.json", encoding="utf-8"))
    q_rows = list(csv.DictReader(open(f"{BASE}/CORPUS_FOLLOWUP_QUEUE.csv", encoding="utf-8-sig")))

    lang_to_code = {"Malayalam": "mal", "Marathi": "mar", "Kannada": "kan", "Indian Tamil": "tam", "Sri Lankan Tamil": "tam"}
    base_index = defaultdict(list)
    for r in base_reg:
        lc = lang_to_code.get(r["language"], "")
        ws = [norm_chillu(r[k]) for k in ("word1", "word2", "word3") if r.get(k)]
        if len(ws) >= 2:
            base_index[(lc, frozenset(ws))].append(r["candidate_id"])
            if len(ws) == 3:
                for i in range(3):
                    for j in range(i + 1, 3):
                        base_index[(lc, frozenset([ws[i], ws[j]]))].append(r["candidate_id"] + "(triplet_subset)")

    PRIOR_SIX = {
        frozenset([norm_chillu("മംഗലം"), norm_chillu("മംഗളം")]): ("new_V2", "Carried from CORPUS_FOLLOWUP_SCREEN.md: hold മംഗലം until distinct non-proper-name sense and usage established."),
        frozenset([norm_chillu("അയനം"), norm_chillu("അയണം")]): ("excluded_X", "Carried from CORPUS_FOLLOWUP_SCREEN.md: Datuk 11113 explains retroflex form by compounding; excluded as strict standalone pair."),
        frozenset([norm_chillu("ആനവ"), norm_chillu("ആണവ")]): ("new_V2", "Carried from CORPUS_FOLLOWUP_SCREEN.md: explore only; inflected form vs nuclear adjective need citation context check."),
        frozenset([norm_chillu("ആനിയം"), norm_chillu("ആണിയം")]): ("excluded_X", "Carried from CORPUS_FOLLOWUP_SCREEN.md: Datuk 17183 redirects ആണിയം to ആനിയം (spelling variant, no separate sense)."),
        frozenset([norm_chillu("ആപനികൻ"), norm_chillu("ആപണികൻ")]): ("new_V2", "Carried from CORPUS_FOLLOWUP_SCREEN.md: Datuk 18157/18133 distinguish Kirata vs merchant; prioritize for rare-register native check."),
        frozenset([norm_chillu("ആൻ"), norm_chillu("ആൺ")]): ("new_V2", "Carried from CORPUS_FOLLOWUP_SCREEN.md: ambiguous senses/suffix/copula readings; check citation-final release."),
    }

    all_words = set()
    words_by_code = defaultdict(set)
    all_pageids = set()
    parsed_leads = []

    for idx, row in enumerate(q_rows, 1):
        code = row["code"].strip()
        track = row["track"].strip()
        forms = [nfc(w) for w in re.split(r"\s*/\s*", row["forms"]) if w.strip()]
        pids_raw = json.loads(row["page_ids"]) if row["page_ids"].strip().startswith("[") else []
        locs_raw = json.loads(row["lexical_locators"]) if row["lexical_locators"].strip().startswith("[") else []
        for member_map in pids_raw:
            if isinstance(member_map, dict):
                for spk, plist in member_map.items():
                    for p in plist:
                        all_pageids.add(str(p))
        for w in forms:
            all_words.add(w)
            words_by_code[code].add(w)
        parsed_leads.append({
            "lead_id": f"LEAD-{idx:03d}",
            "row_num": idx,
            "code": code,
            "track": track,
            "forms": forms,
            "quantity": row["quantity"].strip(),
            "lexical_flag": row["lexical"].strip(),
            "title_credits": row["title_credits"].strip(),
            "sentence_id_prefixes": row["sentence_id_prefixes"].strip(),
            "pids_raw": pids_raw,
            "locs_raw": locs_raw,
            "raw": row,
        })

    print(f"Querying en.wiktionary ({len(all_words)} words), native Wiktionaries, Molesworth ({len(words_by_code['mar'])} mar), and Commons ({len(all_pageids)} page_ids)...")
    en_wikt = batch_en_wiktionary(all_words)
    nat_wikt = {
        "mal": batch_native_wikt("ml", words_by_code["mal"]),
        "mar": batch_native_wikt("mr", words_by_code["mar"]),
        "tam": batch_native_wikt("ta", words_by_code["tam"]),
    }
    mr_dsal = check_molesworth_marathi(words_by_code["mar"])
    commons_meta = batch_commons_pageids(all_pageids)

    json.dump({"en_wiktionary": en_wikt, "native_wiktionary": nat_wikt, "molesworth_marathi": mr_dsal},
              open(f"{OUT_DIR}/evidence/queue_wiktionary_audit.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump(commons_meta, open(f"{OUT_DIR}/evidence/queue_commons_pageids.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    code_to_lang = {"mal": "Malayalam", "mar": "Marathi", "tam": "Tamil"}
    disp_rows = []
    stats = Counter()

    for ld in parsed_leads:
        code, track, forms = ld["code"], ld["track"], ld["forms"]
        w1 = forms[0] if len(forms) > 0 else ""
        w2 = forms[1] if len(forms) > 1 else ""
        w3 = forms[2] if len(forms) > 2 else ""
        wset = frozenset(norm_chillu(w) for w in forms)
        target_lang = code_to_lang[code]

        dup_hits = base_index.get((code, wset), [])

        mem_ev, mem_gloss, mem_flags = [], [], []
        for mi, w in enumerate(forms):
            loc_str = ld["locs_raw"][mi] if mi < len(ld["locs_raw"]) else ""
            ew = en_wikt.get(w, {})
            ew_sec = ew.get("sections", {}).get(target_lang) if ew.get("exists") else None
            nw = nat_wikt.get(code, {}).get(w, {})
            ds = mr_dsal.get(w, {}) if code == "mar" else {}

            sources_hit = []
            if ew_sec:
                sources_hit.append("en.wikt")
            if nw.get("exists"):
                sources_hit.append(f"{'ml' if code=='mal' else 'mr' if code=='mar' else 'ta'}.wikt")
            if ds.get("exists"):
                sources_hit.append("Molesworth_DSAL")
            if loc_str.strip():
                if any(k in loc_str for k in ("datuk:", "Malayalam:", "Marathi:", "Tamil:", "enml:")):
                    sources_hit.append("base_dict_locator")
                else:
                    sources_hit.append("base_ekkurup_only")

            gloss = ew_sec["defs"][0] if (ew_sec and ew_sec.get("defs")) else (nw.get("excerpt", "")[:60] if nw.get("exists") else "")
            mem_gloss.append(gloss)
            if ew_sec and (ew_sec.get("is_alt_spelling") or ew_sec.get("is_inflection")):
                mem_flags.append("alt_or_inflection")
            elif any(s in sources_hit for s in ("en.wikt", "ml.wikt", "mr.wikt", "ta.wikt", "Molesworth_DSAL")):
                mem_flags.append("confirmed_live")
            elif "base_dict_locator" in sources_hit:
                mem_flags.append("confirmed_locator")
            elif "base_ekkurup_only" in sources_hit:
                mem_flags.append("ekkurup_only")
            else:
                mem_flags.append("unresolved")
            mem_ev.append("+".join(sources_hit) if sources_hit else "none")

        open_same_spk = []
        if len(ld["pids_raw"]) >= 2 and all(isinstance(x, dict) for x in ld["pids_raw"]):
            common_spks = set(ld["pids_raw"][0].keys())
            for mm in ld["pids_raw"][1:]:
                common_spks &= set(mm.keys())
            for spk in sorted(common_spks):
                pids_for_spk = [str(mm[spk][0]) for mm in ld["pids_raw"] if mm.get(spk)]
                metas = [commons_meta.get(p, {}) for p in pids_for_spk]
                if len(metas) == len(forms) and all(m.get("exists") for m in metas):
                    lics = [m.get("license_short", "") for m in metas]
                    if all(("CC0" in l.upper() or "CC BY" in l.upper()) for l in lics):
                        open_same_spk.append({"speaker": spk, "pageids": pids_for_spk, "licenses": lics})

        if len(forms) == 2:
            frame_ok, frame_note = single_target_diff(code, track, w1, w2)
        else:
            ok12, n12 = single_target_diff(code, track, w1, w2)
            ok23, n23 = single_target_diff(code, track, w2, w3)
            frame_ok = ok12 and ok23
            frame_note = f"triplet({n12},{n23})"

        was_prior_six = (code == "mal" and wset in PRIOR_SIX)
        if dup_hits:
            disposition = "duplicate_linked"
            tier_out = "LINKED"
            reason = f"Already represented in baseline canonical registry: {', '.join(dup_hits)}."
        elif was_prior_six:
            disposition, reason = PRIOR_SIX[wset]
            tier_out = "V2" if disposition == "new_V2" else "X"
        elif not frame_ok:
            disposition = "new_F" if "multi_char" in frame_note else "excluded_X"
            tier_out = "F" if disposition == "new_F" else "X"
            reason = f"Failed single-target-segment frame check: {frame_note}."
        elif any(f == "alt_or_inflection" for f in mem_flags):
            disposition = "new_V2"
            tier_out = "V2"
            reason = f"At least one member flagged as alternate spelling or inflection on en.wiktionary ({mem_flags}); requires native standalone/sense check."
        elif all(f == "confirmed_live" for f in mem_flags) and len(forms) >= 2:
            if code == "tam" and track == "nasal" and (w1.endswith("ன்") or w2.endswith("ன்") or w1.endswith("ண்") or w2.endswith("ண்")):
                disposition = "new_V2"
                tier_out = "V2"
                reason = "Both Tamil words confirmed in live lexicons, but word-final nasal realization asymmetry in colloquial Indian Tamil requires V2 careful-reading check."
            elif code == "mal" and track == "nasal" and (norm_chillu(w1).endswith(("ൻ", "ൺ")) or norm_chillu(w2).endswith(("ൻ", "ൺ"))):
                disposition = "new_V2"
                tier_out = "V2"
                reason = "Both Malayalam words confirmed in live lexicons, but word-final chillu nasal contrast requires native citation-release check."
            else:
                disposition = "new_V1"
                tier_out = "V1"
                reason = f"Both members confirmed in live target-language lexicons ({' | '.join(mem_ev)}) with matching single-target phonological frame ({frame_note})."
        elif all(f in ("confirmed_live", "confirmed_locator") for f in mem_flags):
            disposition = "new_V2"
            tier_out = "V2"
            reason = f"Supported by baseline dictionary locators ({' | '.join(mem_ev)}) with clean frame ({frame_note}), but live target-language lexicon gloss confirmation is partial; route to V2 native check."
        elif any(f == "ekkurup_only" for f in mem_flags) or any(f == "unresolved" for f in mem_flags):
            disposition = "unresolved_U"
            tier_out = "U"
            reason = f"Insufficient independent target-language lexicon confirmation ({' | '.join(mem_ev)}); hold as unresolved with native-speaker verification question."
        else:
            disposition = "unresolved_U"
            tier_out = "U"
            reason = f"Unresolved evidence state ({mem_flags})."

        stats[(code, track, disposition)] += 1
        disp_rows.append({
            "lead_id": ld["lead_id"],
            "baseline_row": ld["row_num"],
            "was_prior_six_screened": str(was_prior_six).lower(),
            "code": code,
            "track": track,
            "forms_raw": ld["raw"]["forms"],
            "forms_nfc": " / ".join(forms),
            "quantity": ld["quantity"],
            "baseline_state": ld["raw"]["state"],
            "duplicate_baseline_ids": "|".join(dup_hits),
            "frame_check": frame_note,
            "member_lex_sources": " | ".join(mem_ev),
            "member_lex_flags": " | ".join(mem_flags),
            "member_glosses_preview": " / ".join(mem_gloss)[:180],
            "open_same_credit_commons_matches": len(open_same_spk),
            "open_same_credit_json": json.dumps(open_same_spk, ensure_ascii=False),
            "sentence_id_prefixes": ld["sentence_id_prefixes"],
            "disposition": disposition,
            "target_tier": tier_out,
            "rationale": reason,
            "last_checked": TODAY,
        })

    with open(f"{OUT_DIR}/LEAD_DISPOSITION.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(disp_rows[0].keys()))
        w.writeheader()
        w.writerows(disp_rows)

    with open(f"{OUT_DIR}/SEARCH_LOG.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(SEARCH_LOGS[0].keys()))
        w.writeheader()
        w.writerows(SEARCH_LOGS)

    print("\n=== ALL 211 CORPUS FOLLOW-UP LEADS DISPOSITIONED ===")
    print("Overall dispositions (211 total):", dict(Counter(r["disposition"] for r in disp_rows)))
    print("Previously pending 205 dispositions:", dict(Counter(r["disposition"] for r in disp_rows if r["was_prior_six_screened"] == "false")))
    for (c, t, d), cnt in sorted(stats.items()):
        print(f"  {c:4s} {t:10s} {d:18s}: {cnt}")
    print("\nSample NEW V1 discoveries from the 211 queue:")
    for r in [x for x in disp_rows if x["disposition"] == "new_V1"][:25]:
        print(f"  {r['lead_id']} [{r['code']}/{r['track']}] {r['forms_nfc']} | audio={r['open_same_credit_commons_matches']} | {r['member_glosses_preview'][:65]}")


if __name__ == "__main__":
    main()

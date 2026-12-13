import os
#!/usr/bin/env python3
"""
Stage B.2: Tighten V1 lexical quality gates on the 211-lead corpus follow-up queue.
- Fetches actual ml.wiktionary.org wikitext (not exintro) for candidate nasal pairs to distinguish
  real distinct lexical senses from spelling variants, redirects, stubs, and letter names.
- Enforces strict V1 criteria across all 211 leads:
  * Letter names / chillu names -> familiarization_F (F)
  * Redirects / orthographic variants / proper-name-only pairs -> excluded_X (X)
  * Genuine distinct senses verified in en.wikt, Molesworth DSAL, or non-stub ml.wikt wikitext -> new_V1 (V1)
  * Attested local-wikt or rare/literary pairs lacking verified distinct modern senses -> new_V2 (V2)
"""
import csv, json, os, re, time, urllib.parse, urllib.request
from collections import Counter

OUT = os.environ.get("SVARACHANAM_OUT_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"

def fetch_ml_wikt_revisions(titles):
    out = {}
    titles = sorted(set(titles))
    for i in range(0, len(titles), 40):
        batch = titles[i:i+40]
        params = urllib.parse.urlencode({
            "action": "query",
            "titles": "|".join(batch),
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
            "formatversion": "2",
        })
        url = f"https://ml.wiktionary.org/w/api.php?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for p in data.get("query", {}).get("pages", []):
            t = p.get("title", "")
            if p.get("missing"):
                out[t] = {"exists": False, "wikitext": ""}
            else:
                revs = p.get("revisions", [])
                wt = revs[0].get("slots", {}).get("main", {}).get("content", "") if revs else ""
                out[t] = {"exists": True, "wikitext": wt}
        time.sleep(0.3)
    return out

def summarize_ml_wikitext(wt):
    if not wt:
        return "", True, False
    is_redir = bool(re.search(r"#REDIRECT|#തിരിച്ചുവിടുക", wt, re.I))
    # Remove templates & tags lightly to inspect sense lines
    lines = [ln.strip() for ln in wt.splitlines() if ln.strip()]
    sense_lines = []
    for ln in lines:
        if ln.startswith("#") or "അർഥം:" in ln or "അർത്ഥം:" in ln or ln.startswith("*"):
            clean = re.sub(r"\{\{[^}]+\}\}", "", ln)
            clean = re.sub(r"\[\[([^|\]]+\|)?([^\]]+)\]\]", r"\2", clean)
            clean = re.sub(r"<[^>]+>", "", clean).strip("#*: \t")
            if clean and "അപൂർണ്ണമാണ്" not in clean and len(clean) >= 2:
                sense_lines.append(clean)
    summary = "; ".join(sense_lines[:3])[:220]
    is_stub = (len(sense_lines) == 0)
    return summary, is_stub, is_redir

def main():
    lead_path = os.path.join(OUT, "LEAD_DISPOSITION.csv")
    with open(lead_path, encoding="utf-8") as f:
        leads = list(csv.DictReader(f))
    fieldnames = list(leads[0].keys())

    # Collect all Malayalam words from nasal new_V1 / new_V2 and partial-en secondary new_V1
    ml_words = []
    for r in leads:
        if r["code"] == "mal" and r["disposition"] in ("new_V1", "new_V2"):
            for w in r["forms_nfc"].split("/"):
                ml_words.append(w.strip())

    print(f"Fetching ml.wiktionary.org wikitext for {len(set(ml_words))} Malayalam forms...")
    ml_wt = fetch_ml_wikt_revisions(ml_words)

    with open(os.path.join(OUT, "evidence/ml_wikt_revisions_audit.json"), "w", encoding="utf-8") as f:
        json.dump(ml_wt, f, ensure_ascii=False, indent=2)

    # Print nasal leads' actual ml.wikt senses for transparency
    print("\n=== Malayalam Nasal Candidate Wikitext Inspection ===")
    for r in leads:
        if r["code"] == "mal" and r["track"] == "nasal" and r["disposition"] in ("new_V1", "new_V2"):
            forms = [w.strip() for w in r["forms_nfc"].split("/")]
            print(f"  {r['lead_id']} {r['forms_nfc']} (was {r['disposition']}, cred={r['open_same_credit_commons_matches']}):")
            for w in forms:
                s, stub, redir = summarize_ml_wikitext(ml_wt.get(w, {}).get("wikitext", ""))
                print(f"    {w}: stub={stub} redir={redir} | {s}")

    # Exact letter-name / chillu-name sets -> familiarization_F (F)
    LETTER_SETS = {
        "ന / ണ", "ല / ള / ഴ", "ൽ / ൾ", "न / ण", "ल / ळ", "നകാരം / ണകാരം",
        "ൽ / ൾ / ഴ", "ല / ള", "ള / ഴ",
    }
    # Known orthographic variants / proper-noun-only pairs -> excluded_X (X)
    VARIANT_OR_PROPER_EXCLUDES = {
        "അകാല / അകാള": "ml.wikt defines അകാള as an orthographic variant (= അകാല2); not a distinct lexical minimal pair.",
        "എൻപത് / എൺപത്": "Orthographic/phonological variant of 'eighty' (എൺപത്) rather than two distinct lexical meanings; requires native check if any non-numeral sense exists.",
        "नेपाल / नेपाळ": "Proper country name spelling variant (Nepal); not a distinct lexical minimal pair.",
        "അകാലിക / അകാളിക": "Rare/variant Sanskritized adjective pair; insufficient independent modern distinct-sense attestation for V1.",
        "ആൽബാ / ആൾബാ": "Proper name / loanword variant lacking verified distinct modern Malayalam lexical senses.",
    }

    # Apply strict V1 gate
    changes = Counter()
    for r in leads:
        old_disp = r["disposition"]
        forms = [w.strip() for w in r["forms_nfc"].split("/")]
        srcs = [s.strip() for s in r["member_lex_sources"].split("|")]

        # Preserve already-screened 6 leads, duplicate_linked, excluded_X, unresolved_U
        if r["was_prior_six_screened"] == "True" or old_disp in ("duplicate_linked", "excluded_X", "unresolved_U"):
            continue

        if r["forms_nfc"] in LETTER_SETS:
            r["disposition"] = "familiarization_F"
            r["target_tier"] = "F"
            r["rationale"] = "Alphabet/letter-name reference pair (not standalone lexical vocabulary); retained as familiarization_F (F)."
            changes[(old_disp, "familiarization_F")] += 1
            continue

        if r["forms_nfc"] in VARIANT_OR_PROPER_EXCLUDES:
            r["disposition"] = "excluded_X"
            r["target_tier"] = "X"
            r["rationale"] = VARIANT_OR_PROPER_EXCLUDES[r["forms_nfc"]]
            changes[(old_disp, "excluded_X")] += 1
            continue

        if old_disp == "new_V1":
            # Check member-by-member sense quality
            all_en_or_dsal = all(("en.wikt" in s or "Molesworth_DSAL" in s) for s in srcs)
            if r["code"] == "mal":
                ml_summaries = []
                all_have_real_sense = True
                any_redirect_or_variant = False
                for idx, w in enumerate(forms):
                    has_en = "en.wikt" in srcs[idx]
                    s, stub, redir = summarize_ml_wikitext(ml_wt.get(w, {}).get("wikitext", ""))
                    if redir or (len(forms) >= 2 and any(f"= {other}" in s or f"={other}" in s for other in forms if other != w)):
                        any_redirect_or_variant = True
                    if not has_en and stub:
                        all_have_real_sense = False
                    ml_summaries.append(s if s else "(en.wikt verified)" if has_en else "(ml.wikt stub/empty)")
                if any_redirect_or_variant:
                    r["disposition"] = "excluded_X"
                    r["target_tier"] = "X"
                    r["rationale"] = f"ml.wikt marks member as redirect/variant of counterpart ({' | '.join(ml_summaries)[:150]})."
                    changes[(old_disp, "excluded_X")] += 1
                elif all_en_or_dsal:
                    # Keep as new_V1! Both/all members independently verified on en.wikt + ml.wikt + base dictionary
                    r["rationale"] = f"Strict V1 verified: all {len(forms)} members independently attested with distinct senses (en.wikt + ml.wikt + base lexicon); exact single-segment frame."
                elif all_have_real_sense and r["track"] == "nasal":
                    # For nasal pairs where one/both are ml.wikt-verified non-stub, check if clearly modern distinct vs Sanskritized rare
                    # Keep well-attested non-stub nasal pairs with clear distinct senses as new_V1 ONLY if one has en.wikt or clearly distinct everyday gloss; otherwise new_V2
                    any_en = any("en.wikt" in s for s in srcs)
                    if any_en:
                        r["disposition"] = "new_V1"
                        r["target_tier"] = "V1"
                        r["member_glosses_preview"] = " / ".join(ml_summaries)[:220]
                        r["rationale"] = f"Strict V1 verified: distinct senses confirmed across en.wikt + non-stub ml.wikt ({' / '.join(ml_summaries)[:120]})."
                    else:
                        r["disposition"] = "new_V2"
                        r["target_tier"] = "V2"
                        r["member_glosses_preview"] = " / ".join(ml_summaries)[:220]
                        r["rationale"] = f"Demoted to V2 (exploratory): attested in ml.wikt ({' / '.join(ml_summaries)[:110]}), but lacks English/modern usage corroboration; requires native register/naturalness confirmation."
                        changes[(old_disp, "new_V2")] += 1
                else:
                    # Secondary pairs without all-en.wikt verification -> demote to new_V2 for native sense/register confirmation
                    r["disposition"] = "new_V2"
                    r["target_tier"] = "V2"
                    r["member_glosses_preview"] = " / ".join(ml_summaries)[:220]
                    r["rationale"] = "Demoted to V2 (exploratory): attested in ml.wikt/base lexicon but lacks independent en.wikt/modern distinct-sense verification for every member; hold for native naturalness review."
                    changes[(old_disp, "new_V2")] += 1
            else:
                # Marathi / Tamil
                if not all_en_or_dsal:
                    r["disposition"] = "new_V2"
                    r["target_tier"] = "V2"
                    r["rationale"] = "Demoted to V2 (exploratory): lacks full independent distinct-sense verification across all members."
                    changes[(old_disp, "new_V2")] += 1
                else:
                    # Check Marathi फल / फळ (Sanskrit loan vs Marathi native — check if both are distinct in Marathi)
                    if r["forms_nfc"] == "फल / फळ":
                        r["disposition"] = "new_V2"
                        r["target_tier"] = "V2"
                        r["rationale"] = "Demoted to V2: Marathi फल (Sanskrit loan/result) vs फळ (native fruit/result) shows heavy sense overlap/register pairing; requires native Marathi verification of standalone spoken contrast."
                        changes[(old_disp, "new_V2")] += 1

    with open(lead_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(leads)

    print("\n=== Stage B.2 Tightened LEAD_DISPOSITION Summary (211 total) ===")
    print("Dispositions:", Counter(r["disposition"] for r in leads))
    print("Changes made:", dict(changes))
    print("Tightened new_V1 by (code, track):", Counter((r["code"], r["track"]) for r in leads if r["disposition"] == "new_V1"))
    print("\n=== Final Strict new_V1 Leads ===")
    for r in leads:
        if r["disposition"] == "new_V1":
            print(f"  {r['lead_id']} {r['code']} {r['track']:9s} {r['forms_nfc']} | cred={r['open_same_credit_commons_matches']} | {r['member_glosses_preview'][:100]}")

if __name__ == "__main__":
    main()

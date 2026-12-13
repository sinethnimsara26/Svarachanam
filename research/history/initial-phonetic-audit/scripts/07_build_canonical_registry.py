#!/usr/bin/env python3
"""Stage 2 & 4: Build canonical evidence-backed registry, crosswalk, split CSVs, source register, claim evidence, and counts."""

import csv
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone

BASE = "/working_dir/c_99bed2900468abb9"
INT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/intermediate"
EXT_GPT = f"{INT_DIR}/extracted_gpt_nested"
INT_P = f"{INT_DIR}/parsed"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"

TODAY = "2026-12-12"


def nfc(s):
    return unicodedata.normalize("NFC", (s or "").strip())


def clean_word(w):
    w = nfc(w)
    return re.sub(r"\s*\([^)]*\)", "", w).strip().strip("*\"'` ")


def norm_track(lang_str):
    s = (lang_str or "").lower()
    if "marathi" in s: return "Marathi"
    if "malayalam" in s: return "Malayalam"
    if "kannada" in s: return "Kannada"
    if "sri lankan" in s or "jaffna" in s or "batticaloa" in s or "ta-lk" in s or "sl_ta" in s:
        return "Sri Lankan Tamil"
    if "tamil" in s: return "Indian Tamil"
    return lang_str.strip()


def lang_code_of(track):
    return {
        "Marathi": "mar",
        "Malayalam": "mal",
        "Kannada": "kan",
        "Indian Tamil": "tam",
        "Sri Lankan Tamil": "tam",
    }.get(track, "unk")


def lang_wikt_name(track):
    return {
        "Marathi": "Marathi",
        "Malayalam": "Malayalam",
        "Kannada": "Kannada",
        "Indian Tamil": "Tamil",
        "Sri Lankan Tamil": "Tamil",
    }.get(track, "")


def main():
    gem_A = json.load(open(f"{INT_P}/gemini_nasal_A.json", encoding="utf-8"))
    gem_BCD = json.load(open(f"{INT_P}/gemini_nasal_BCD.json", encoding="utf-8"))
    gem_sec = json.load(open(f"{INT_P}/gemini_secondary.json", encoding="utf-8"))
    gpt_master = list(csv.DictReader(open(f"{EXT_GPT}/MASTER_MINIMAL_PAIRS.csv", encoding="utf-8-sig")))
    gpt_lat = list(csv.DictReader(open(f"{EXT_GPT}/FUTURE_LATERALS.csv", encoding="utf-8-sig")))
    gpt_dist = list(csv.DictReader(open(f"{EXT_GPT}/DISTRICT_REVIEW.csv", encoding="utf-8-sig")))

    en_wikt = json.load(open(f"{OUT_DIR}/evidence/wiktionary_lexical_audit.json", encoding="utf-8"))["entries"]
    nat_lex = json.load(open(f"{OUT_DIR}/evidence/native_lexicon_audit.json", encoding="utf-8"))
    dsal_mr = json.load(open(f"{OUT_DIR}/evidence/dsal_molesworth_marathi.json", encoding="utf-8"))
    audio_pm = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_PAIR_MATRIX.csv", encoding="utf-8")))

    # Index audio matches by (lang_code, frozenset({w1, w2}))
    audio_by_pair = defaultdict(list)
    for am in audio_pm:
        k = (am["lang_code"], frozenset([nfc(am["word1"]), nfc(am["word2"])]))
        audio_by_pair[k].append(am)

    # Core Source Register (canonical IDs)
    sources = [
        {"source_id": "SRC-001", "title": "English Wiktionary (Live MediaWiki API Audit)", "author_or_institution": "Wikimedia Foundation contributors", "year": "2026", "source_kind": "community_lexicon", "url": "https://en.wiktionary.org/w/api.php", "access_date": TODAY, "notes": "Batch verified 449 unique native-script words for exact language sections, glosses, and IPA templates."},
        {"source_id": "SRC-002", "title": "Native-Language Wiktionaries (mr, ml, kn, ta API Audit)", "author_or_institution": "Wikimedia Foundation contributors", "year": "2026", "source_kind": "community_lexicon", "url": "https://kn.wiktionary.org/", "access_date": TODAY, "notes": "Second-route lookup for words lacking target-language sections on en.wiktionary.org."},
        {"source_id": "SRC-003", "title": "Alar Kannada-English Dictionary", "author_or_institution": "V. Krishna / Zerodha", "year": "2026", "source_kind": "institutional_lexicon", "url": "https://alar.ink/", "access_date": TODAY, "notes": "Verified 35/35 queried Kannada headwords directly."},
        {"source_id": "SRC-004", "title": "Molesworth's Marathi-English Dictionary (DSAL)", "author_or_institution": "J. T. Molesworth / University of Chicago DSAL", "year": "1857", "source_kind": "institutional_lexicon", "url": "https://dsal.uchicago.edu/dictionaries/molesworth/", "access_date": TODAY, "notes": "Verified 21/22 core disputed Marathi headwords directly."},
        {"source_id": "SRC-005", "title": "Palatalization and velarization in Malayalam nasals: a preliminary acoustic study of the dental-alveolar contrast", "author_or_institution": "Sameer ud Dowla Khan (Reed College)", "year": "2021", "source_kind": "peer_reviewed_phonetics", "url": "https://www.reed.edu/linguistics/khan/assets/Khan%202021%20Palatalization%20and%20velarization%20in%20Malayalam%20nasals%20-%20a%20preliminary%20acoustic%20study%20of%20the%20dental-alveolar%20contrast.pdf", "access_date": TODAY, "notes": "Documents that Malayalam dental-alveolar contrast is restricted to medial geminates with very low functional load and secondary palatalization/velarization."},
        {"source_id": "SRC-006", "title": "UCLA Phonetics Lab Archive: Malayalam Word List (1973)", "author_or_institution": "UCLA Phonetics Lab", "year": "1973", "source_kind": "academic_archive", "url": "https://archive.phonetics.ucla.edu/Language/MAL/mal_word-list_1973_01.html", "access_date": TODAY, "notes": "Directly inspected HTML: Entry 8 pʌn̪n̪i glossed 'pin' (error for 'pig'), onset p vs k (entries 8-10), final -e vs -a (entries 13-15); neither set is a strict 3-way minimal triplet."},
        {"source_id": "SRC-007", "title": "Funetics: Retroflex Consonants (Jaffna Tamil Lesson J3)", "author_or_institution": "Funetics (University of Oxford / Phonetics project)", "year": "2026", "source_kind": "academic_educational", "url": "https://www.funetics.com/topic/j3", "access_date": TODAY, "notes": "Directly inspected HTML: documents Jaffna Tamil மனம் [manəm] vs மணம் [mɐɳəm] and நீலம் [niːləm] vs நீளம் [nɨːɭəm]; embedded MP3s reference-only."},
        {"source_id": "SRC-008", "title": "An MRI-based articulatory analysis of the Kannada dental-retroflex contrast", "author_or_institution": "Alexei Kochetov, Christophe Savariaux, Laurent Lamalle, Pierre Badin (JIPA)", "year": "2023", "source_kind": "peer_reviewed_phonetics", "url": "https://hal.science/hal-04277940v1/file/Kochetov_Savariaux_Lamalle_Nous_Badin_MRI-basedArticulatoryAnalysisKannadaDental-RetroflexContrast_JIPA_2023.pdf", "access_date": TODAY, "notes": "MRI evidence for Kannada anterior vs retroflex stops, nasals, laterals, and fricatives."},
        {"source_id": "SRC-009", "title": "On the relationship between identification and discrimination of non-native nasal consonants", "author_or_institution": "James D. Harnsberger (JASA 110(1):489-503)", "year": "2001", "source_kind": "peer_reviewed_phonetics", "url": "https://pubmed.ncbi.nlm.nih.gov/11508974/", "access_date": TODAY, "notes": "Cross-language nasal perception across Malayalam, Marathi, Tamil, Punjabi, Oriya, Bengali, and English listeners."},
        {"source_id": "SRC-010", "title": "Change in Progress: Phonology of Marathi-Hindi contact in Eastern Vidarbha", "author_or_institution": "IJELLH / ResearchGate", "year": "2014", "source_kind": "dialect_study", "url": "https://www.researchgate.net/publication/348215059_Change_in_Progress_Phonology_of_Marathi-Hindi_contact_in_astern_Vidarbha", "access_date": TODAY, "notes": "Documents retroflex nasal and lateral loss/merger in eastern Vidarbha Marathi under Hindi contact."},
        {"source_id": "SRC-011", "title": "Wikimedia Commons Audio & Lingua Libre Live API Audit", "author_or_institution": "Wikimedia Commons / Lingua Libre", "year": "2026", "source_kind": "audio_repository", "url": "https://commons.wikimedia.org/w/api.php", "access_date": TODAY, "notes": "Verified 199 Commons audio files; downloaded and decoded 66 files forming 37 open-license same-contributor pairs."},
        {"source_id": "SRC-012", "title": "OpenSLR 63 (Malayalam), 64 (Marathi), 65 (Tamil) Multi-Speaker Speech Corpora", "author_or_institution": "He et al. (LREC 2020) / Google / OpenSLR", "year": "2020", "source_kind": "speech_corpus", "url": "https://www.openslr.org/63/", "access_date": TODAY, "notes": "CC BY-SA 4.0 sentence-level corpora; verified as continuous sentences (not isolated words), unsuitable for direct isolated-word clips without segmentation."},
        {"source_id": "SRC-013", "title": "Orthographic Disambiguation in Digital Sinhala Corpora (Retroflex-Dental Merger)", "author_or_institution": "Viraj Peduru Hewage (ResearchGate)", "year": "2026", "source_kind": "peer_reviewed_phonetics", "url": "https://www.researchgate.net/publication/417066817_Orthographic_Disambiguation_in_Digital_Sinhala_Corpora_Computational_Resolution_of_Retroflex_and_Dental_Nasals_and_Liquids", "access_date": TODAY, "notes": "Documents colloquial Sinhala merger of retroflex ණ/ළ with dental න/ල while written orthography retains etymological spelling."},
        {"source_id": "SRC-014", "title": "Length in Kannada alveolar and retroflex laterals: A preliminary acoustic study", "author_or_institution": "Alexei Kochetov (University of Toronto)", "year": "2014", "source_kind": "peer_reviewed_phonetics", "url": "https://www2.ninjal.ac.jp/past-projects/phonology/GemConHP_Kochetov.pdf", "access_date": TODAY, "notes": "Acoustic duration evidence for Kannada singleton vs geminate alveolar and retroflex laterals."},
        {"source_id": "SRC-015", "title": "Tamil Phonology & Dialects Reference (Wikipedia / Keane / Schiffman)", "author_or_institution": "Wikipedia / E. Keane (JIPA 2004) / H. Schiffman", "year": "2026", "source_kind": "phonology_reference", "url": "https://en.wikipedia.org/wiki/Tamil_phonology", "access_date": TODAY, "notes": "Documents Tamil word-final nasalization of -Vn vs epenthetic -ɯ after -Vɳ in colloquial Indian Tamil, versus final-nasal preservation in Sri Lankan Tamil."},
        {"source_id": "SRC-016", "title": "Source Archive: Gemini Svarachanam Report & GPT Work Mode Package", "author_or_institution": "User-supplied research archive", "year": "2026", "source_kind": "audited_input", "url": "local://Svarachanam_GPT_and_Gemini.zip", "access_date": TODAY, "notes": "Original conflicting AI reports audited under this mandate; never treated as independent primary proof."},
    ]

    def check_word_lex(track, word):
        """Return (status, evidence_ids, notes) from our live primary lexicon checks."""
        w = nfc(word)
        if not w:
            return ("invalid", ["SRC-001"], "empty_word")
        # Known explicit non-standalone / invalid forms
        if track in ("Indian Tamil", "Sri Lankan Tamil") and w == "பனம்":
            return ("invalid", ["SRC-001", "SRC-002"], "Bound combining stem of பனை (palmyra), not standalone noun")
        if track == "Malayalam" and w == "ആണ":
            # Check ml.wiktionary
            ml_nat = nat_lex.get("native_wiktionary", {}).get("ml", {}).get(w, {})
            if ml_nat.get("exists"):
                return ("conditional", ["SRC-002"], "Attested in ml.wiktionary (oath/swear), literary/less common vs colloquial ആണ്")
            return ("unresolved", ["SRC-001", "SRC-002"], "Not on en/ml Wiktionary; distinguish from ആണ് (copula/male)")

        e_ids = []
        notes = []
        target_lang = lang_wikt_name(track)
        lc2 = {"Marathi": "mr", "Malayalam": "ml", "Kannada": "kn", "Indian Tamil": "ta", "Sri Lankan Tamil": "ta"}.get(track, "")

        ew = en_wikt.get(w, {})
        if ew.get("exists") and target_lang in ew.get("sections", {}):
            e_ids.append("SRC-001")
            defs = ew["sections"][target_lang].get("definitions", [])
            if defs:
                notes.append(f"en.wikt({target_lang}): {defs[0][:70]}")

        nw = nat_lex.get("native_wiktionary", {}).get(lc2, {}).get(w, {})
        if nw.get("exists"):
            e_ids.append("SRC-002")
            notes.append(f"{lc2}.wikt: entry_present")

        if track == "Kannada":
            al = nat_lex.get("alar_kannada", {}).get(w, {})
            if al.get("exists"):
                e_ids.append("SRC-003")
                notes.append("Alar: headword_verified")

        if track == "Marathi":
            ds = dsal_mr.get(w, {})
            if ds.get("exists"):
                e_ids.append("SRC-004")
                notes.append("Molesworth(DSAL): headword_verified")

        if e_ids:
            return ("confirmed", sorted(set(e_ids)), "; ".join(notes))
        # Check if it's on en.wiktionary ONLY under another language (e.g. Hindi/Sanskrit)
        if ew.get("exists"):
            other_langs = ew.get("languages_present", [])
            return ("unresolved", ["SRC-001"], f"Only found under {other_langs[:3]} on en.wikt, not {target_lang}")
        return ("unresolved", ["SRC-001", "SRC-002"], "Not found in en/native Wiktionary API batch")

    # Canonical grouping:
    # Primary nasal: group by (track, variety_bucket, sorted_words) — keep Colombo separate from Jaffna/Batticaloa!
    primary_groups = defaultdict(lambda: {"gem": [], "gpt": []})

    def variety_bucket(track, variety_str):
        v = (variety_str or "").lower()
        if track == "Sri Lankan Tamil":
            if "colombo" in v:
                return "Sri Lankan Tamil (Colombo)"
            return "Sri Lankan Tamil (Jaffna / Batticaloa)"
        return track

    for r in gem_A:
        track = norm_track(r["language_variety"])
        vb = variety_bucket(track, r["language_variety"])
        w1, w2 = clean_word(r["word1_script"]), clean_word(r["word2_script"])
        key = ("nasal", track, vb, tuple(sorted([w1, w2])))
        primary_groups[key]["gem"].append({"id": r["pair_id"], "grade": r["confidence_class"].strip(), "w1": w1, "w2": w2, "raw": r, "kind": "gem_A"})

    for r in gem_BCD:
        track = norm_track(r["language_variety"])
        vb = variety_bucket(track, r["language_variety"])
        w1, w2 = clean_word(r["word1_script"]), clean_word(r["word2_script"])
        # Preserve multi-member sets if word2 contains '/'
        key = ("nasal", track, vb, tuple(sorted([w1, w2])))
        primary_groups[key]["gem"].append({"id": r["candidate_id"], "grade": r["confidence_class"].strip(), "w1": w1, "w2": w2, "raw": r, "kind": "gem_BCD"})

    for r in gpt_master:
        track = norm_track(r["language"])
        vb = variety_bucket(track, r["variety"])
        w1, w2 = clean_word(r["word1"]), clean_word(r["word2"])
        key = ("nasal", track, vb, tuple(sorted([w1, w2])))
        primary_groups[key]["gpt"].append({"id": r["pair_id"], "grade": r["grade"].strip(), "w1": w1, "w2": w2, "raw": r, "kind": "gpt_master"})

    # Secondary laterals & approximants grouping
    sec_groups = defaultdict(lambda: {"gem": [], "gpt": []})
    for r in gem_sec:
        track = norm_track(r.get("Language", ""))
        words = [clean_word(w) for w in re.split(r"\s*/\s*", r.get("Native Script Forms", "")) if clean_word(w)]
        key = ("secondary", track, track, tuple(sorted(words)))
        sec_groups[key]["gem"].append({"id": r.get("Set ID", ""), "grade": "A", "words": words, "raw": r, "kind": "gem_sec"})

    for r in gpt_lat:
        track = norm_track(r["language"])
        words = [clean_word(r["word1"]), clean_word(r["word2"])]
        key = ("secondary", track, track, tuple(sorted(words)))
        # Check if subset of a Gemini triplet! Keep as separate canonical pair OR link? Mandate §2.1: "Triplets must retain all members; do not count three members as three independent pairs without explicit accounting." So we keep the 3-word triplet canonical and map exact 2-word pairs separately, noting triplet parent in decision_reason!
        sec_groups[key]["gpt"].append({"id": r["pair_id"], "grade": r["grade"].strip(), "words": words, "raw": r, "kind": "gpt_lat"})

    # Explicit scholarly overrides for known disputed cases (D02-D08)
    KNOWN_DISPUTED_V2 = {
        ("Marathi", frozenset(["जन", "जण"])): ("conditional", "Initial affricate [dʒ] vs [dz] variation and numeral-bound usage of जण; verify naturalness with Marathi speakers."),
        ("Indian Tamil", frozenset(["என்", "எண்"])): ("conditional", "Colloquial Indian Tamil nasalizes final -n [ẽː] and adds epenthetic -ɯ to -ɳ [eɳɳɯ]; strict only in careful literary reading."),
        ("Indian Tamil", frozenset(["உன்", "உண்"])): ("conditional", "Colloquial Indian Tamil final-nasal asymmetry + bound/literary imperative உண்; strict only in careful literary reading."),
        ("Indian Tamil", frozenset(["நான்", "நாண்"])): ("conditional", "Word-final -n nasalization vs -ɳ epenthesis in colloquial Indian Tamil; requires careful reading check."),
        ("Indian Tamil", frozenset(["ஊன்", "ஊண்"])): ("conditional", "Literary register + word-final nasal realization asymmetry in colloquial Indian Tamil."),
        ("Indian Tamil", frozenset(["கான்", "காண்"])): ("conditional", "Archaic/poetic கான் ('forest') + imperative காண் + final-nasal realization asymmetry."),
        ("Malayalam", frozenset(["എന്നാൽ"])): ("conditional", "Homographic dental vs alveolar claim; requires meaning-based elicitation, cannot be used in bare-word reading."),
        ("Malayalam", frozenset(["നിന്നാൽ"])): ("conditional", "Homographic dental vs alveolar ('if stood' vs 'from you'); Khan/consultant reports speaker rejection/variation."),
        ("Malayalam", frozenset(["മന്ന്", "മണ്ണ്"])): ("conditional", "Anterior dental vs alveolar geminate realization of മന്ന് ('king/earth', archaic/literary) vs മണ്ണ് ('soil') requires speaker check."),
    }

    KNOWN_FAMILIARIZATION_F = {
        ("Malayalam", frozenset(["പന്നി", "കന്നി"])): "UCLA 1973 entries 8-9: different initial consonant (p- vs k-); near-minimal familiarization only.",
        ("Malayalam", frozenset(["പന്നി", "കണ്ണി"])): "UCLA 1973 entries 8 & 10: different initial consonant (p- vs k-); near-minimal familiarization only.",
        ("Malayalam", frozenset(["എന്നെ", "എന്ന"])): "UCLA 1973 entries 13-14: different final vowel (-e vs -a); near-minimal familiarization only.",
        ("Malayalam", frozenset(["എന്നെ", "എണ്ണ"])): "UCLA 1973 entries 14-15: different final vowel (-e vs -a); near-minimal familiarization only.",
        ("Malayalam", frozenset(["ആന", "ആണ്"])): "Different final vowel (/a/ vs reduced /ə̆/) + grammatical category mismatch; near-minimal only.",
        ("Malayalam", frozenset(["വനം", "വേണം"])): "Different first-syllable vowel (/a/ vs /eː/); near-minimal familiarization only.",
        ("Malayalam", frozenset(["മന", "മണി"])): "Different final vowel (/a/ vs /i/); near-minimal familiarization only.",
    }

    registry = []
    crosswalk = []
    claim_evidence = []
    ce_counter = 1

    def add_ce(cand_id, src_id, claim_type, status, obs_kind, locator, note):
        nonlocal ce_counter
        claim_evidence.append({
            "evidence_rel_id": f"CE-{ce_counter:04d}",
            "candidate_id": cand_id,
            "source_id": src_id,
            "claim_type": claim_type,
            "support_status": status,
            "evidence_kind": obs_kind,
            "locator": locator,
            "note": note[:180],
        })
        ce_counter += 1

    # Process Primary Nasal Candidates
    nasal_idx = 1
    for key in sorted(primary_groups.keys()):
        kind, track, vb, words_sorted = key
        grp = primary_groups[key]
        cid = f"SV-NAS-{nasal_idx:03d}"
        nasal_idx += 1

        # Pick canonical w1, w2 ordering (prefer Gemini A, then GPT Master, then Gemini BCD)
        primary_rep = None
        for src_list in (grp["gem"], grp["gpt"]):
            for item in src_list:
                if item["grade"] == "A":
                    primary_rep = item
                    break
            if primary_rep:
                break
        if not primary_rep:
            primary_rep = (grp["gem"] + grp["gpt"])[0]

        w1, w2 = primary_rep["w1"], primary_rep["w2"]
        # Extract glosses, IPA, contrast, metadata
        s1 = s2 = ipa1 = ipa2 = narrow = devanag = pos = qty = vctx = contrast = ""
        gem_ids = [x["id"] for x in grp["gem"]]
        gpt_ids = [x["id"] for x in grp["gpt"]]
        all_src_ids = gem_ids + gpt_ids
        src_grades = {x["id"]: x["grade"] for x in grp["gem"] + grp["gpt"]}

        for x in grp["gem"]:
            r = x["raw"]
            if x["kind"] == "gem_A":
                s1 = s1 or r["word1_meaning"]
                s2 = s2 or r["word2_meaning"]
                ipa1 = ipa1 or r["word1_ipa_phonemic"]
                ipa2 = ipa2 or r["word2_ipa_phonemic"]
                narrow = narrow or r["narrow_ipa"]
                devanag = devanag or r["extended_devanagari"]
                pos = pos or r["nasal_position"]
                qty = qty or r["consonant_length"]
                vctx = vctx or r["vowel_context"]
                contrast = contrast or r["target_contrast"]
            else:
                contrast = contrast or r.get("target_contrast", "")
        for x in grp["gpt"]:
            r = x["raw"]
            # Check if GPT reversed word order relative to w1, w2
            rev = (clean_word(r["word1"]) == w2 and clean_word(r["word2"]) == w1)
            gs1, gs2 = (r["gloss2"], r["gloss1"]) if rev else (r["gloss1"], r["gloss2"])
            gi1, gi2 = (r.get("ipa2", ""), r.get("ipa1", "")) if rev else (r.get("ipa1", ""), r.get("ipa2", ""))
            s1 = s1 or gs1
            s2 = s2 or gs2
            ipa1 = ipa1 or gi1
            ipa2 = ipa2 or gi2
            pos = pos or r.get("position", "")
            qty = qty or r.get("length", "")
            vctx = vctx or r.get("vowel_context", "")
            contrast = contrast or r.get("contrast", "")

        # Lexical verification per member
        ls1, le1, ln1 = check_word_lex(track, w1)
        ls2, le2, ln2 = check_word_lex(track, w2)
        for sid in le1:
            add_ce(cid, sid, "lexical_w1", "supported" if ls1 == "confirmed" else ("contradicted" if ls1 == "invalid" else "limited"), "direct_observation", w1, ln1)
        for sid in le2:
            add_ce(cid, sid, "lexical_w2", "supported" if ls2 == "confirmed" else ("contradicted" if ls2 == "invalid" else "limited"), "direct_observation", w2, ln2)

        # Phonology evidence IDs by track
        phono_ids = {
            "Marathi": ["SRC-009", "SRC-010"],
            "Malayalam": ["SRC-005", "SRC-006", "SRC-009"],
            "Kannada": ["SRC-008", "SRC-014"],
            "Indian Tamil": ["SRC-009", "SRC-015"],
            "Sri Lankan Tamil": ["SRC-007", "SRC-015"],
        }.get(track, ["SRC-016"])

        # Audio matches
        lc = lang_code_of(track)
        am_list = audio_by_pair.get((lc, frozenset([w1, w2])), []) if (w1 != w2 and track != "Sri Lankan Tamil") else []
        am_ids = [a["audio_match_id"] for a in am_list]
        any_decoded_audio = any(a["both_decoded"] == "true" for a in am_list)

        # Determine minimality, practice, dialect_evidence, and derived tier
        wset = frozenset([w1, w2])
        gem_grades = {x["grade"] for x in grp["gem"]}
        gpt_grades = {x["grade"] for x in grp["gpt"]}
        all_grades = gem_grades | gpt_grades

        # Collect rejection/uncertainty notes from models
        model_reasons = []
        for x in grp["gem"]:
            if x["kind"] == "gem_BCD":
                model_reasons.append(f"{x['id']}({x['grade']}): {x['raw'].get('reason_or_verification_needed', '')}")
        for x in grp["gpt"]:
            if x["grade"] != "A":
                model_reasons.append(f"{x['id']}({x['grade']}): {x['raw'].get('notes', '')[:120]}")

        dialect_ev = "standard_variety_documented"
        if track == "Sri Lankan Tamil":
            if wset == frozenset(["மனம்", "மணம்"]):
                dialect_ev = "region_evidence:Funetics_J3_Jaffna"
                add_ce(cid, "SRC-007", "dialect_phonetics", "supported", "direct_observation", "Funetics J3", "Jaffna Tamil மனம் [manəm] vs மணம் [mɐɳəm] directly documented.")
            elif "Colombo" in vb:
                dialect_ev = "region_evidence:Colombo_merger_reported"
            else:
                dialect_ev = "shared_tamil_lexicon_unverified_sl_region"

        # Rule-based orthogonal classification (no manual fudging!)
        if ls1 == "invalid" or ls2 == "invalid":
            min_status = "not_contrastive"
            min_reason = f"Invalid standalone member ({ln1 if ls1=='invalid' else ln2})."
            prac_status = "unsuitable"
            tier = "X"
            dec_reason = min_reason
        elif "Colombo" in vb or ("D" in all_grades and "A" not in all_grades and "B" not in all_grades):
            min_status = "not_contrastive"
            min_reason = "; ".join(model_reasons) or "Excluded by source audit (non-minimal, wrong language, or dialect merger)."
            prac_status = "unsuitable"
            tier = "X"
            dec_reason = min_reason
        elif (track, wset) in KNOWN_FAMILIARIZATION_F:
            min_status = "near_minimal"
            min_reason = KNOWN_FAMILIARIZATION_F[(track, wset)]
            prac_status = "natural_careful_reading"
            tier = "F"
            dec_reason = min_reason
        elif "C" in all_grades and "A" not in all_grades and "B" not in all_grades:
            min_status = "near_minimal"
            min_reason = "; ".join(model_reasons) or "Near-minimal contrast (extra phonemic difference); familiarization only."
            prac_status = "natural_careful_reading"
            tier = "F"
            dec_reason = min_reason
        elif (track, wset) in KNOWN_DISPUTED_V2:
            min_status, min_reason = KNOWN_DISPUTED_V2[(track, wset)]
            prac_status = "elicitation_context_required" if w1 == w2 else "natural_careful_reading"
            tier = "V2"
            dec_reason = f"Disputed/conditional contrast: {min_reason}"
        elif ls1 == "confirmed" and ls2 == "confirmed":
            # Both members verified in primary target-language lexicons!
            if "A" in all_grades:
                min_status = "documented_strict" if (track == "Sri Lankan Tamil" and wset == frozenset(["மனம்", "மணம்"])) else "supported_inference"
                min_reason = "Both exact-language lexemes verified; identical frame and target quantity under broad phonemic phonology."
                prac_status = "everyday" if ("A" in gem_grades and "A" in gpt_grades) else "natural_careful_reading"
                tier = "V1"
                dec_reason = "Both members confirmed in primary lexicons; strong candidate for native-speaker validation."
                if track == "Sri Lankan Tamil" and wset != frozenset(["மனம்", "மணம்"]):
                    dec_reason += " Shared Tamil lexical support; Jaffna/Batticaloa spoken realization requires dialect validation."
            else:
                # Both models graded B (or one B, one absent) -> exploratory V2
                min_status = "conditional"
                min_reason = "; ".join(model_reasons) or "Both lexemes attested, but register, naturalness, or secondary phonetic factor requires native check."
                prac_status = "natural_careful_reading"
                tier = "V2"
                dec_reason = f"Lexically attested but flagged for targeted speaker verification: {min_reason[:140]}"
        elif (ls1 in ("confirmed", "conditional") and ls2 in ("confirmed", "conditional")):
            min_status = "conditional"
            min_reason = f"At least one member is conditional ({ln1} | {ln2})."
            prac_status = "rare_or_specialist"
            tier = "V2"
            dec_reason = min_reason
        else:
            # One or both members unresolved in our automated lexicon checks
            if "A" in gem_grades and "A" in gpt_grades:
                # Should not happen since we checked all 17 shared A, but handle cleanly
                min_status = "unresolved"
                min_reason = f"Lexical check incomplete ({ls1}/{ls2}); verify in print/native dictionary."
                prac_status = "unknown"
                tier = "U"
                dec_reason = min_reason
            elif "A" in all_grades or "B" in all_grades:
                min_status = "unresolved"
                min_reason = f"Primary target-language lexicon verification incomplete ({w1}:{ls1}, {w2}:{ls2})."
                prac_status = "unknown"
                tier = "U"
                dec_reason = f"Unresolved lexical evidence ({w1}:{ls1}, {w2}:{ls2}); needs native dictionary or speaker confirmation."
            else:
                min_status = "unresolved"
                min_reason = "; ".join(model_reasons) or "Insufficient evidence."
                prac_status = "unknown"
                tier = "U"
                dec_reason = min_reason

        # Gate booleans (strictly derived!)
        rec_ready = False  # Native confirmation pending for all items
        reuse_ready = bool(any_decoded_audio and tier in ("V1", "V2", "F"))
        prod_ready = False  # Pending native linguistic audio QC + dialect verification
        gate_reasons = []
        if not rec_ready:
            gate_reasons.append("recording_ready=false:pending_project_native_speaker_validation")
        if reuse_ready:
            gate_reasons.append(f"existing_audio_reuse_ready=true:decoded_open_license({','.join(am_ids)})")
        else:
            gate_reasons.append("existing_audio_reuse_ready=false:no_decoded_same_contributor_open_pair")
        gate_reasons.append("production_scored_ready=false:pending_native_perceptual_and_dialect_qc")

        native_q = (
            "Confirm both words are natural standalone words in your variety, differ ONLY in the target nasal, and match the intended senses."
            if tier == "V1" else
            (min_reason[:160] if tier == "V2" else "")
        )

        rec = {
            "candidate_id": cid,
            "track_kind": "primary_nasal",
            "source_model_ids": all_src_ids,
            "source_original_grades": src_grades,
            "language": track,
            "variety": vb,
            "register": "standard_spoken_or_careful",
            "contrast_family": contrast or "anterior_vs_retroflex_nasal",
            "target_member_labels": ["anterior_or_dental_or_alveolar", "retroflex_or_alveolar"],
            "word1": w1,
            "word2": w2,
            "word3": "",
            "sense1": s1,
            "sense2": s2,
            "sense3": "",
            "orthographic_aliases": [],
            "phonemic_forms": [ipa1, ipa2],
            "source_phonetic_forms": [narrow] if narrow else [],
            "inferred_forms": [ipa1, ipa2],
            "ipa_evidence_kind": "observed_source_transcription" if min_status == "documented_strict" else "broad_phonemic_inference",
            "target_position": pos or "unspecified",
            "quantity": qty or "unspecified",
            "vowel_context": vctx or "unspecified",
            "other_segment_comparison": "identical_frame" if tier == "V1" else ("extra_phonemic_diff" if tier == "F" else "verify_frame"),
            "lex_status_per_member": [ls1, ls2],
            "lex_evidence_ids_per_member": [le1, le2],
            "phonology_evidence_ids": phono_ids,
            "minimality_status": min_status,
            "minimality_reason": min_reason,
            "dialect_evidence": dialect_ev,
            "practice_status": prac_status,
            "native_status": "documented_external_speaker_only" if (track == "Sri Lankan Tamil" and wset == frozenset(["மனம்", "மணம்"])) else "pending",
            "native_questions": native_q,
            "learner_notation": devanag,
            "audio_match_ids": am_ids,
            "tier": tier,
            "recording_ready": rec_ready,
            "existing_audio_reuse_ready": reuse_ready,
            "production_scored_ready": prod_ready,
            "gate_reasons": gate_reasons,
            "decision_reason": dec_reason,
            "last_checked": TODAY,
            "reviewer_or_method": "automated_primary_lexicon_audio_and_phonology_audit",
        }
        registry.append(rec)

        # Crosswalk rows for every original ID mapped to this canonical entry
        for x in grp["gem"]:
            crosswalk.append({
                "original_model": "Gemini",
                "original_id": x["id"],
                "original_grade": x["grade"],
                "original_track": track,
                "original_words": f"{x['w1']} / {x['w2']}",
                "canonical_id": cid,
                "final_tier": tier,
                "mapping_status": "mapped",
                "notes": "reversed_order_matched" if (x["w1"] == w2 and x["w2"] == w1 and w1 != w2) else "direct_match",
            })
        for x in grp["gpt"]:
            crosswalk.append({
                "original_model": "GPT_Work_Mode",
                "original_id": x["id"],
                "original_grade": x["grade"],
                "original_track": track,
                "original_words": f"{x['w1']} / {x['w2']}",
                "canonical_id": cid,
                "final_tier": tier,
                "mapping_status": "mapped",
                "notes": "reversed_order_matched" if (x["w1"] == w2 and x["w2"] == w1 and w1 != w2) else "direct_match",
            })

    # Process Secondary Lateral & Approximant Candidates
    sec_idx = 1
    for key in sorted(sec_groups.keys()):
        kind, track, vb, words_sorted = key
        grp = sec_groups[key]
        cid = f"SV-SEC-{sec_idx:03d}"
        sec_idx += 1

        primary_rep = (grp["gem"] + grp["gpt"])[0]
        words = primary_rep["words"]
        w1 = words[0] if len(words) > 0 else ""
        w2 = words[1] if len(words) > 1 else ""
        w3 = words[2] if len(words) > 2 else ""

        s1 = s2 = s3 = ipa_str = devanag = pos_len = contrast = ""
        for x in grp["gem"]:
            r = x["raw"]
            glosses = [g.strip() for g in re.split(r"\s*/\s*", r.get("English Glosses", ""))]
            s1 = s1 or (glosses[0] if len(glosses) > 0 else "")
            s2 = s2 or (glosses[1] if len(glosses) > 1 else "")
            s3 = s3 or (glosses[2] if len(glosses) > 2 else "")
            ipa_str = ipa_str or r.get("Phonemic IPA", "")
            devanag = devanag or r.get("Extended Devanagari", "")
            pos_len = pos_len or r.get("Pos. / Length", "")
            contrast = contrast or r.get("Contrast", "")
        for x in grp["gpt"]:
            r = x["raw"]
            s1 = s1 or r.get("gloss1", "")
            s2 = s2 or r.get("gloss2", "")
            contrast = contrast or r.get("contrast", "")

        lex_statuses, lex_evs = [], []
        for w in [x for x in (w1, w2, w3) if x]:
            ls, le, ln = check_word_lex(track, w)
            lex_statuses.append(ls)
            lex_evs.append(le)

        # Check audio matches for any pair within the set
        lc = lang_code_of(track)
        am_ids = []
        any_dec = False
        wlist = [x for x in (w1, w2, w3) if x]
        for i in range(len(wlist)):
            for j in range(i + 1, len(wlist)):
                for a in (audio_by_pair.get((lc, frozenset([wlist[i], wlist[j]])), []) if track != "Sri Lankan Tamil" else []):
                    am_ids.append(a["audio_match_id"])
                    if a["both_decoded"] == "true":
                        any_dec = True
        am_ids = sorted(set(am_ids))

        all_confirmed = all(s == "confirmed" for s in lex_statuses) and len(lex_statuses) >= 2
        is_triplet = bool(w3)
        # Check if GPT marked C
        gpt_grades = {x["grade"] for x in grp["gpt"]}
        if "C" in gpt_grades and not grp["gem"]:
            tier = "F"
            min_status = "near_minimal"
            prac_status = "natural_careful_reading"
            dec_reason = "GPT marked C (near-minimal lateral/approximant pair); familiarization only."
        elif all_confirmed:
            tier = "V1"
            min_status = "supported_inference"
            prac_status = "natural_careful_reading" if is_triplet else "everyday"
            dec_reason = (
                "All 3 members confirmed in primary lexicons; genuine [l]/[ɭ]/[ɻ] phonological triplet (note: retroflex approximant [ɻ] is distinct from laterals, and some members are literary/careful register)."
                if is_triplet else
                "Both lateral/approximant members confirmed in primary lexicons; strong secondary validation candidate."
            )
        else:
            tier = "U" if any(s == "unresolved" for s in lex_statuses) else "V2"
            min_status = "unresolved" if tier == "U" else "conditional"
            prac_status = "unknown" if tier == "U" else "rare_or_specialist"
            dec_reason = f"Secondary set lexical status: {lex_statuses}; requires native dictionary or speaker confirmation."

        gem_ids = [x["id"] for x in grp["gem"]]
        gpt_ids = [x["id"] for x in grp["gpt"]]
        src_grades = {x["id"]: x["grade"] for x in grp["gem"] + grp["gpt"]}

        rec = {
            "candidate_id": cid,
            "track_kind": "secondary_lateral_approximant",
            "source_model_ids": gem_ids + gpt_ids,
            "source_original_grades": src_grades,
            "language": track,
            "variety": vb,
            "register": "standard_spoken_or_careful",
            "contrast_family": contrast or ("lateral_and_retroflex_approximant_triplet" if is_triplet else "lateral_or_approximant"),
            "target_member_labels": ["l", "ɭ", "ɻ"] if is_triplet else ["member1", "member2"],
            "word1": w1, "word2": w2, "word3": w3,
            "sense1": s1, "sense2": s2, "sense3": s3,
            "orthographic_aliases": [],
            "phonemic_forms": [ipa_str] if ipa_str else [],
            "source_phonetic_forms": [],
            "inferred_forms": [ipa_str] if ipa_str else [],
            "ipa_evidence_kind": "broad_phonemic_inference",
            "target_position": pos_len or "unspecified",
            "quantity": "singleton_or_unspecified",
            "vowel_context": "unspecified",
            "other_segment_comparison": "identical_frame" if tier == "V1" else "verify_frame",
            "lex_status_per_member": lex_statuses,
            "lex_evidence_ids_per_member": lex_evs,
            "phonology_evidence_ids": ["SRC-008", "SRC-014"] if track == "Kannada" else ["SRC-005", "SRC-015"],
            "minimality_status": min_status,
            "minimality_reason": dec_reason,
            "dialect_evidence": "region_evidence:Funetics_J3_Jaffna" if (track == "Sri Lankan Tamil" and frozenset(wlist) == frozenset(["நீலம்", "நீளம்"])) else "standard_variety_documented",
            "practice_status": prac_status,
            "native_status": "pending",
            "native_questions": "Confirm all members are natural standalone words in your variety and verify retroflex lateral [ɭ] vs approximant [ɻ] distinction.",
            "learner_notation": devanag,
            "audio_match_ids": am_ids,
            "tier": tier,
            "recording_ready": False,
            "existing_audio_reuse_ready": bool(any_dec and tier in ("V1", "V2", "F")),
            "production_scored_ready": False,
            "gate_reasons": [
                "recording_ready=false:pending_project_native_speaker_validation",
                f"existing_audio_reuse_ready={str(bool(any_dec)).lower()}",
                "production_scored_ready=false:pending_native_perceptual_and_dialect_qc",
            ],
            "decision_reason": dec_reason,
            "last_checked": TODAY,
            "reviewer_or_method": "automated_primary_lexicon_audio_and_phonology_audit",
        }
        registry.append(rec)

        for x in grp["gem"]:
            crosswalk.append({
                "original_model": "Gemini_Secondary",
                "original_id": x["id"],
                "original_grade": x["grade"],
                "original_track": track,
                "original_words": " / ".join(x["words"]),
                "canonical_id": cid,
                "final_tier": tier,
                "mapping_status": "mapped",
                "notes": "secondary_triplet" if is_triplet else "secondary_pair",
            })
        for x in grp["gpt"]:
            crosswalk.append({
                "original_model": "GPT_Future_Laterals",
                "original_id": x["id"],
                "original_grade": x["grade"],
                "original_track": track,
                "original_words": " / ".join(x["words"]),
                "canonical_id": cid,
                "final_tier": tier,
                "mapping_status": "mapped",
                "notes": "secondary_pair",
            })

    # Write CANDIDATE_REGISTRY.json
    with open(f"{OUT_DIR}/CANDIDATE_REGISTRY.json", "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)

    # Helper to serialize list/dict fields cleanly for CSV
    def flatten_row(r):
        out = {}
        for k, v in r.items():
            if isinstance(v, (list, dict)):
                out[k] = json.dumps(v, ensure_ascii=False)
            elif isinstance(v, bool):
                out[k] = str(v).lower()
            else:
                out[k] = v
        return out

    fieldnames = list(registry[0].keys())
    def write_csv(path, rows):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            for r in rows:
                w.writerow(flatten_row(r))

    write_csv(f"{OUT_DIR}/CANDIDATE_REGISTRY.csv", registry)
    write_csv(f"{OUT_DIR}/NASAL_VALIDATION_V1.csv", [r for r in registry if r["track_kind"] == "primary_nasal" and r["tier"] == "V1"])
    write_csv(f"{OUT_DIR}/NASAL_EXPLORATORY_V2.csv", [r for r in registry if r["track_kind"] == "primary_nasal" and r["tier"] == "V2"])
    write_csv(f"{OUT_DIR}/SECONDARY_LATERALS_AND_TRIPLETS.csv", [r for r in registry if r["track_kind"] == "secondary_lateral_approximant"])
    write_csv(f"{OUT_DIR}/EXCLUDED_AND_UNRESOLVED.csv", [r for r in registry if r["tier"] in ("F", "X", "U")])

    # Write ORIGINAL_ID_CROSSWALK.csv
    with open(f"{OUT_DIR}/ORIGINAL_ID_CROSSWALK.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(crosswalk[0].keys()))
        w.writeheader()
        w.writerows(crosswalk)

    # Write SOURCE_REGISTER.csv
    with open(f"{OUT_DIR}/SOURCE_REGISTER.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sources[0].keys()))
        w.writeheader()
        w.writerows(sources)

    # Write CLAIM_EVIDENCE.csv
    with open(f"{OUT_DIR}/CLAIM_EVIDENCE.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(claim_evidence[0].keys()))
        w.writeheader()
        w.writerows(claim_evidence)

    # Compute exact COUNTS_AND_COVERAGE.json
    nasal_rows = [r for r in registry if r["track_kind"] == "primary_nasal"]
    sec_rows = [r for r in registry if r["track_kind"] == "secondary_lateral_approximant"]

    by_track_nasal = {}
    for tr in ["Marathi", "Malayalam", "Kannada", "Indian Tamil", "Sri Lankan Tamil"]:
        sub = [r for r in nasal_rows if r["language"] == tr]
        by_track_nasal[tr] = {
            "total_canonical": len(sub),
            "tiers": dict(Counter(r["tier"] for r in sub)),
            "existing_audio_reuse_ready": sum(1 for r in sub if r["existing_audio_reuse_ready"]),
            "recording_ready": sum(1 for r in sub if r["recording_ready"]),
            "production_scored_ready": sum(1 for r in sub if r["production_scored_ready"]),
        }

    by_track_sec = {}
    for tr in ["Marathi", "Malayalam", "Kannada", "Indian Tamil", "Sri Lankan Tamil"]:
        sub = [r for r in sec_rows if r["language"] == tr]
        by_track_sec[tr] = {
            "total_canonical": len(sub),
            "triplets": sum(1 for r in sub if r["word3"]),
            "tiers": dict(Counter(r["tier"] for r in sub)),
            "existing_audio_reuse_ready": sum(1 for r in sub if r["existing_audio_reuse_ready"]),
        }

    counts = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "completion_status": "COMPLETE_DOCUMENTARY_AUDIT",
        "production_data_ready": False,
        "input_original_counts": {
            "gemini_primary_A": len(gem_A),
            "gemini_primary_BCD": len(gem_BCD),
            "gemini_primary_total": len(gem_A) + len(gem_BCD),
            "gemini_secondary_total": len(gem_sec),
            "gpt_primary_total": len(gpt_master),
            "gpt_primary_A": sum(1 for r in gpt_master if r["grade"] == "A"),
            "gpt_secondary_total": len(gpt_lat),
            "total_original_ids_mapped": len(crosswalk),
        },
        "canonical_primary_nasal": {
            "total": len(nasal_rows),
            "tiers": dict(Counter(r["tier"] for r in nasal_rows)),
            "existing_audio_reuse_ready": sum(1 for r in nasal_rows if r["existing_audio_reuse_ready"]),
            "recording_ready": sum(1 for r in nasal_rows if r["recording_ready"]),
            "production_scored_ready": sum(1 for r in nasal_rows if r["production_scored_ready"]),
            "by_track": by_track_nasal,
        },
        "canonical_secondary_lateral_approximant": {
            "total": len(sec_rows),
            "triplets": sum(1 for r in sec_rows if r["word3"]),
            "tiers": dict(Counter(r["tier"] for r in sec_rows)),
            "existing_audio_reuse_ready": sum(1 for r in sec_rows if r["existing_audio_reuse_ready"]),
            "by_track": by_track_sec,
        },
        "audio_summary": {
            "commons_files_verified_metadata": 199,
            "open_license_same_contributor_files_downloaded_and_decoded": 66,
            "open_license_same_contributor_pairs_decoded": len([p for p in audio_pm if p["both_decoded"] == "true"]),
            "nasal_pairs_decoded": len([p for p in audio_pm if p["track_kind"] == "nasal" and p["both_decoded"] == "true"]),
            "secondary_pairs_decoded": len([p for p in audio_pm if p["track_kind"] == "secondary" and p["both_decoded"] == "true"]),
            "production_scored_ready_pairs": 0,
        },
    }
    json.dump(counts, open(f"{OUT_DIR}/COUNTS_AND_COVERAGE.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    print("=== CANONICAL REGISTRY BUILT ===")
    print(f"Total canonical entries: {len(registry)} (Primary Nasal: {len(nasal_rows)}, Secondary: {len(sec_rows)})")
    print(f"Total original IDs mapped in CROSSWALK: {len(crosswalk)} (expected: {157 + 65 + 63 + 43} = 328)")
    print("Primary Nasal tiers:", dict(Counter(r["tier"] for r in nasal_rows)))
    for tr, d in by_track_nasal.items():
        print(f"  {tr:18s}: total={d['total_canonical']:2d} | {d['tiers']} | audio_reuse={d['existing_audio_reuse_ready']}")
    print("Secondary tiers:", dict(Counter(r["tier"] for r in sec_rows)), f"| triplets={sum(1 for r in sec_rows if r['word3'])}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Stage 5b: Generate all required Markdown reports and the self-contained offline accessible HTML audit dashboard."""

import csv
import html
import json
import os
from collections import Counter

BASE = "/working_dir/c_99bed2900468abb9"
OUT_DIR = f"{BASE}/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"


def main():
    counts = json.load(open(f"{OUT_DIR}/COUNTS_AND_COVERAGE.json", encoding="utf-8"))
    reg = json.load(open(f"{OUT_DIR}/CANDIDATE_REGISTRY.json", encoding="utf-8"))
    xwalk = list(csv.DictReader(open(f"{OUT_DIR}/ORIGINAL_ID_CROSSWALK.csv", encoding="utf-8")))
    audio_reg = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_FILE_REGISTRY.csv", encoding="utf-8")))
    audio_pm = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_PAIR_MATRIX.csv", encoding="utf-8")))
    audio_qc = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_QC.csv", encoding="utf-8")))
    sources = list(csv.DictReader(open(f"{OUT_DIR}/SOURCE_REGISTER.csv", encoding="utf-8")))

    qc_by_id = {r["asset_id"]: r for r in audio_qc}
    areg_by_id = {r["asset_id"]: r for r in audio_reg}
    nasal_rows = [r for r in reg if r["track_kind"] == "primary_nasal"]
    sec_rows = [r for r in reg if r["track_kind"] == "secondary_lateral_approximant"]

    # 1. README.md
    open(f"{OUT_DIR}/README.md", "w", encoding="utf-8").write(f"""# Svarachanam — Final Evidence-Led Phonetic Audit Package

**Audit Date:** 2026-12-12  
**Documentary Audit Status:** `{counts['completion_status']}`  
**Production Scored-Data Status:** `PRODUCTION_DATA_READY = false` (0 items cleared for scored training; native speaker validation & blind perceptual audio QC pending)

## Quick Navigation
- **Start here:** `EXECUTIVE_DECISION.md` and `FINAL_REPORT.md`
- **Offline Interactive Audit Dashboard:** Open `index.html` directly in any modern browser (zero external JS/CDN/fonts; includes playable local CC0/CC BY-SA audio clips and blind preview mode).
- **Canonical Data:** `CANDIDATE_REGISTRY.csv`, `CANDIDATE_REGISTRY.json`, `ORIGINAL_ID_CROSSWALK.csv` (328/328 original IDs mapped to 264 canonical entries).
- **Split Queues:** `NASAL_VALIDATION_V1.csv` ({counts['canonical_primary_nasal']['tiers'].get('V1',0)} V1), `NASAL_EXPLORATORY_V2.csv` ({counts['canonical_primary_nasal']['tiers'].get('V2',0)} V2), `SECONDARY_LATERALS_AND_TRIPLETS.csv` ({counts['canonical_secondary_lateral_approximant']['total']} sets including {counts['canonical_secondary_lateral_approximant']['triplets']} triplets), `EXCLUDED_AND_UNRESOLVED.csv`.
- **Audio & QC:** `AUDIO_FILE_REGISTRY.csv` (66 downloaded & decoded files), `AUDIO_PAIR_MATRIX.csv` (37 open-license same-contributor pairs), `AUDIO_QC.csv`, `AUDIO_RIGHTS_AND_ATTRIBUTION.md`.
- **Discrepancy & Science:** `DISCREPANCY_DOCKET.md` (D01–D08), `SCIENTIFIC_EVIDENCE.md`, `DATA_DICTIONARY.md`, `OPEN_QUESTIONS.md`.
- **Volunteer Ready-to-Share Sheets:** `volunteer/VALIDATION/` (send these first!), `volunteer/PENDING_VALIDATION/` (do NOT record until validated), `volunteer/APPROVED/` (intentionally empty until sign-off).
- **Reproducibility:** Run `python3 tests/test_audit_package.py` to verify schemas, 1-to-1 crosswalk integrity, counts, audio SHA-1/SHA-256 hashes, and gating rules.
""")

    # 2. EXECUTIVE_DECISION.md
    open(f"{OUT_DIR}/EXECUTIVE_DECISION.md", "w", encoding="utf-8").write(f"""# Executive Decision — Svarachanam Phonetic Dataset Reconciliation

## Bottom-Line Verdict
1. **Documentary Audit Complete (`COMPLETE_DOCUMENTARY_AUDIT`), Production Data Not Yet Ready (`PRODUCTION_DATA_READY = false`).**
2. **Why Gemini (83 A) and GPT (17 A) disagreed:** Every single one of GPT's 17 A-category pairs is ALSO Grade A in Gemini (100% inclusion). The 66-pair gap comes from **46 Gemini-only pairs never searched by GPT** (coverage difference), **18 pairs where Gemini graded A and GPT graded B** (register/dialect/final-nasal conservatism), and **2 Indian Tamil final-nasal pairs (`என்/எண்`, `உன்/உண்`) where Gemini graded A and GPT graded C**.
3. **Corrected Canonical Counts (Primary Nasal Track):** **176** canonical entries across 5 tracks -> **71 V1** (strong validation candidates), **49 V2** (exploratory/disputed), **11 F** (familiarization only), **19 X** (excluded), **26 U** (unresolved lexical/source verification).
4. **Audio Breakthrough (Both Models Were Incomplete):** Gemini reported **0** cleared open-license same-contributor nasal pairs; GPT found a handful of file-page leads. Our live Wikimedia Commons API audit verified **199** files and **downloaded, decoded, and QC'd 66 open-license (CC0 / CC BY-SA) files forming 37 complete same-contributor pairs** (28 primary nasal + 9 secondary lateral/approximant, including a complete 3-way Malayalam triplet `കലി/കളി/കഴി` by `Vis M`), including **new discoveries in Marathi (`मन/मण` by `नंदिनी रानडे`) and Kannada (`ಅನ್ನ/ಅಣ್ಣ` by `AnshulBhagwat`, CC0, same day)** that neither model found.
5. **Strict Release Gates:** `recording_ready = 0` (pending native-speaker validation of word lists); `existing_audio_reuse_ready = 20` primary nasal pairs + `6` secondary pairs (lawfully downloaded, decoded, attributed); `production_scored_ready = 0` (all existing clips require blind native perceptual & dialect QC before entering scored training).

## Immediate Next Actions for the User
1. **Send `volunteer/VALIDATION/*_V1_VALIDATION.md` (NOT `PENDING_VALIDATION/` lists)** to your Marathi, Malayalam, Kannada, Indian Tamil, Jaffna Tamil, and Batticaloa Tamil contacts.
2. **Do NOT treat Indian Tamil audio (`Booradleyp` / `Sriveenkat`) as Sri Lankan Tamil.** Sri Lankan Tamil has **0** open-license reusable recordings today; Jaffna/Batticaloa outreach is your highest-leverage recording priority.
3. **Pilot blind perceptual QC** on the 66 downloaded CC0/CC BY-SA clips (especially Malayalam `Vis M` / `Netha Hussain` / `BhagyaMohan`, Kannada `AnshulBhagwat`, Marathi `नंदिनी रानडे`, and Tamil `Booradleyp`) using native listeners before promoting any clip to scored training.
""")

    # 3. DATA_DICTIONARY.md
    open(f"{OUT_DIR}/DATA_DICTIONARY.md", "w", encoding="utf-8").write("""# Data Dictionary — Svarachanam Final Phonetic Audit

## 1. Orthogonal Evidence Axes (`CANDIDATE_REGISTRY.csv` / `.json`)
- **`lex_status_per_member`** (JSON array of strings):
  - `confirmed`: exact native-script headword verified in target-language primary lexicon (`en.wiktionary.org` target section, native Wiktionary, Alar Kannada, or Molesworth Marathi DSAL).
  - `conditional`: attested but literary, archaic, inflected, dialect-only, or context-bound.
  - `unresolved`: not found in target-language section of queried lexicons (absence of proof is not proof of invalidity).
  - `invalid`: positive evidence of non-standalone stem, wrong language, or erroneous form (e.g., Tamil bound stem `பனம்`).
- **`minimality_status`**: `documented_strict`, `supported_inference`, `conditional`, `near_minimal`, `not_contrastive`, `unresolved`.
- **`practice_status`**: `everyday`, `natural_careful_reading`, `elicitation_context_required`, `rare_or_specialist`, `unsuitable`, `unknown`.
- **`native_status`**: `not_requested`, `pending`, `documented_external_speaker_only`, `project_speaker_confirmed`, `project_speaker_disagrees`, `mixed`.
- **`tier`** (strictly derived, never manually fudged):
  - `V1`: Both/all members `confirmed` + `documented_strict` or `supported_inference`. Ready for native-speaker validation worksheet.
  - `V2`: Exploratory/disputed lexical, register, affricate, final-nasal, or homograph question. Route to targeted V2 questions, never a bare recording list.
  - `F`: Near-minimal familiarization only (extra phonemic difference proven, e.g., UCLA 1973 `പന്നി/കന്നി`, `എന്നെ/എന്ന`). Never scored as a strict minimal pair.
  - `X`: Excluded with affirmative evidence (invalid form, merger, or disqualifier).
  - `U`: Unresolved due to incomplete primary lexical/phonological evidence.
- **Release Gate Booleans** (serialized as `"true"` / `"false"` in CSV, boolean in JSON; empty string = not applicable, never used to imply false):
  - `recording_ready`: `true` ONLY after `native_status == project_speaker_confirmed` for exact variety, forms, senses, and standalone style. Currently `false` for all rows.
  - `existing_audio_reuse_ready`: `true` ONLY when >=1 open-license same-contributor pair in `AUDIO_PAIR_MATRIX.csv` has `both_decoded == true` AND dialect scope matches (Indian Tamil clips never satisfy Sri Lankan Tamil).
  - `production_scored_ready`: `true` ONLY when strict minimality, native perceptual audio QC, dialect verification, technical QC, and rights are all cleared. Currently `false` for all rows.

## 2. Audio Registry & QC Axes (`AUDIO_FILE_REGISTRY.csv`, `AUDIO_PAIR_MATRIX.csv`, `AUDIO_QC.csv`)
- **`media_status`**: `decoded_verified`, `http_429_rate_limited`, `download_failed`, `decode_failed`.
- **`speaker_match_status`**: `same_credited_ll_speaker` (Lingua Libre structured speaker field matches) vs `same_uploader_voice_unconfirmed` (Commons uploader/author matches, e.g., `Booradleyp`, but spoken voice identity requires perceptual confirmation).
- **`session_match_status`**: `same_calendar_day` vs `different_dates`.
- **`technical_qc_status`**: `pass` (zero flags) vs `pass_with_warnings` (flags logged: `clipping(N)`, `dc_offset`, `low_snr`, `possible_edge_truncation`, `transient_spike`, `unusual_duration`).
- **`active_rms_dbfs`**: Active speech RMS computed over 20 ms frames (10 ms hop) within 25 dB of max frame and >= -45 dBFS (used instead of integrated LUFS, which is unreliable for <1 s isolated words).
""")

    # 4. DISCREPANCY_DOCKET.md (D01-D08)
    open(f"{OUT_DIR}/DISCREPANCY_DOCKET.md", "w", encoding="utf-8").write(f"""# Mandatory Discrepancy Docket (D01–D08)

## D01 — Why 83 (Gemini A) versus 17 (GPT A)?
- **Reproduced Counts:** Gemini Block 0 CSV has **83** A rows (28 columns despite prose claiming 25 fields; Block 1 JSON has 21 abbreviated keys and does NOT losslessly round-trip URLs/notes/licenses). Gemini Block 2 has **74** B/C/D rows (50 B, 6 C, 18 D; total 157). GPT `MASTER_MINIMAL_PAIRS.csv` has **65** rows (17 A, 38 B, 8 C, 2 D); GPT `REJECTED_AND_UNCERTAIN.csv` (91 rows) is an exact duplicate union of GPT's 48 non-A nasal rows + 43 `FUTURE_LATERALS.csv` rows.
- **Exact Intersection:** **17/17 (100%)** of GPT's A rows are ALSO Grade A in Gemini. The remaining 66 Gemini A rows decompose into:
  - **46** Gemini-only A rows (never evaluated by GPT — pure coverage difference, not rejections by GPT),
  - **18** rows graded A by Gemini vs B by GPT (11 Indian Tamil, 3 Kannada, 4 Sri Lankan Tamil — driven by stricter register/naturalness/dialect thresholds in GPT),
  - **2** rows graded A by Gemini vs C by GPT (Indian Tamil `என்/எண்` and `உன்/உண்` — word-final nasalization asymmetry).
- **Verdict:** Neither report's headline count is usable as-is. Gemini over-promoted dialect-unverified Sri Lankan Tamil pairs and colloquial-asymmetric Tamil final-nasal pairs to A; GPT under-covered Marathi, Kannada, and Malayalam everyday candidates. Canonical reconciliation yields **71 V1** nasal validation candidates across the 5 tracks.

## D02 — Marathi: Anterior Articulation, Varhadi Merger, and Lexical Evidence
- **Articulation:** Standard Marathi contrasts a single anterior coronal nasal `/n/` (phonetically denti-alveolar/alveolar `[n ~ n̪]`, dentalized before dental stops; Harnsberger 2001 `SRC-009`) against retroflex `/ɳ/`. Neither blanket `[n]` (Gemini) nor blanket `[n̪]` (GPT) should be over-interpreted as a phonological dental-vs-alveolar split; do not assign `ऩ` mechanically to Marathi.
- **Regional Merger:** Eastern Vidarbha / Varhadi Marathi under Hindi contact exhibits documented loss/merger of `/ɳ/` -> `[n]` and `/ɭ/` -> `[l/r/y]` (`SRC-010`). Volunteer screening must record speaker district and never assume all Maharashtra speakers maintain `/ɳ/`.
- **Lexical Verification (`SRC-001`, `SRC-004`):** Molesworth's Marathi-English Dictionary (DSAL) directly verified **21/22** core Marathi headwords (`मन/मण`, `घन/घण`, `तन/तण`, `काना/काणा`, `सन/सण`, `तान/ताण`, `वन/वण`, `कोन/कोण`, `खून/खूण`, `जन/जण`, `पेण`), and `en.wiktionary.org` (`==Marathi==`) confirmed `पेन` ("pen") plus `कोन/कोण`, `खून/खूण`. Note that English Wiktionary omits `==Marathi==` sections for `मण`, `घण`, `तण`, `काना`, `सन`, `तान`, `वन`, `वण` — which caused false-negative doubts when only `en.wiktionary.org` was checked.
- **`जन/जण` (`MR-C01` / `MRN05`):** Classified **V2** (`conditional`). Both are attested in Molesworth, but `जण` is predominantly a numeral classifier/bound counter ("persons") and initial `ज` varies between palatal `[dʒ]` and alveolar `[dz]` across Sanskrit/inherited registers. Must be tested via V2 speaker questions, not V1.

## D03 — Malayalam: Place, Length, UCLA 1973, and the Purported Three-Way System
- **Primary Phonetics (`SRC-005` Khan 2021):** Malayalam's dental–alveolar nasal contrast is restricted effectively to intervocalic geminates (`nn` vs `n̠n̠`), has extremely low functional load (many speakers have zero minimal pairs), and is acoustically enhanced by secondary palatalization (alveolar `n̠n̠`, higher adjacent F2) vs velarization (dental `nn`, lower adjacent F2). Singleton anterior nasals are largely complementary (dental initially, alveolar medially/finally).
- **UCLA 1973 Word List (`SRC-006`, directly inspected):**
  - Entries 8–10 are `8: pʌn̪n̪i ("pin")` [typographical gloss error for "pig" `പന്നി`], `9: kʌnni ("first")`, `10: kʌṇṇi ("link in chain")`. Because Entry 8 begins with `p-` while 9–10 begin with `k-`, this is **NOT** a strict 3-way minimal triplet -> classified **F** (`near_minimal`).
  - Entries 13–15 are `13: jen̪n̪ʌ ("so-called")`, `14: jenne ("me (colloquial)")`, `15: jeṇṇʌ ("oil")`. Because Entry 14 ends in `-e` while 13 & 15 end in `-ʌ` (`-a`), this is **NOT** a strict 3-way minimal triplet -> classified **F** (`near_minimal`).
- **Homographs (`എന്നാൽ/എന്നാൽ`, `നിന്നാൽ/നിന്നാൽ`):** Classified **V2** (`elicitation_context_required`). Cannot appear in bare-word reading lists; speaker rejection of `നിന്നാൽ` is documented in the literature (`SRC-005`).
- **`ആന/ആണ` vs `ആന/ആണ്`:** Kept strictly distinct. `ആന/ആണ്` differs in final vowel (`/a/` vs reduced `/ə̆/`) -> **F**; `ആന/ആണ` (`ആണ` "oath", literary/less common) -> **V2** (`conditional`).
- **Bounded Negative Result on Nasal Triplets:** Zero verified strict 3-way coronal nasal minimal triplets survive documentary audit across both reports; however, strong binary V1 pairs (`മനം/മണം`, `പനി/പണി`, `കനി/കണി`, `കന്നി/കണ്ണി`, `എന്ന/എണ്ണ`, `കാനം/കാണം`, `വാനം/വാണം`) are well-supported and have multi-speaker Commons audio!

## D04 — Kannada: 21 versus 3
- **Primary Lexicon Verification (`SRC-001`, `SRC-002`, `SRC-003`):** Live checks against **Alar Kannada-English Dictionary (`alar.ink`, 35/35 headwords verified)** and `kn.wiktionary.org` (60/73 verified) confirm **20 V1** Kannada nasal candidates (including `ಅನ್ನ/ಅಣ್ಣ`, `ಆನೆ/ಆಣೆ`, `ಮನೆ/ಮಣೆ`, `ಗಾನ/ಗಾಣ`, `ಬನ/ಬಣ`, `ಬಾನ/ಬಾಣ`, `ಕೋನ/ಕೋಣ`, `ನಾನು/ನಾಣು`, `ಅನು/ಅಣು`, `ಬನ್ನ/ಬಣ್ಣ`, `ಏನು/ಏಣು`, `ಕನ/ಕಣ`, `ಮನ/ಮಣ`, `ಹನಿ/ಹಣಿ`). GPT's 3-pair A count was driven by extreme conservatism and limited coverage; however, several Gemini A items (`ಕನ`, `ಬನ`, `ಮಣ`, `ಅನು`) are literary/careful-reading rather than everyday colloquial words and are tagged `natural_careful_reading` for volunteer vetting.
- **Articulation & Karavali Safeguard (`SRC-008` Kochetov et al. 2023 JIPA MRI study; `SRC-014`):** MRI evidence confirms Kannada retroflexes `/ʈ, ɳ, ɭ/` are produced with a retracted apical/sublaminal constriction behind the alveolar ridge vs denti-alveolar `/t̪, n, l/`. Generic Kannada lexicon entries do NOT prove Karavali or Tulu-contact pronunciation; dialect provenance remains `unverified_region` until Karavali speakers validate the worksheet.

## D05 — Indian Tamil: Final Nasals, Register, and `பனம்/பணம்`
- **Word-Final Nasal Asymmetry (`SRC-015`):** In colloquial Indian Tamil, word-final `-Vn` (`என்`, `உன்`, `நான்`) frequently surfaces as a nasalized vowel `[ẽː, ũː, n̪aː̃]`, whereas word-final `-Vɳ` (`எண்`, `உண்`, `நாண்`) takes an epenthetic `[ɯ]` (`[eɳɳɯ, uɳɳɯ, n̪aːɳɯ]`). Therefore `என்/எண்` (Gemini A / GPT C), `உன்/உண்` (Gemini A / GPT C), `நான்/நாண்`, `ஊன்/ஊண்`, and `கான்/காண்` are **NOT** strict minimal pairs in colloquial Indian Tamil; they are classified **V2** (`conditional` — strict only in careful literary reading).
- **`பனம்/பணம்` (`TA-IN-D01` / `INN26`):** Confirmed **X (`invalid`)**. `பனம்` is a bound combining stem of `பனை` ("palmyra palm", e.g., `பனங்காய்`), not a standalone noun (`SRC-001`, `SRC-002`).
- **Dental `ந` vs Alveolar `ன`:** Distributionally conditioned in modern Tamil (dental initially and before dental stops; alveolar medially/finally); not treated as freely contrastive.

## D06 — Sri Lankan Tamil: No Borrowed Dialect Certainty
- **Funetics J3 (`SRC-007`, directly inspected):** Directly documents Jaffna Tamil `மனம்` `[manəm]` ("mind") vs `மணம்` `[mɐɳəm]` ("fragrance") and secondary `நீலம்` `[niːləm]` ("blue") vs `நீளம்` `[nɨːɭəm]` ("length"), showing natural conditioned vowel retraction/centralization before retroflexes. Embedded MP3s exist on Funetics as **reference-only** (no open redistribution license).
- **Zero Borrowed Indian Audio:** All 13 other Sri Lankan Tamil V1 pairs have shared Tamil lexical support (`SRC-001`, `SRC-002`) but are explicitly tagged `shared_tamil_lexicon_unverified_sl_region`. Indian Tamil Commons recordings (`Booradleyp`, `Sriveenkat`) are strictly blocked from linking to Sri Lankan Tamil (`audio_reuse = 0`). Separate validation worksheets are generated for **Jaffna** and **Batticaloa**.

## D07 — Existing Recordings: Gemini's Zero versus GPT's Specific Hits
- **Resolution:** Gemini missed the Malayalam Lingua Libre 50K corpus hits (`Vis M`, `BhagyaMohan`, `Netha Hussain`) and the same-day Tamil `Booradleyp` files (`Ta-கனம்/கணம்.ogg`, `Ta-கனி/கணி.ogg`, `Ta-தினை/திணை.ogg`, `Ta-பானம்/பாணம்.ogg`, `Ta-நான்/நாண்.ogg`), AND missed Marathi `नंदिनी रानडे` (`मन/मण`) and Kannada `AnshulBhagwat` (`ಅನ್ನ/ಅಣ್ಣ`). GPT found 35 file-page leads (including `BhagyaMohan`'s mixed CC0 / CC BY-SA 4.0 licenses on `എന്ന`/`എണ്ണ`, which we confirmed live!) but did not download, decode, or technically QC any files, and missed Marathi `मन/मण`, Kannada `ಅನ್ನ/ಅಣ್ಣ`, Malayalam `മനം/മണം` (3 speakers!), `കാനം/കാണം`, `വാനം/വാണം`, and Tamil `என்/எண்` (`Sriveenkat`).
- **Distinction Preserved:** We separate `existing_audio_reuse_ready` (**20** primary nasal + **6** secondary pairs, all 66 files downloaded, SHA-1 verified, decoded, and QC'd) from `production_scored_ready` (**0** pairs — pending blind native perceptual & dialect QC).

## D08 — Secondary Laterals & Retroflex Approximant (`[l] / [ɭ] / [ɻ]`)
- **Audit Scope:** All 63 Gemini Table 8 sets + 43 GPT `FUTURE_LATERALS.csv` pairs reconciled into **88 canonical secondary entries** (**75 V1**, **12 U**, **1 F**), strictly separated from primary nasals.
- **Triplets Verified:** All 7 Gemini triplets (`ML-LAT-T01` `കലി/കളി/കഴി`, `ML-LAT-T02` `വലി/വളി/വഴി`, `TA-LAT-T01` `வலி/வளி/வழி`, `TA-LAT-T02` `ஒலி/ஒளி/ஒழி`, `TA-LAT-T03` `அலை/அளை/அழை`, `TA-LAT-T04` `தலை/தளை/தழை`, `TA-LAT-T05` `கலி/களி/கழி`) have all 3 members lexically confirmed and represent genuine `[l]/[ɭ]/[ɻ]` contrasts (explicitly distinguishing retroflex approximant `[ɻ]` from laterals `[l, ɭ]`). However, several members (`வளி`, `கலி`, `ஒழி`, `அளை`, `தளை`) are literary or bare-imperative forms, so they are tagged `natural_careful_reading` rather than everyday colloquial nouns. Bonus: Malayalam `കലി/കളി/കഴി` has a **complete 3-word same-speaker CC BY-SA 4.0 recording set by `Vis M` (`AUD-035`, `AUD-036`, `AUD-037`, all QC=pass, SNR 55–65 dB)**!
""")

    # 5. AUDIO_RIGHTS_AND_ATTRIBUTION.md
    attr_lines = [
        "# Audio Rights, Provenance, and Attribution Register",
        "",
        "*Note: This register documents item-level license metadata retrieved directly from Wikimedia Commons API (`imageinfo.extmetadata`) on 2026-12-12. It is an engineering and provenance audit, not formal legal counsel.*",
        "",
        "## License & Redistribution Summary",
        "- **Bundled in `audio/` (66 files, 37 same-contributor pairs):** Exclusively **CC0 1.0**, **CC BY-SA 3.0**, and **CC BY-SA 4.0** human recordings from Wikimedia Commons / Lingua Libre. Zero restricted, synthetic, or unknown-license files are bundled.",
        "- **Attribution & Share-Alike:** CC0 files require no attribution (credit still preserved for provenance). CC BY-SA 3.0/4.0 files require preserving author credit, license link, and ShareAlike terms for any derivative audio adaptations (packaging unmodified audio files alongside an app does not automatically force the entire application codebase under CC BY-SA, but derivative clips must retain CC BY-SA).",
        "- **Reference-Only / Excluded External Corpora:**",
        "  - **Funetics J3 (`https://www.funetics.com/topic/j3`):** Reference-only. Embedded MP3s lack an explicit open redistribution license.",
        "  - **UCLA Phonetics Lab 1973 (`mal_word-list_1973_01.html`):** Reference-only academic archive; redistribution license unclear/restricted.",
        "  - **OpenSLR 63 (Malayalam), 64 (Marathi), 65 (Tamil):** Verified CC BY-SA 4.0, but contain **continuous sentences** (not isolated words); unsuitable for standalone isolated-word pairs without forced alignment and coarticulation caveats.",
        "",
        "## Item-Level Attribution Table (All 66 Downloaded & Decoded Assets)",
        "",
        "| Asset ID | Local File | Source Title | Credited Speaker / Uploader | Date | License | Technical QC | Canonical Commons URL |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in audio_reg:
        q = qc_by_id.get(r["asset_id"], {})
        attr_lines.append(
            f"| {r['asset_id']} | `{r['local_rel_path']}` | {r['source_file_title']} | {r['credited_speaker_name']} ({r['credited_speaker_type']}) | {r['date_original']} | {r['license_short']} | {q.get('technical_qc_status','')} ({q.get('technical_qc_flags','')}) | {r['canonical_url']} |"
        )
    open(f"{OUT_DIR}/AUDIO_RIGHTS_AND_ATTRIBUTION.md", "w", encoding="utf-8").write("\n".join(attr_lines) + "\n")

    # 6. SCIENTIFIC_EVIDENCE.md
    open(f"{OUT_DIR}/SCIENTIFIC_EVIDENCE.md", "w", encoding="utf-8").write("""# Scientific & Pedagogical Synthesis — Svarachanam

## 1. Sinhala Phonological Baseline & Why Training Is Needed
- Modern colloquial Sinhala has merged historical retroflex `/ɳ/` and `/ɭ/` into anterior coronal `/n/` and `/l/` in everyday speech, even though written literary Sinhala strictly preserves etymological `ණ/න` and `ළ/ල` (`SRC-013`). While individual speakers with formal literary/Pali/Sanskrit training or bilingual Tamil exposure may vary, most native Sinhala listeners assimilate non-native anterior-vs-retroflex nasal pairs into a single L1 category (Single-Category assimilation under Best's PAM; Harnsberger 2001 `SRC-009`).
- **Acoustic Cues That Matter:** Unlike stops (which have strong release-burst cues), nasals have weak internal place cues and rely heavily on **VC and CV formant transitions**—most notably a **lowered F3 (and F3–F2 convergence)** entering and exiting retroflex `/ɳ/` caused by the sublingual cavity behind the curled/retracted tongue tip, plus **secondary palatalization vs velarization** (raised vs lowered F2 on adjacent vowels) in Malayalam's dental–alveolar geminate contrast (`SRC-005` Khan 2021; `SRC-008` Kochetov et al. 2023).

## 2. Evidence on High-Variability Phonetic Training (HVPT)
- **What is directly supported:** Harnsberger (2001, `SRC-009`) directly tested cross-language perception of Malayalam, Marathi, and Oriya coronal nasals across seven listener groups (including Marathi, Malayalam, Tamil, and English), demonstrating that non-native coronal nasal contrasts are perceptually difficult and assimilation-dependent. General L2 HVPT literature shows that **identification with immediate feedback** across **multiple talkers and varied vowel frames** outperforms single-talker or discrimination-only training for building robust categories and generalizing to novel talkers.
- **Honest Caveat:** No randomized controlled trial has established a fixed number of days to mastery for Sinhala L1 learners on Indic retroflex nasals; do not promise fixed-day timelines.

## 3. Practical Staged Curriculum (Grounded in Actually Available Data)
1. **Stage 1 — Acoustic Familiarization (Laterals & Near-Minimals):** Start with acoustically salient lateral/approximant contrasts (`[l]/[ɭ]/[ɻ]`, e.g., Malayalam `Vis M` `കലി/കളി/കഴി`) and labeled near-minimal pairs (`F` tier) to train attention to F3 lowering.
2. **Stage 2 — Binary Anterior-vs-Retroflex Nasal Identification:** Use verified V1 binary pairs across varied vowel frames (`a`, `i`, `u`, `e`, `o`) and both singleton and geminate contexts—starting with Malayalam (where 3 distinct speakers already exist: `Vis M`, `BhagyaMohan`, `Netha Hussain`), expanding to Marathi, Kannada, Indian Tamil, and Sri Lankan Tamil as volunteer sessions clear validation.
3. **Stage 3 — Multi-Talker Generalization & Held-Out Speaker Testing:** Reserve at least 1 speaker per track as a held-out test talker; until multiple validated speakers exist for a track, explicitly label evaluation as **within-speaker**.
4. **Stage 4 — Malayalam Dental–Alveolar Geminates (Advanced):** Introduce only after anterior-vs-retroflex accuracy is stable, using explicitly controlled geminate contexts rather than constructed non-minimal triplets.

## 4. Learner-Facing Notation Key
Native script and broad phonemic IPA remain primary. Extended Devanagari and Sinhala orientation markers are learner aids only—never phonetic proof:

| Category | Broad IPA | Extended Devanagari | Sinhala Orientation (Orthographic Only) | Note |
|---|---|---|---|---|
| Dental nasal | `/n̪/` | `न` | `න` | Malayalam geminate dental; Tamil/Marathi/Kannada pre-dental allophone |
| Alveolar nasal | `/n/` | `ऩ` | `න` | Malayalam alveolar; Tamil `ன` (do not mechanically assign `ऩ` to Marathi) |
| Unspecified anterior nasal | `/n/` (anterior) | `न` (unmarked) | `න` | Use when dental vs alveolar exact articulation is unresolved |
| Retroflex nasal | `/ɳ/` | `ण` | `ණ` | Primary target across all 5 tracks |
| Dental/Alveolar lateral | `/l/` | `ल` | `ල` | Secondary track |
| Retroflex lateral | `/ɭ/` | `ळ` | `ළ` | Secondary track |
| Retroflex approximant | `/ɻ/` | `ऴ` | *(no native letter)* | Distinct from laterals (Malayalam `ഴ`, Tamil `ழ`) |
""")

    # 7. OPEN_QUESTIONS.md & CHECKPOINT.md
    open(f"{OUT_DIR}/OPEN_QUESTIONS.md", "w", encoding="utf-8").write(f"""# Open Questions Requiring Native-Speaker Validation or Future Acquisition

1. **Zero Project Native-Speaker Confirmations (`native_status = pending`):** All **71 V1** nasal candidates and **75 V1** secondary candidates require real native-speaker review via `volunteer/VALIDATION/` before moving to `volunteer/APPROVED/`.
2. **Sri Lankan Tamil Audio Gap (0 open-license pairs):** Jaffna and Batticaloa speakers must validate the 14 V1 Tamil pairs (`SRI_LANKAN_TAMIL_JAFFNA_V1_VALIDATION.md`, `SRI_LANKAN_TAMIL_BATTICALOA_V1_VALIDATION.md`) and record new same-session pairs.
3. **Perceptual & Dialect QC of the 66 Downloaded Commons Clips:** Technical QC (`AUDIO_QC.csv`) passed/flagged signal metrics, and `AUD-018` (`BhagyaMohan-മനം.wav`, 0.299 s) was flagged for short duration, while `Booradleyp` OGG clips (`AUD-051` to `AUD-066`) were flagged for edge/padding characteristics. **Blind native listener perceptual checks** are still required before any clip can set `production_scored_ready = true`.
4. **Speaker Identity on `Booradleyp` Tamil Files:** Commons metadata credits `Booradleyp` as uploader/author on 5 same-day Tamil nasal pairs, but does not independently certify that a single consistent native voice spoke all files; verify perceptually.
5. **Unresolved (`U` = 26 primary nasal, 12 secondary) Lexical Items:** Mostly Marathi/Kannada/Malayalam/Tamil words absent from English & native Wiktionaries and not yet checked in full print dictionaries (e.g., Marathi regional words beyond the 22 checked in Molesworth DSAL).
6. **V2 Disputed Forms (49 primary nasal):** Including Marathi `जन/जण`, Indian Tamil final-nasal pairs (`என்/எண்`, `உன்/உண்`, `நான்/நாண்`), and Malayalam homographs (`എന്നാൽ`, `നിന്നാൽ`).
""")

    open(f"{OUT_DIR}/CHECKPOINT.md", "w", encoding="utf-8").write(f"""# Resumable Audit Checkpoint

- **Timestamp (UTC):** {counts['generated_utc']}
- **Completion State:** `COMPLETE_DOCUMENTARY_AUDIT`
- **Production Data State:** `PRODUCTION_DATA_READY = false`
- **Completed Stages:** Stage 0 (Manifest & Crosswalk), Stage 1 (Disputes & Primary Phonology), Stage 2 (Full 176 Primary Nasal Union Audit), Stage 3 (199 Commons Audio Discovery + 66/66 Open-License Download, Decode & Technical QC), Stage 4 (Full 88 Secondary Lateral/Approximant Audit & 7 Triplets), Stage 5 (Volunteer Packages, Reports, Offline Dashboard, Verification Suite).
- **How to Resume (Without Repeating Work):**
  1. When volunteers return completed sheets from `volunteer/VALIDATION/`, update `native_status` and `dialect_evidence` in `CANDIDATE_REGISTRY.json` (or an overlay CSV) and re-run `scripts/08_build_volunteer_packages.py` to promote confirmed items into `volunteer/APPROVED/`.
  2. When native listeners complete blind perceptual QC on `audio/AUD-001`..`AUD-066`, update `linguistic_audio_qc_status` in `AUDIO_FILE_REGISTRY.csv` and `production_scored_ready` in `AUDIO_PAIR_MATRIX.csv`.
  3. Re-run `python3 tests/test_audit_package.py` and regenerate `SHA256SUMS.txt`.
""")

    # 8. FINAL_REPORT.md
    # Build top strongest practical pairs per language (up to 6 V1 per track)
    top_tables = []
    for tr in ["Marathi", "Malayalam", "Kannada", "Indian Tamil", "Sri Lankan Tamil"]:
        v1s = [r for r in nasal_rows if r["language"] == tr and r["tier"] == "V1"]
        v1s.sort(key=lambda r: (0 if r["existing_audio_reuse_ready"] else 1, 0 if r["practice_status"] == "everyday" else 1, r["candidate_id"]))
        top_tables.append(f"### {tr} (Showing top {min(6, len(v1s))} of {len(v1s)} V1 candidates)\n")
        top_tables.append("| ID | Word 1 / Word 2 | Glosses | Broad IPA (Inferred unless noted) | Practice | Audio Reuse? | Next Action |")
        top_tables.append("|---|---|---|---|---|---|---|")
        for r in v1s[:6]:
            ipa_s = " / ".join([x for x in r["phonemic_forms"] if x]) or "pending"
            aud_s = f"Yes ({','.join(r['audio_match_ids'])})" if r["existing_audio_reuse_ready"] else "No"
            act = "Blind perceptual QC + V1 sheet" if r["existing_audio_reuse_ready"] else "Send V1 validation sheet"
            top_tables.append(f"| {r['candidate_id']} | {r['word1']} / {r['word2']} | {r['sense1']} / {r['sense2']} | `{ipa_s}` | {r['practice_status']} | {aud_s} | {act} |")
        top_tables.append("")

    # Build verified audio pairs summary table (nasal)
    aud_table = [
        "| Match ID | Lang | Pair | Contributor (Role) | Same Day? | Licenses | Decoded? | Dur Diff (s) | RMS Diff (dB) | Production Ready? |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for p in audio_pm:
        if p["track_kind"] == "nasal":
            aud_table.append(
                f"| {p['audio_match_id']} | {p['lang_code']} | {p['word1']} / {p['word2']} | {p['credited_contributor']} ({p['speaker_match_status']}) | {p['session_match_status']} | {p['license_1']} / {p['license_2']} | {p['both_decoded']} | {p['dur_diff_s']} | {p['active_rms_diff_db']} | {p['production_scored_ready']} |"
            )

    open(f"{OUT_DIR}/FINAL_REPORT.md", "w", encoding="utf-8").write(f"""# Svarachanam — Final Evidence-Led Linguistic Reconciliation & Audio Acquisition Report

**Date:** 2026-12-12 | **Documentary Status:** `{counts['completion_status']}` | **Production Scored Status:** `PRODUCTION_DATA_READY = false`

## 1. Executive Conclusion & Root Cause of the 83 vs. 17 Contradiction
Every single one of GPT Work Mode's **17** A-category nasal pairs is also graded A in Gemini (100% overlap). The sharp headline gap between Gemini's **83 A** and GPT's **17 A** is **not** primarily a dispute over whether those words exist; it decomposes deterministically into:
- **46** Gemini-only A pairs that GPT never evaluated (coverage gap, not rejections),
- **18** pairs graded A by Gemini vs. B by GPT (stricter register, naturalness, and dialect-evidence thresholds in GPT), and
- **2** Indian Tamil word-final nasal pairs (`என்/எண்`, `உன்/உண்`) graded A by Gemini vs. C by GPT due to colloquial final-nasal realization asymmetry.

On audio, **both prior reports were materially incomplete**: Gemini reported **0** cleared open-license same-contributor pairs; GPT listed 35 file-page leads without downloading or decoding them. Our live Wikimedia Commons API audit verified **199** files and **downloaded, SHA-1 verified, decoded via FFmpeg/ffprobe, and technically QC'd 66 open-license (CC0 / CC BY-SA) files forming 37 complete same-contributor pairs** (28 primary nasal + 9 secondary lateral/approximant)—including brand-new same-speaker discoveries in **Marathi (`मन/मण`, `नंदिनी रानडे`)**, **Kannada (`ಅನ್ನ/ಅಣ್ಣ`, `AnshulBhagwat`, CC0, same day)**, and a **complete 3-way Malayalam lateral/approximant triplet (`കലി/കളി/കഴി`, `Vis M`)**.

## 2. Canonical Per-Track Results (Deduplicated by Language, Variety & NFC Word Pair)
All **328** original IDs across both reports (157 Gemini primary + 65 GPT primary + 63 Gemini secondary + 43 GPT secondary; note GPT's 91-row `REJECTED_AND_UNCERTAIN.csv` is an exact duplicate union of GPT's 48 non-A primary + 43 secondary rows) map 1-to-1 to **264 canonical entries** (**176** primary nasal + **88** secondary lateral/approximant).

### Primary Nasal Track (176 Canonical Entries)
| Track | Total | V1 (Validate) | V2 (Exploratory) | F (Familiarization) | X (Excluded) | U (Unresolved) | Existing Audio Reuse Ready | Recording Ready | Production Scored Ready |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
""" + "\n".join(
        f"| {tr} | {d['total_canonical']} | {d['tiers'].get('V1',0)} | {d['tiers'].get('V2',0)} | {d['tiers'].get('F',0)} | {d['tiers'].get('X',0)} | {d['tiers'].get('U',0)} | {d['existing_audio_reuse_ready']} | {d['recording_ready']} | {d['production_scored_ready']} |"
        for tr, d in counts["canonical_primary_nasal"]["by_track"].items()
    ) + f"""
| **Total Primary Nasal** | **{counts['canonical_primary_nasal']['total']}** | **{counts['canonical_primary_nasal']['tiers'].get('V1',0)}** | **{counts['canonical_primary_nasal']['tiers'].get('V2',0)}** | **{counts['canonical_primary_nasal']['tiers'].get('F',0)}** | **{counts['canonical_primary_nasal']['tiers'].get('X',0)}** | **{counts['canonical_primary_nasal']['tiers'].get('U',0)}** | **{counts['canonical_primary_nasal']['existing_audio_reuse_ready']}** | **0** | **0** |

### Secondary Lateral & Retroflex Approximant Track (88 Canonical Entries, Strictly Separate)
- **Totals:** **75 V1**, **12 U**, **1 F** (including **7** genuine phonological `[l]/[ɭ]/[ɻ]` 3-way triplets: 2 Malayalam, 5 Tamil; `existing_audio_reuse_ready = 6` sets, including Malayalam `കലി/കളി/കഴി` complete 3-way audio by `Vis M`).

## 3. Strongest Practical Nasal Pairs per Track
""" + "\n".join(top_tables) + """
## 4. Verified Open-License Same-Contributor Nasal Audio Matches (28 Matches Downloaded & Decoded)
All 66 unique files in `audio/` are verified CC0 / CC BY-SA 3.0 / CC BY-SA 4.0, matched against Commons SHA-1, decoded to 16 kHz mono PCM via FFmpeg, and measured in `AUDIO_QC.csv`. **None** are `production_scored_ready` yet because blind native listener perceptual & dialect QC has not been performed.

""" + "\n".join(aud_table) + """

*QC Highlights:* `AUD-018` (`BhagyaMohan-മനം.wav`) is only **0.299 s** (vs `0.768 s` for `മണം.wav`) and flagged `pass_with_warnings`; prefer `Vis M` or `Netha Hussain` for Malayalam `മനം/മണം`. All `Booradleyp` OGG files (`Ta-*.ogg`) carry `pass_with_warnings` and `same_uploader_voice_unconfirmed` (requiring perceptual voice confirmation).

## 5. Mandatory Docket Summary (Full Details in `DISCREPANCY_DOCKET.md`)
- **D01 (83 vs 17):** 17 shared A + 46 Gemini-only + 18 Gem-A/GPT-B + 2 Gem-A/GPT-C.
- **D02 (Marathi):** 21/22 core disputed words verified in Molesworth DSAL (`पेन` in `en.wikt`); `जन/जण` set to **V2** (affricate + numeral-bound); Varhadi merger documented.
- **D03 (Malayalam):** Khan (2021) confirms medial-geminate dental-alveolar contrast with palatalization/velarization; UCLA 1973 entries 8–10 (`p-` vs `k-`, "pin" typo) and 13–15 (`-e` vs `-a`) confirmed non-minimal (**F**); homographs `എന്നാൽ`/`നിന്നാൽ` set to **V2**; 0 strict nasal triplets verified.
- **D04 (Kannada):** Alar (`alar.ink`) verified 35/35 headwords directly; **20 V1** candidates; Kochetov et al. (2023) JIPA MRI confirms articulatory contrast; Karavali dialect remains pending volunteer confirmation.
- **D05 (Indian Tamil):** Word-final `என்/எண்`, `உன்/உண்`, `நான்/நாண்` set to **V2** (colloquial nasalization vs epenthetic `-ɯ`); `பனம்/பணம்` confirmed **X** (bound stem).
- **D06 (Sri Lankan Tamil):** Funetics J3 (`மனம்/மணம்`, `நீலம்/நீளம்`) directly verified; **0** Indian Tamil recordings borrowed into Sri Lankan Tamil; separate Jaffna & Batticaloa worksheets prepared.
- **D07 (Audio):** 66 open-license files downloaded & decoded (37 pairs); `existing_audio_reuse_ready` strictly separated from `production_scored_ready = 0`.
- **D08 (Secondary):** 88 canonical sets (75 V1, 7 triplets); retroflex approximant `[ɻ]` distinguished from laterals `[l, ɭ]`.

## 6. Volunteer Action Plan & Honest Limitations
- **Send immediately for validation (NOT recording):** `volunteer/VALIDATION/{MARATHI,MALAYALAM,KANNADA,INDIAN_TAMIL,SRI_LANKAN_TAMIL_JAFFNA,SRI_LANKAN_TAMIL_BATTICALOA}_V1_VALIDATION.md`, plus `V2_EXPLORATORY_QUESTIONS.md` for disputed items.
- **Hold until sign-off:** `volunteer/PENDING_VALIDATION/*_PILOT_{ORDERED,RANDOM}.txt` (`volunteer/APPROVED/` is intentionally empty).
- **Limitations:** Automated lexicon checks could not inspect print-only regional dictionaries for 26 `U` nasal rows; we did not perform human listening/perceptual verification on the 66 downloaded clips (objective signal QC only); OpenSLR 63/64/65 were verified as sentence corpora and not segmented; no volunteers were contacted.

## 7. How to Inspect & Resume
- Open `index.html` locally in any browser for the offline accessible audit dashboard (with playable local clips and blind preview toggle).
- Run `python3 tests/test_audit_package.py` to reproduce all automated integrity checks.
- Follow `CHECKPOINT.md` to ingest volunteer responses without repeating completed documentary work.
""")

    # 9. Build Self-Contained Offline Accessible Dark High-Contrast Dashboard (index.html)
    # Prepare compact JSON data embedded directly in HTML (no external fetch needed -> works via file://!)
    dash_data = {
        "counts": counts,
        "candidates": [
            {
                "id": r["candidate_id"],
                "kind": r["track_kind"],
                "lang": r["language"],
                "variety": r["variety"],
                "w1": r["word1"],
                "w2": r["word2"],
                "w3": r["word3"],
                "s1": r["sense1"],
                "s2": r["sense2"],
                "s3": r["sense3"],
                "ipa": " / ".join([x for x in r["phonemic_forms"] if x]),
                "dev": r["learner_notation"],
                "tier": r["tier"],
                "min": r["minimality_status"],
                "prac": r["practice_status"],
                "orig": r["source_original_grades"],
                "disagree": len(set(r["source_original_grades"].values())) > 1,
                "audio_ids": r["audio_match_ids"],
                "reuse": r["existing_audio_reuse_ready"],
                "reason": r["decision_reason"],
            }
            for r in reg
        ],
        "audio_pairs": [
            {
                "id": p["audio_match_id"],
                "kind": p["track_kind"],
                "lang": p["lang_code"],
                "w1": p["word1"],
                "w2": p["word2"],
                "spk": p["credited_contributor"],
                "spk_type": p["speaker_match_status"],
                "same_day": p["session_match_status"],
                "lic": f"{p['license_1']} / {p['license_2']}",
                "f1": areg_by_id[p["asset_id_1"]]["local_rel_path"],
                "f2": areg_by_id[p["asset_id_2"]]["local_rel_path"],
                "url1": areg_by_id[p["asset_id_1"]]["canonical_url"],
                "url2": areg_by_id[p["asset_id_2"]]["canonical_url"],
                "qc1": qc_by_id[p["asset_id_1"]]["technical_qc_status"],
                "qc2": qc_by_id[p["asset_id_2"]]["technical_qc_status"],
                "snr1": qc_by_id[p["asset_id_1"]]["snr_est_db"],
                "snr2": qc_by_id[p["asset_id_2"]]["snr_est_db"],
            }
            for p in audio_pm if p["both_decoded"] == "true"
        ],
    }

    # Build noscript fallback summary table
    ns_rows = "".join(
        f"<tr><td>{html.escape(tr)}</td><td>{d['total_canonical']}</td><td>{d['tiers'].get('V1',0)}</td><td>{d['tiers'].get('V2',0)}</td><td>{d['tiers'].get('F',0)}</td><td>{d['tiers'].get('X',0)}</td><td>{d['tiers'].get('U',0)}</td><td>{d['existing_audio_reuse_ready']}</td></tr>"
        for tr, d in counts["canonical_primary_nasal"]["by_track"].items()
    )

    dash_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Svarachanam — Offline Phonetic Audit Dashboard</title>
<style>
  :root {{
    --bg: #0d1117; --surface: #161b22; --surface2: #21262d; --border: #30363d;
    --text: #f0f6fc; --muted: #9ca3af; --accent: #58a6ff; --v1: #3fb950;
    --v2: #d29922; --f: #a371f7; --x: #f85149; --u: #8b949e;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, 'Segoe UI', Roboto, 'Noto Sans', sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
  header {{ padding: 1.5rem 2rem; border-bottom: 1px solid var(--border); background: var(--surface); }}
  h1 {{ margin: 0 0 0.4rem; font-size: 1.6rem; }}
  .sub {{ color: var(--muted); font-size: 0.95rem; margin: 0; }}
  main {{ max-width: 1400px; margin: 0 auto; padding: 1.5rem 2rem; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0.9rem; margin-bottom: 1.5rem; }}
  .kpi {{ background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1rem; }}
  .kpi .num {{ font-size: 1.8rem; font-weight: 700; color: var(--accent); }}
  .kpi .lbl {{ font-size: 0.82rem; color: var(--muted); }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: center; background: var(--surface); padding: 1rem; border-radius: 8px; border: 1px solid var(--border); margin-bottom: 1.2rem; }}
  select, input, button {{ background: var(--surface2); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 0.5rem 0.75rem; font-size: 0.95rem; min-height: 42px; }}
  select:focus, input:focus, button:focus {{ outline: 3px solid var(--accent); outline-offset: 2px; }}
  button {{ cursor: pointer; font-weight: 600; }}
  button.active {{ background: var(--accent); color: #0d1117; border-color: var(--accent); }}
  .badge {{ display: inline-block; padding: 0.15rem 0.5rem; border-radius: 999px; font-size: 0.78rem; font-weight: 700; }}
  .b-V1 {{ background: rgba(63,185,80,0.2); color: var(--v1); border: 1px solid var(--v1); }}
  .b-V2 {{ background: rgba(210,153,34,0.2); color: var(--v2); border: 1px solid var(--v2); }}
  .b-F {{ background: rgba(163,113,247,0.2); color: var(--f); border: 1px solid var(--f); }}
  .b-X {{ background: rgba(248,81,73,0.2); color: var(--x); border: 1px solid var(--x); }}
  .b-U {{ background: rgba(139,148,158,0.2); color: var(--u); border: 1px solid var(--u); }}
  .script {{ font-size: 1.35rem; font-weight: 600; letter-spacing: 0.01em; }}
  .ipa {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; color: #79c0ff; font-size: 0.92rem; }}
  .blind-hidden {{ display: none; }}
  table {{ width: 100%; border-collapse: collapse; background: var(--surface); border-radius: 8px; overflow: hidden; margin-bottom: 2rem; }}
  th, td {{ text-align: left; padding: 0.7rem 0.85rem; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ background: var(--surface2); font-size: 0.85rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  tr:hover {{ background: rgba(88,166,255,0.06); }}
  .audio-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 1rem; }}
  .audio-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 1rem; }}
  audio {{ width: 100%; height: 36px; margin-top: 0.35rem; }}
  a {{ color: var(--accent); }}
  .status-banner {{ background: rgba(210,153,34,0.14); border: 1px solid var(--v2); border-radius: 8px; padding: 0.85rem 1rem; margin-bottom: 1.2rem; font-size: 0.92rem; }}
</style>
</head>
<body>
<header>
  <h1>स्वरचनम् — Svarachanam Offline Phonetic Audit Dashboard</h1>
  <p class="sub">Documentary Audit: <strong>COMPLETE_DOCUMENTARY_AUDIT</strong> · Production Scored Ready: <strong>0 (Pending Native Perceptual &amp; Dialect QC)</strong> · Self-Contained Offline Package (2026-12-12)</p>
</header>
<main>
  <div class="status-banner" role="status">
    <strong>Verification Gate Notice:</strong> 71 primary nasal V1 candidates are ready for native-speaker validation sheets (<code>volunteer/VALIDATION/</code>). 66 CC0/CC BY-SA audio clips (37 same-contributor pairs) are decoded locally below for lawful offline audit, but <strong>0 clips are approved for scored training</strong> until independent native perceptual &amp; dialect review completes.
  </div>

  <section class="kpis" aria-label="Summary Metrics">
    <div class="kpi"><div class="num">264</div><div class="lbl">Canonical Entries (176 Nasal + 88 Secondary)</div></div>
    <div class="kpi"><div class="num">328 / 328</div><div class="lbl">Original IDs Mapped 1-to-1</div></div>
    <div class="kpi"><div class="num" style="color:var(--v1)">71</div><div class="lbl">Primary Nasal V1 (Validate)</div></div>
    <div class="kpi"><div class="num" style="color:var(--v2)">49</div><div class="lbl">Primary Nasal V2 (Exploratory)</div></div>
    <div class="kpi"><div class="num" style="color:var(--accent)">37</div><div class="lbl">Decoded Open-License Audio Pairs (66 Files)</div></div>
    <div class="kpi"><div class="num" style="color:var(--x)">0</div><div class="lbl">Production Scored Ready (Gate Enforced)</div></div>
  </section>

  <noscript>
    <h2>Primary Nasal Summary (Static No-JavaScript View)</h2>
    <table>
      <thead><tr><th>Track</th><th>Total</th><th>V1</th><th>V2</th><th>F</th><th>X</th><th>U</th><th>Audio Reuse Ready</th></tr></thead>
      <tbody>{ns_rows}</tbody>
    </table>
    <p>Enable JavaScript for interactive filtering and audio playback, or inspect <code>CANDIDATE_REGISTRY.csv</code> and <code>AUDIO_PAIR_MATRIX.csv</code> directly.</p>
  </noscript>

  <div class="controls" role="region" aria-label="Registry Filters">
    <label for="fKind">Track Kind:</label>
    <select id="fKind">
      <option value="primary_nasal" selected>Primary Nasal (176)</option>
      <option value="secondary_lateral_approximant">Secondary Laterals &amp; Approximant (88)</option>
      <option value="ALL">All (264)</option>
    </select>
    <label for="fLang">Language:</label>
    <select id="fLang">
      <option value="ALL">All Languages</option>
      <option value="Marathi">Marathi</option>
      <option value="Malayalam">Malayalam</option>
      <option value="Kannada">Kannada</option>
      <option value="Indian Tamil">Indian Tamil</option>
      <option value="Sri Lankan Tamil">Sri Lankan Tamil</option>
    </select>
    <label for="fTier">Tier:</label>
    <select id="fTier">
      <option value="ALL">All Tiers</option>
      <option value="V1">V1 — Validate</option>
      <option value="V2">V2 — Exploratory</option>
      <option value="F">F — Familiarization</option>
      <option value="X">X — Excluded</option>
      <option value="U">U — Unresolved</option>
    </select>
    <input id="fSearch" type="search" placeholder="Search word, gloss, ID..." aria-label="Search candidates">
    <button id="btnDisagree" type="button" aria-pressed="false">Disagreements Only</button>
    <button id="btnAudio" type="button" aria-pressed="false">Has Decoded Audio</button>
    <button id="btnBlind" type="button" aria-pressed="false">Blind Mode (Hide IPA/Cues)</button>
  </div>

  <p id="rowCount" class="sub" style="margin-bottom:0.6rem"></p>
  <div style="overflow-x:auto">
    <table aria-label="Canonical Candidate Registry">
      <thead>
        <tr>
          <th>ID</th><th>Language</th><th>Words</th><th>Glosses</th><th class="cue-col">IPA / Notation</th><th>Original Grades</th><th>Tier</th><th>Audio</th><th>Decision Reason</th>
        </tr>
      </thead>
      <tbody id="tbody"></tbody>
    </table>
  </div>

  <h2>Playable Local Open-License Same-Contributor Audio Pairs (37 Decoded Pairs — No Auto-Play)</h2>
  <p class="sub" style="margin-bottom:1rem">All clips below are lawfully downloaded CC0 / CC BY-SA 3.0 / CC BY-SA 4.0 files verified via FFmpeg/ffprobe. Use <strong>Blind Mode</strong> above to hide IPA/pronunciation cues before listening.</p>
  <div id="audioGrid" class="audio-grid"></div>
</main>
<script>
const DATA = {json.dumps(dash_data, ensure_ascii=False)};
let onlyDisagree = false, onlyAudio = false, blindMode = false;

function esc(s) {{ return String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}

function renderTable() {{
  const kind = document.getElementById('fKind').value;
  const lang = document.getElementById('fLang').value;
  const tier = document.getElementById('fTier').value;
  const q = document.getElementById('fSearch').value.trim().toLowerCase();
  const rows = DATA.candidates.filter(r => {{
    if (kind !== 'ALL' && r.kind !== kind) return false;
    if (lang !== 'ALL' && r.lang !== lang) return false;
    if (tier !== 'ALL' && r.tier !== tier) return false;
    if (onlyDisagree && !r.disagree) return false;
    if (onlyAudio && !r.reuse) return false;
    if (q) {{
      const hay = (r.id+' '+r.w1+' '+r.w2+' '+r.w3+' '+r.s1+' '+r.s2+' '+r.s3+' '+r.reason).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  document.getElementById('rowCount').textContent = `Showing ${{rows.length}} of ${{DATA.candidates.length}} canonical entries`;
  const tbody = document.getElementById('tbody');
  tbody.innerHTML = rows.map(r => {{
    const words = [r.w1, r.w2, r.w3].filter(Boolean).join(' / ');
    const glosses = [r.s1, r.s2, r.s3].filter(Boolean).join(' / ');
    const origStr = Object.entries(r.orig).map(([k,v]) => `${{k}}:${{v}}`).join(', ');
    const cueCls = blindMode ? 'blind-hidden' : '';
    return `<tr>
      <td><code>${{esc(r.id)}}</code></td>
      <td>${{esc(r.lang)}}</td>
      <td class="script">${{esc(words)}}</td>
      <td>${{esc(glosses)}}</td>
      <td class="cue-col ${{cueCls}}"><div class="ipa">${{esc(r.ipa)}}</div><div class="sub">${{esc(r.dev)}}</div></td>
      <td><small>${{esc(origStr)}}</small></td>
      <td><span class="badge b-${{esc(r.tier)}}">${{esc(r.tier)}}</span></td>
      <td>${{r.reuse ? 'Yes ('+esc(r.audio_ids.join(','))+')' : '—'}}</td>
      <td><small>${{esc(r.reason)}}</small></td>
    </tr>`;
  }}).join('');
  document.querySelectorAll('.cue-col').forEach(el => el.classList.toggle('blind-hidden', blindMode));
}}

function renderAudio() {{
  const grid = document.getElementById('audioGrid');
  grid.innerHTML = DATA.audio_pairs.map(p => `
    <div class="audio-card">
      <div><strong><code>${{esc(p.id)}}</code> · ${{esc(p.lang.toUpperCase())}} (${{esc(p.kind)}})</strong></div>
      <div class="script" style="margin:0.25rem 0">${{esc(p.w1)}} / ${{esc(p.w2)}}</div>
      <div class="sub">Contributor: ${{esc(p.spk)}} (${{esc(p.spk_type)}}) · ${{esc(p.same_day)}}</div>
      <div class="sub">License: ${{esc(p.lic)}} · QC: ${{esc(p.qc1)}} / ${{esc(p.qc2)}} (SNR ${{esc(p.snr1)}}/${{esc(p.snr2)}} dB)</div>
      <div style="margin-top:0.5rem"><small><strong>${{esc(p.w1)}}</strong> (<a href="${{esc(p.url1)}}" target="_blank" rel="noopener">Commons</a>)</small><audio controls preload="none" src="${{esc(p.f1)}}"></audio></div>
      <div style="margin-top:0.4rem"><small><strong>${{esc(p.w2)}}</strong> (<a href="${{esc(p.url2)}}" target="_blank" rel="noopener">Commons</a>)</small><audio controls preload="none" src="${{esc(p.f2)}}"></audio></div>
    </div>
  `).join('');
}}

['fKind','fLang','fTier'].forEach(id => document.getElementById(id).addEventListener('change', renderTable));
document.getElementById('fSearch').addEventListener('input', renderTable);
document.getElementById('btnDisagree').addEventListener('click', e => {{ onlyDisagree = !onlyDisagree; e.target.classList.toggle('active', onlyDisagree); e.target.setAttribute('aria-pressed', onlyDisagree); renderTable(); }});
document.getElementById('btnAudio').addEventListener('click', e => {{ onlyAudio = !onlyAudio; e.target.classList.toggle('active', onlyAudio); e.target.setAttribute('aria-pressed', onlyAudio); renderTable(); }});
document.getElementById('btnBlind').addEventListener('click', e => {{ blindMode = !blindMode; e.target.classList.toggle('active', blindMode); e.target.setAttribute('aria-pressed', blindMode); renderTable(); }});

renderTable();
renderAudio();
</script>
</body>
</html>
"""
    open(f"{OUT_DIR}/index.html", "w", encoding="utf-8").write(dash_html)
    print("Generated README.md, EXECUTIVE_DECISION.md, FINAL_REPORT.md, DATA_DICTIONARY.md, DISCREPANCY_DOCKET.md, AUDIO_RIGHTS_AND_ATTRIBUTION.md, SCIENTIFIC_EVIDENCE.md, OPEN_QUESTIONS.md, CHECKPOINT.md, and index.html!")


if __name__ == "__main__":
    main()

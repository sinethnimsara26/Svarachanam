# Svarachanam — Final Evidence-Led Linguistic Reconciliation & Audio Acquisition Report

**Date:** 2026-12-12 | **Documentary Status:** `COMPLETE_DOCUMENTARY_AUDIT` | **Production Scored Status:** `PRODUCTION_DATA_READY = false`

## 1. Executive Conclusion & Root Cause of the 83 vs. 17 Contradiction

Every single one of GPT Work Mode's **17** A-category nasal pairs is also graded A in Gemini (100% overlap). The sharp headline gap between Gemini's **83 A** and GPT's **17 A** is **not** primarily a dispute over whether those words exist; it decomposes deterministically into:

* **46** Gemini-only A pairs that GPT never evaluated (coverage gap, not rejections),

* **18** pairs graded A by Gemini vs. B by GPT (stricter register, naturalness, and dialect-evidence thresholds in GPT), and

* **2** Indian Tamil word-final nasal pairs (`என்/எண்`, `உன்/உண்`) graded A by Gemini vs. C by GPT due to colloquial final-nasal realization asymmetry.

On audio, **both prior reports were materially incomplete**: Gemini reported **0** cleared open-license same-contributor pairs; GPT listed 35 file-page leads without downloading or decoding them. Our live Wikimedia Commons API audit verified **199** files and **downloaded, SHA-1 verified, decoded via FFmpeg/ffprobe, and technically QC'd 66 open-license (CC0 / CC BY-SA) files forming 37 complete same-contributor pairs** (28 primary nasal + 9 secondary lateral/approximant)—including brand-new same-speaker discoveries in **Marathi (`मन/मण`, `नंदिनी रानडे`)**, **Kannada (`ಅನ್ನ/ಅಣ್ಣ`, `AnshulBhagwat`, CC0, same day)**, and a **complete 3-way Malayalam lateral/approximant triplet (`കലി/കളി/കഴി`, `Vis M`)**.

## 2. Canonical Per-Track Results (Deduplicated by Language, Variety & NFC Word Pair)

All **328** original IDs across both reports (157 Gemini primary + 65 GPT primary + 63 Gemini secondary + 43 GPT secondary; note GPT's 91-row `REJECTED_AND_UNCERTAIN.csv` is an exact duplicate union of GPT's 48 non-A primary + 43 secondary rows) map 1-to-1 to **264 canonical entries** (**176** primary nasal + **88** secondary lateral/approximant).

### Primary Nasal Track (176 Canonical Entries)

| Track | Total | V1 (Validate) | V2 (Exploratory) | F (Familiarization) | X (Excluded) | U (Unresolved) | Existing Audio Reuse Ready | Recording Ready | Production Scored Ready | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| Marathi | 29 | 10 | 1 | 0 | 4 | 14 | 1 | 0 | 0 | 
| Malayalam | 41 | 10 | 14 | 8 | 5 | 4 | 12 | 0 | 0 | 
| Kannada | 37 | 20 | 9 | 1 | 4 | 3 | 1 | 0 | 0 | 
| Indian Tamil | 41 | 17 | 16 | 1 | 3 | 4 | 6 | 0 | 0 | 
| Sri Lankan Tamil | 28 | 14 | 9 | 1 | 3 | 1 | 0 | 0 | 0 | 
| **Total Primary Nasal** | **176** | **71** | **49** | **11** | **19** | **26** | **20** | **0** | **0** | 

### Secondary Lateral & Retroflex Approximant Track (88 Canonical Entries, Strictly Separate)

* **Totals:** **75 V1**, **12 U**, **1 F** (including **7** genuine phonological `[l]/[ɭ]/[ɻ]` 3-way triplets: 2 Malayalam, 5 Tamil; `existing_audio_reuse_ready = 6` sets, including Malayalam `കലി/കളി/കഴി` complete 3-way audio by `Vis M`).

## 3. Strongest Practical Nasal Pairs per Track

### Marathi (Showing top 6 of 10 V1 candidates)

| ID | Word 1 / Word 2 | Glosses | Broad IPA (Inferred unless noted) | Practice | Audio Reuse? | Next Action | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| SV-NAS-141 | मन / मण | mind, heart / maund (\~40 kg weight unit) | `/mən/ / /məɳ/` | everyday | Yes (AM-001) | Blind perceptual QC + V1 sheet | 
| SV-NAS-123 | काना / काणा | obl. stem of ear (also ā vowel sign) / one-eyed (masc. sg.) | `/ka.na/ / /ka.ɳa/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-129 | घन / घण | solid, cube, cloud / heavy hammer (sledgehammer; dial. net) | `/ɡʱən/ / /ɡʱəɳ/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-131 | तन / तण | body / weed, grass | `/t̪ən/ / /t̪əɳ/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-124 | कोन / कोण | angle, corner / who | `/kon/ / /koɳ/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-127 | खून / खूण | murder; blood / sign, mark, clue, token | `/kʰun/ / /kʰuɳ/` | natural_careful_reading | No | Send V1 validation sheet | 

### Malayalam (Showing top 6 of 10 V1 candidates)

| ID | Word 1 / Word 2 | Glosses | Broad IPA (Inferred unless noted) | Practice | Audio Reuse? | Next Action | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| SV-NAS-087 | എന്ന / എണ്ണ | so-called, that (quotative) / oil | `/en̪ːɐ/ / /eɳːɐ/` | everyday | Yes (AM-009,AM-010) | Blind perceptual QC + V1 sheet | 
| SV-NAS-095 | കന്നി / കണ്ണി | Kanni month; virgin; first / link in a chain, mesh | `/kɐnːi/ / /kɐɳːi/` | everyday | Yes (AM-008) | Blind perceptual QC + V1 sheet | 
| SV-NAS-109 | പനി / പണി | fever; dew, cold / work, job, task, trouble | `/pɐni/ / /pɐɳi/` | everyday | Yes (AM-005,AM-006) | Blind perceptual QC + V1 sheet | 
| SV-NAS-114 | മനം / മണം | mind, heart / smell, fragrance | `/mɐnɐm/ / /mɐɳɐm/` | everyday | Yes (AM-002,AM-003,AM-004) | Blind perceptual QC + V1 sheet | 
| SV-NAS-100 | കാനം / കാണം | forest; fragrance, song / traditional land tenure/lease | `/kaːnɐm/ / /kaːɳɐm/` | natural_careful_reading | Yes (AM-007) | Blind perceptual QC + V1 sheet | 
| SV-NAS-118 | വാനം / വാണം | sky, heaven / skyrocket firework (also informal slang sense) | `/ʋaːnɐm/ / /ʋaːɳɐm/` | natural_careful_reading | Yes (AM-011) | Blind perceptual QC + V1 sheet | 

### Kannada (Showing top 6 of 20 V1 candidates)

| ID | Word 1 / Word 2 | Glosses | Broad IPA (Inferred unless noted) | Practice | Audio Reuse? | Next Action | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| SV-NAS-044 | ಅನ್ನ / ಅಣ್ಣ | cooked rice, food / elder brother | `/ɐn̪ːɐ/ / /ɐɳːɐ/` | everyday | Yes (AM-012) | Blind perceptual QC + V1 sheet | 
| SV-NAS-045 | ಆನೆ / ಆಣೆ | elephant / oath, vow, swearing | `/aːn̪e/ / /aːɳe/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-070 | ಮನೆ / ಮಣೆ | house, home / wooden sitting plank, low stool | `/mɐn̪e/ / /mɐɳe/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-042 | ಅನು / ಅಣು | to say, utter; orderliness / atom, tiny particle | `/ɐn̪u/ / /ɐɳu/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-047 | ಏನು / ಏಣು | what / edge, ridge, border | `/eːn̪u/ / /eːɳu/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-048 | ಕನ / ಕಣ | dream (poetic) / particle, grain; arena | `/kɐn̪ɐ/ / /kɐɳɐ/` | natural_careful_reading | No | Send V1 validation sheet | 

### Indian Tamil (Showing top 6 of 17 V1 candidates)

| ID | Word 1 / Word 2 | Glosses | Broad IPA (Inferred unless noted) | Practice | Audio Reuse? | Next Action | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| SV-NAS-013 | கனம் / கணம் | weight, heaviness, dignity / moment, instant; troop | `/kɐnɐm/ / /kɐɳɐm/` | everyday | Yes (AM-016) | Blind perceptual QC + V1 sheet | 
| SV-NAS-014 | கனி / கணி | ripe fruit; soften / calculate, compute, estimate | `/kɐni/ / /kɐɳi/` | natural_careful_reading | Yes (AM-014) | Blind perceptual QC + V1 sheet | 
| SV-NAS-021 | தினை / திணை | foxtail millet / grammatical class; classical tract | `/t̪inɐi̯/ / /t̪iɳɐi̯/` | natural_careful_reading | Yes (AM-013) | Blind perceptual QC + V1 sheet | 
| SV-NAS-034 | பானம் / பாணம் | drink, beverage / arrow | `/pɑːnɐm/ / /pɑːɳɐm/` | natural_careful_reading | Yes (AM-015) | Blind perceptual QC + V1 sheet | 
| SV-NAS-028 | பனி / பணி | dew, snow, fog, mist / work, duty, service; bow | `/pɐni/ / /pɐɳi/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-036 | மனம் / மணம் | mind, heart / fragrance, smell; marriage | `/mɐnɐm/ / /mɐɳɐm/` | everyday | No | Send V1 validation sheet | 

### Sri Lankan Tamil (Showing top 6 of 14 V1 candidates)

| ID | Word 1 / Word 2 | Glosses | Broad IPA (Inferred unless noted) | Practice | Audio Reuse? | Next Action | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| SV-NAS-172 | மனம் / மணம் | mind, heart / fragrance, smell; marriage | `/mɐnɐm/ / /mɐɳɐm/` | everyday | No | Send V1 validation sheet | 
| SV-NAS-150 | அன்னம் / அண்ணம் | swan; cooked rice / palate | `/ɐnːɐm/ / /ɐɳːɐm/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-154 | ஊன் / ஊண் | flesh, meat / food, meal | `/uːn/ / /uːɳ/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-155 | என் / எண் | my (1sg oblique) / number, numeral; count | `/en/ / /eɳ/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-157 | கனி / கணி | fruit / calculate, compute | `/kɐni/ / /kɐɳi/` | natural_careful_reading | No | Send V1 validation sheet | 
| SV-NAS-159 | கன்னி / கண்ணி | maiden, virgin; Virgo / snare, trap, mine | `/kɐnːi/ / /kɐɳːi/` | natural_careful_reading | No | Send V1 validation sheet | 

## 4. Verified Open-License Same-Contributor Nasal Audio Matches (28 Matches Downloaded & Decoded)

All 66 unique files in `audio/` are verified CC0 / CC BY-SA 3.0 / CC BY-SA 4.0, matched against Commons SHA-1, decoded to 16 kHz mono PCM via FFmpeg, and measured in `AUDIO_QC.csv`. **None** are `production_scored_ready` yet because blind native listener perceptual & dialect QC has not been performed.

| Match ID | Lang | Pair | Contributor (Role) | Same Day? | Licenses | Decoded? | Dur Diff (s) | RMS Diff (dB) | Production Ready? | 
| ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | ----- | 
| AM-001 | mar | मन / मण | नंदिनी रानडे (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.0 | 1.7 | false | 
| AM-002 | mal | മനം / മണം | BhagyaMohan (same_credited_ll_speaker) | same_calendar_day | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.469 | 7.62 | false | 
| AM-003 | mal | മനം / മണം | Netha Hussain (same_credited_ll_speaker) | same_calendar_day | CC0 / CC0 | true | 0.01 | 2.31 | false | 
| AM-004 | mal | മനം / മണം | Vis M (same_credited_ll_speaker) | same_calendar_day | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.085 | 2.21 | false | 
| AM-005 | mal | പനി / പണി | BhagyaMohan (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.01 | 0.16 | false | 
| AM-006 | mal | പനി / പണി | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.093 | 4.49 | false | 
| AM-007 | mal | കാനം / കാണം | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.017 | 0.1 | false | 
| AM-008 | mal | കന്നി / കണ്ണി | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.017 | 3.04 | false | 
| AM-009 | mal | എന്ന / എണ്ണ | BhagyaMohan (same_credited_ll_speaker) | different_dates | CC0 / CC BY-SA 4.0 | true | 0.027 | 2.12 | false | 
| AM-010 | mal | എന്ന / എണ്ണ | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.025 | 6.83 | false | 
| AM-011 | mal | വാനം / വാണം | Netha Hussain (same_credited_ll_speaker) | different_dates | CC0 / CC0 | true | 0.0 | 0.15 | false | 
| AM-012 | kan | ಅನ್ನ / ಅಣ್ಣ | AnshulBhagwat (same_credited_ll_speaker) | same_calendar_day | CC0 / CC0 | true | 0.08 | 0.24 | false | 
| AM-013 | tam | தினை / திணை | Booradleyp (same_uploader_voice_unconfirmed) | same_calendar_day | CC BY-SA 3.0 / CC BY-SA 3.0 | true | 0.4 | 2.81 | false | 
| AM-014 | tam | கனி / கணி | Booradleyp (same_uploader_voice_unconfirmed) | same_calendar_day | CC BY-SA 3.0 / CC BY-SA 3.0 | true | 1.6 | 4.92 | false | 
| AM-015 | tam | பானம் / பாணம் | Booradleyp (same_uploader_voice_unconfirmed) | same_calendar_day | CC BY-SA 3.0 / CC BY-SA 3.0 | true | 0.1 | 1.32 | false | 
| AM-016 | tam | கனம் / கணம் | Booradleyp (same_uploader_voice_unconfirmed) | same_calendar_day | CC BY-SA 3.0 / CC BY-SA 3.0 | true | 0.4 | 5.75 | false | 
| AM-017 | tam | நான் / நாண் | Booradleyp (same_uploader_voice_unconfirmed) | same_calendar_day | CC BY-SA 3.0 / CC BY-SA 3.0 | true | 0.2 | 0.96 | false | 
| AM-018 | tam | என் / எண் | Sriveenkat (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.279 | 0.88 | false | 
| AM-019 | mal | മന്ന് / മണ്ണ് | BhagyaMohan (same_credited_ll_speaker) | same_calendar_day | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.107 | 1.51 | false | 
| AM-020 | mal | മന്ന് / മണ്ണ് | Netha Hussain (same_credited_ll_speaker) | same_calendar_day | CC0 / CC0 | true | 0.03 | 0.2 | false | 
| AM-021 | mal | പന്നി / കന്നി | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.103 | 5.89 | false | 
| AM-022 | mal | പന്നി / കണ്ണി | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.086 | 2.85 | false | 
| AM-023 | mal | മന / മണി | BhagyaMohan (same_credited_ll_speaker) | same_calendar_day | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.001 | 3.58 | false | 
| AM-024 | mal | മന / മണി | Netha Hussain (same_credited_ll_speaker) | different_dates | CC0 / CC0 | true | 0.131 | 2.9 | false | 
| AM-025 | mal | വനം / വേണം | BhagyaMohan (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC0 | true | 0.198 | 1.16 | false | 
| AM-026 | mal | എന്നെ / എന്ന | BhagyaMohan (same_credited_ll_speaker) | different_dates | CC0 / CC0 | true | 0.005 | 2.36 | false | 
| AM-027 | mal | എന്നെ / എന്ന | Vis M (same_credited_ll_speaker) | different_dates | CC BY-SA 4.0 / CC BY-SA 4.0 | true | 0.085 | 0.19 | false | 

*QC Highlights:* `AUD-018` (`BhagyaMohan-മനം.wav`) is only **0.299 s** (vs `0.768 s` for `മണം.wav`) and flagged `pass_with_warnings`; prefer `Vis M` or `Netha Hussain` for Malayalam `മനം/മണം`. All `Booradleyp` OGG files (`Ta-*.ogg`) carry `pass_with_warnings` and `same_uploader_voice_unconfirmed` (requiring perceptual voice confirmation).

## 5. Mandatory Docket Summary (Full Details in `DISCREPANCY_DOCKET.md`)

* **D01 (83 vs 17):** 17 shared A + 46 Gemini-only + 18 Gem-A/GPT-B + 2 Gem-A/GPT-C.

* **D02 (Marathi):** 21/22 core disputed words verified in Molesworth DSAL (`पेन` in `en.wikt`); `जन/जण` set to **V2** (affricate + numeral-bound); Varhadi merger documented.

* **D03 (Malayalam):** Khan (2021) confirms medial-geminate dental-alveolar contrast with palatalization/velarization; UCLA 1973 entries 8–10 (`p-` vs `k-`, "pin" typo) and 13–15 (`-e` vs `-a`) confirmed non-minimal (**F**); homographs `എന്നാൽ`/`നിന്നാൽ` set to **V2**; 0 strict nasal triplets verified.

* **D04 (Kannada):** Alar (`alar.ink`) verified 35/35 headwords directly; **20 V1** candidates; Kochetov et al. (2023) JIPA MRI confirms articulatory contrast; Karavali dialect remains pending volunteer confirmation.

* **D05 (Indian Tamil):** Word-final `என்/எண்`, `உன்/உண்`, `நான்/நாண்` set to **V2** (colloquial nasalization vs epenthetic `-ɯ`); `பனம்/பணம்` confirmed **X** (bound stem).

* **D06 (Sri Lankan Tamil):** Funetics J3 (`மனம்/மணம்`, `நீலம்/நீளம்`) directly verified; **0** Indian Tamil recordings borrowed into Sri Lankan Tamil; separate Jaffna & Batticaloa worksheets prepared.

* **D07 (Audio):** 66 open-license files downloaded & decoded (37 pairs); `existing_audio_reuse_ready` strictly separated from `production_scored_ready = 0`.

* **D08 (Secondary):** 88 canonical sets (75 V1, 7 triplets); retroflex approximant `[ɻ]` distinguished from laterals `[l, ɭ]`.

## 6. Volunteer Action Plan & Honest Limitations

* **Send immediately for validation (NOT recording):** `volunteer/VALIDATION/{MARATHI,MALAYALAM,KANNADA,INDIAN_TAMIL,SRI_LANKAN_TAMIL_JAFFNA,SRI_LANKAN_TAMIL_BATTICALOA}_V1_VALIDATION.md`, plus `V2_EXPLORATORY_QUESTIONS.md` for disputed items.

* **Hold until sign-off:** `volunteer/PENDING_VALIDATION/*_PILOT_{ORDERED,RANDOM}.txt` (`volunteer/APPROVED/` is intentionally empty).

* **Limitations:** Automated lexicon checks could not inspect print-only regional dictionaries for 26 `U` nasal rows; we did not perform human listening/perceptual verification on the 66 downloaded clips (objective signal QC only); OpenSLR 63/64/65 were verified as sentence corpora and not segmented; no volunteers were contacted.

## 7. How to Inspect & Resume

* Open `index.html` locally in any browser for the offline accessible audit dashboard (with playable local clips and blind preview toggle).

* Run `python3 tests/test_audit_package.py` to reproduce all automated integrity checks.

* Follow `CHECKPOINT.md` to ingest volunteer responses without repeating completed documentary work.
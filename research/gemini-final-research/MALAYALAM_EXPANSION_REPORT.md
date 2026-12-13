# Malayalam Deep Phonological & Lexical Expansion Report

## 1. Contrast Bin Matrix (Merged Registry)
| Bin ID | Contrast | Quantity | Position | Orthography | Merged V1 | Merged V2/F | Strict Triplet? |
|---|---|---|---|---|---:|---:|---|
| ML-BIN-01 | dental [n̪] vs alveolar [n] | geminate (ന്ന vs ന്ന) | medial | opaque_homograph | 0 | 3 | no |
| ML-BIN-02 | dental [n̪] vs alveolar [n] | singleton (ന vs ന) | initial_or_medial | predictable_allophony_mostly | 0 | 2 | no |
| ML-BIN-03 | anterior [n̪]/[n] vs retroflex [ɳ] | singleton (ന vs ണ) | medial | transparent | 19 | 45 | no |
| ML-BIN-04 | anterior [n̪n̪]/[nn] vs retroflex [ɳɳ] | geminate (ന്ന vs ണ്ണ) | medial | transparent_for_retroflex | 3 | 5 | no |
| ML-BIN-05 | anterior [n] vs retroflex [ɳ] | final_chillu (ൻ vs ൺ / -ന് vs -ണ്) | word_final | transparent_with_samvruthokaram_check | 1 | 5 | no |
| ML-BIN-06 | secondary [l] vs [ɭ] vs [ɻ] | singleton_and_geminate | medial_and_final | transparent | 40 | 95 | yes_multiple_secondary_triplets |

## 2. Scientific Findings on Dental `[n̪]` vs. Alveolar `[n]` vs. Retroflex `[ɳ]`
- **Primary Scholarship Verified:** Khan (2021) acoustic study of Malayalam dental vs. alveolar nasals (palatalization/velarization cues), Dart & Nihalani (1999), UCLA Phonetics Archive 1973/1979 word lists (live HTTP 200 verified), and LMU Munich Malayalam 6-place nasal demo (`kʌmmi / pʌn̪n̪i / kʌnni / kʌɳɳi / kʌɲɲi / kʌŋŋi`, live HTTP 200 verified with 10 audio links).
- **Why No Strict 3-Way Real-Word Nasal Triplet Exists in Searched Open Data:**
  1. Written Malayalam conflates dental `[n̪]` and alveolar `[n]` under `ന`/`ന്ന`.
  2. Famous textbook sets are near-minimal: UCLA 8–10 (`പന്നി/കന്നി/കണ്ണി`) has a `p-` vs `k-` onset confound (and Entry 8 prints "pin" as a typo for "pig"); UCLA 13–15 (`എന്ന/എന്നെ/എണ്ണ`) has a final vowel confound (`-a` vs `-e`).
  3. True homographs (e.g., `എന്നാൽ`, `നിന്നാൽ`) require controlled context-disambiguated native elicitation rather than isolated dictionary-word harvesting.
- **Empirical Saturation of Wikimedia Commons:** Masked-skeleton indexing of all `41,996` unique single-word Malayalam Commons forms (`65,672` category rows) yielded `64` raw nasal groups (`26` BASE + `32` queue + `6` non-shared-credit novel). Full `ml.wiktionary.org` wikitext verification promoted `2` new strict V1 Malayalam nasal pairs (`ഈനം / ഈണം`, `കൂന് / കൂണ്`), bringing Malayalam primary nasal V1 from `20` → **`22`**, and completed BASE `ML-N11` (`ആനി/ആണി`) and `ML-N13` (`വയനം/വയണം`) with same-credit BhagyaMohan audio.

## 3. Secondary `[l] / [ɭ] / [ɻ]` Expansion
Malayalam's secondary track expanded from `24` → **`40` V1** (+16 from the 211 queue), including **two newly acquired complete same-credit 3-way triplets**:
- `ആലി / ആളി / ആഴി` (raindrop / ruler / sea — BhagyaMohan, `GEM-A140/141/142`, all `clean` QC)
- `മുല / മുള / മുഴ` (breast / bamboo / lump — Vis M, `GEM-A143/144/145`, all `clean` QC)
Alongside BASE `ഒലിക്കുക / ഒളിക്കുക / ഒഴിക്കുക` (`ML-L01`), Svarachanam now has **three** complete same-credit Malayalam 3-way `[l]/[ɭ]/[ɻ]` audio triplets ready for blind human review.

# Svarachanam — Comprehensive Independent Research Continuation Report (SV-RD-GEMINI-03)

**Date:** 2026-12-12  
**Pinned Baseline:** `https://github.com/sinethnimsara26/Svarachanam` @ `research/gemini-handoff` (`1d56555c86835fcb295eef753672b715991af2c9`)  
**Completion Statuses:**
- `DOCUMENTARY_CONTINUATION_COMPLETE`: **true**
- `PORTABLE_CONTINUATION_READY`: **true**
- `PRODUCTION_DATA_READY`: **false** (`0` human-validated production-scored approvals; strictly preserved)

## 1. Executive Summary & Pinned Baseline Verification

This continuation builds directly on the immutable pinned baseline at `research/final-phonetic-audit-closeout/` without modifying production trainer code, contacting volunteers, or inventing human approvals. Independent script verification (`scripts/01_verify_baseline.py`) reproduced every baseline count exactly (`328` historical IDs → `264` original canonical → `269` corrected → `302` expanded; `119` V1 = `49` primary nasal + `70` secondary; `100` originals + `100` review derivatives; `64` groups; `54` edges; `211` queue leads with `6` screened and `205` pending) and passed the baseline's own `tests/test_closeout.py` (`4/4 OK`) on Linux.

Forensic verification of baseline `SHA256SUMS.txt` (302 entries) confirmed **200/200 binary audio files** match byte-for-byte with 100 distinct original SHA-256s and 100 distinct review SHA-256s. `70` text files differ solely due to Windows `CRLF` → Linux `LF` checkout normalization, while `6` text files (`AUDIO_FILE_REGISTRY.csv` and 5 PowerShell scripts under `scripts/`) exhibit post-manifest edits (local Windows path scrubbing prior to commit without regenerating `SHA256SUMS.txt`), recorded transparently in `BASELINE_VERIFICATION.json`. Raw historical Windows inputs (`work/input/`, `work/previous/`) are absent from Git as documented in `TRANSFER_EXCLUSIONS.md`.

## 2. Full Disposition of All 211 Corpus Follow-Up Queue Leads

All **211/211** baseline queue leads (`6` previously screened + `205` pending) were individually queried against live `en.wiktionary.org`, native Wiktionary revisions (`ml/mr/ta.wiktionary.org`), DSAL Molesworth (all 30 Marathi leads), and Wikimedia Commons API (`590` exact `page_ids`), leaving **0 unscreened leads**:

| Disposition | Count | Target Tier | Meaning |
|---|---:|---|---|
| `new_V1` | 21 | `V1` | Strict lexical & phonological gate passed across all members (en.wikt/DSAL/non-stub ml.wikt) |
| `new_V2` | 107 | `V2` | Attested in local lexicon/Wiktionary but requires native register/naturalness check |
| `familiarization_F` | 6 | `F` | Alphabet letter/chillu names (`ന/ണ`, `ല/ള/ഴ`, `ൽ/ൾ`, `न/ण`, `ल/ळ`, `നകാരം/ണകാരം`) |
| `excluded_X` | 8 | `X` | Proven orthographic variants/redirects (`അകാള=അകാല`, `ചീണം=ചീനം`, `ഉത്തരായനം->ഉത്തരായണം`, `ഗഗണം=ഗഗനം`, `പനായിത`, `പരാണസ`, `नेपाल/नेपाळ`) or non-minimal |
| `duplicate_linked` | 4 | linked | Exact duplicates of existing BASE 302 records |
| `unresolved_U` | 65 | `U` | Insufficient live lexical attestation or missing sense evidence |
| **Total** | **211** | — | **0 unscreened remaining** |

### Newly Promoted Strict V1 Leads (21 Sets)
| Lead ID | Lang | Track | Forms | Same-Credit Commons | Gloss Preview |
|---|---|---|---|---:|---|
| `LEAD-007` | mal | nasal | ഈനം / ഈണം | 2 | ശബ്ദം; പെൺമൃഗത്തിന്റെ യോനി / ശബ്ദം; സംഗീതത്തിലെ രാഗം; മധുരശബ്ദം |
| `LEAD-011` | mal | nasal | കൂന് / കൂണ് | 1 | hunchback, bend (മുതുകിലുള്ള വളവ്) / mushroom (കുമിൾ) |
| `LEAD-027` | mal | secondary | അമ്പലം / അമ്പഴം | 1 | temple / ()  (, syn. <ref></ref><ref></ref>) |
| `LEAD-030` | mal | secondary | ആലം / ആഴം | 1 | water / depth |
| `LEAD-031` | mal | secondary | ആലി / ആളി / ആഴി | 1 | raindrop, hailstone, wind / ruler / sea, ocean |
| `LEAD-039` | mal | secondary | ഉലുവ / ഉഴുവ | 1 | fenugreek / tiger |
| `LEAD-055` | mal | secondary | കലം / കളം | 1 | pot; vessel / threshing floor. |
| `LEAD-056` | mal | secondary | കളിക്കുക / കഴിക്കുക | 1 | to play / to eat, to consume, to drink |
| `LEAD-058` | mal | secondary | കാലൻ / കാളൻ | 2 | Yama, deity of death. / a curry made from curds |
| `LEAD-059` | mal | secondary | കുളമ്പ് / കുഴമ്പ് | 1 | hoof of an ungulate mammal / an ayurvedic liquid type of medicine |
| `LEAD-060` | mal | secondary | കൊല്ലുക / കൊള്ളുക | 1 | to kill / to fit something inside of |
| `LEAD-086` | mal | secondary | തലം / തളം | 1 | level / an open flat room |
| `LEAD-092` | mal | secondary | തുലയുക / തുഴയുക | 1 | to get lost / to row, paddle |
| `LEAD-094` | mal | secondary | തൊലി / തൊഴി | 1 | skin, the outer protective layer of the body of human or animal / hit |
| `LEAD-104` | mal | secondary | നാളി / നാഴി | 1 | duct; tube / a measure (of volume) |
| `LEAD-107` | mal | secondary | പുല്ല് / പുള്ള് | 1 | grass; short plants with long narrow leaves and hollow stems belonging to the family  |
| `LEAD-114` | mal | secondary | മുല / മുള / മുഴ | 1 | breast, tit / bamboo / protuberance |
| `LEAD-124` | mal | secondary | വലയം / വളയം | 1 | circle / ring |
| `LEAD-201` | tam | secondary | அகல் / அகழ் | 1 | to leave, vanish / to dig out, excavate |
| `LEAD-202` | tam | secondary | அலி / அளி | 1 | hermaphrodite / to give, provide |
| `LEAD-211` | tam | secondary | வால் / வாழ் | 1 | tail / to live, sustain life |

## 3. Before vs. After Counts by Language & Track

| Language | Track | Base Total | Merged Total | Base V1 | Merged V1 | Merged V1 w/ Complete Local Audio | Production Approved |
|---|---|---:|---:|---:|---:|---:|---:|
| Malayalam | primary_nasal | 58 | 80 | 20 | 22 | 17 | 0 |
| Malayalam | secondary_lateral_approximant | 32 | 136 | 24 | 40 | 16 | 0 |
| Kannada | primary_nasal | 40 | 40 | 11 | 11 | 1 | 0 |
| Kannada | secondary_lateral_approximant | 23 | 23 | 19 | 19 | 2 | 0 |
| Indian Tamil | primary_nasal | 44 | 44 | 10 | 10 | 3 | 0 |
| Indian Tamil | secondary_lateral_approximant | 30 | 34 | 23 | 26 | 7 | 0 |
| Marathi | primary_nasal | 29 | 30 | 7 | 7 | 2 | 0 |
| Marathi | secondary_lateral_approximant | 17 | 20 | 3 | 3 | 1 | 0 |
| Sri Lankan Tamil | primary_nasal | 28 | 28 | 1 | 1 | 0 | 0 |
| Sri Lankan Tamil | secondary_lateral_approximant | 1 | 1 | 1 | 1 | 0 | 0 |

**Merged Totals:** `436` canonical records (`222` primary nasal, `214` secondary), **`140` V1** (`51` primary nasal, `89` secondary), `224` V2, `21` F, `2` X, `49` U.

## 4. Beyond-Queue Saturation & Malayalam Findings

A Unicode-NFC + atomic-chillu masked-skeleton scan of the indexed Wikimedia Commons snapshot (**89,014** total title rows → **69,844** single-word recording-title rows → **55,490** unique single-word written forms: `41,996` Malayalam + `9,003` Marathi + `3,777` Tamil + `714` Kannada) showed diminishing returns for this automated route: 100% of Kannada/Tamil and >90% of Malayalam/Marathi skeleton matches in this snapshot were already captured in BASE + the 211 queue, with **0** additional qualifying shared-credit V1 nasal pairs identified via single-segment skeleton substitution. This reflects exhaustion of this specific algorithm and indexed snapshot—not proof that no other real-word pairs or recordings exist (orthographic homographs, variant spellings, non-indexed collections, and non-transparent contrasts remain outside single-substitution skeleton matching).

Malayalam's nasal scarcity is driven by two structural linguistic facts, not sampling failure:
1. **Orthographic opacity of dental `[n̪]` vs. alveolar `[n]`**: Both are written `ന`/`ന്ന`; academic sources (Khan 2021; Dart & Nihalani 1999; UCLA 1973; LMU Munich) confirm medial geminate contrast, but UCLA pseudo-triplets 8–10 (`p-` vs `k-`) and 13–15 (`-e` vs `-a`) carry non-target confounds, while true homographs (`എന്നാൽ`, `നിന്നാൽ`) require controlled elicitation.
2. **Low lexical functional load in isolated citation forms**: Even among 41,996 recorded Malayalam words, only 64 raw nasal skeleton pairs occur, and live `ml.wikt` wikitext inspection revealed many queue leads were Sanskritized orthographic variants or letter names. By contrast, Malayalam's secondary `[l]/[ɭ]/[ɻ]` track is extraordinarily rich, yielding two new complete same-credit 3-way triplets (`ആലി / ആളി / ആഴി` and `മുല / മുള / മുഴ`) alongside BASE `ഒലിക്കുക / ഒളിക്കുക / ഒഴിക്കുക`.

## 5. Native Audio Acquisition, Review Derivatives, QC & Confound Audit

- **Acquired:** **`53` NEW** open-license (CC0 / CC BY / CC BY-SA 4.0) Wikimedia Commons original recordings (`0` failed, 100% `source_sha1` verified against Commons metadata), expanding the library from `100` → **`153` distinct originals** (`153` unique original SHA-256s, `153` unique decoded PCM SHA-256s).
- **Review Derivatives:** `53` new conservative `16 kHz mono PCM16` constant-gain review WAVs (target `-18 dBFS` active RMS, peak-capped at `-1.5 dBFS`, no denoising or trimming) in `audio/review/`, bringing total review derivatives to **`153`**.
- **Completed V1 Audio Sets:** V1 records with complete local audio more than doubled from `21` → **`49`** (**`43`** same-credited-speaker sets), including completed BASE primary nasal pairs (`ML-N11` `ആനി/ആണി`, `ML-N13` `വയനം/വയണം`, `SV-NAS-124` `कोन/कोण`, `SV-NAS-036` `மனம்/மணம்`, `SV-NAS-005` `ஆனை/ஆணை`), newly promoted Malayalam primary nasal pairs (`ഈനം/ഈണം`, `കൂന്/കൂണ്`), Kannada same-credit `ಮಲೆ/ಮಳೆ`, and three complete 3-way secondary triplets (Indian Tamil `தலை/தளை/தழை`, Malayalam `ആലി/ആളി/ആഴി` and `മുല/മുള/മുഴ`).
- **Governance:** `confirmed_actual_voices = 0`, `confirmed_recording_sessions = 0`, `production_scored_approvals = 0`. Objective QC (`AUDIO_QC.csv`) and confound checks (`AUDIO_CONFOUND_AUDIT.csv`) flag loudness, duration, silence, and mixed-credit leaks; they do **not** certify native pronunciation.

## 6. Sri Lankan Tamil & Remaining Human Bottlenecks

The baseline downgrade of Sri Lankan Tamil nasal V1 from `14` → `1` reflects a genuine documentary bottleneck: general/Indian Tamil dictionaries and `Ta-`/Sriveenkat recordings cannot certify Jaffna, Batticaloa, or Colombo spoken realizations. Funetics J3 (`https://www.funetics.com/topic/j3`, live HTTP 200 verified) provides reference-only Jaffna examples (`மனம்/மணம்`, `நீலம்/நீளம்`), while University of Jaffna L2 research documents Sinhala learners merging Tamil `/ɳ, ɭ/` into `/n, l/`. Resolving the remaining Sri Lankan Tamil, Malayalam dental–alveolar homograph, and Marathi modern-register gaps requires targeted native human validation using the updated `volunteer/VALIDATION/` worksheets and blind review via `index.html` — **no volunteers were contacted and no production files were altered**.

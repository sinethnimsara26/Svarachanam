# Data Dictionary — Svarachanam Final Phonetic Audit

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

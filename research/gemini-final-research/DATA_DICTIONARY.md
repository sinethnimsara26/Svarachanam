# Data Dictionary (`research/gemini-final-research/`)

Preserves all BASE schema columns (`CANDIDATE_REGISTRY.csv`, `AUDIO_FILE_REGISTRY.csv`, `AUDIO_GROUPS.csv`, `AUDIO_PAIR_MATRIX.csv`) and adds sidecar ledgers:
- **`LEAD_DISPOSITION.csv`**: All 211 baseline queue leads (`lead_id`, `was_prior_six_screened`, `forms_nfc`, `disposition` ∈ `{new_V1, new_V2, familiarization_F, excluded_X, duplicate_linked, unresolved_U}`, `target_tier`, `rationale`).
- **`CANDIDATE_DELTA.csv`/`.json`**: Incremental merge log (`delta_id`, `operation` ∈ `{add, update, supersede, link}`, `base_commit`, `candidate_id`, `prior_value`, `new_value`, `provenance`).
- **`AUDIO_QC.csv`**: Uniform FFmpeg/NumPy signal metrics across all 153 originals (`duration_s`, `peak_dbfs`, `rms_dbfs`, `active_rms_dbfs`, `snr_est_db`, `dc_offset`, `clip_samples`, `lead_silence_s`, `trail_silence_s`, `decoded_pcm_sha256`, `flags`).
- **`AUDIO_CONFOUND_AUDIT.csv`**: Group-level confound deltas (`duration_span_s`, `active_rms_span_db`, `lead_silence_span_s`, `same_credited_speaker`, `confound_flags`).
- **Structured JSON-in-CSV Serialization:** Array-valued columns (`target_member_labels`, `lex_evidence_ids_per_member`, `phonology_evidence_ids`, `local_assets_per_member`, `words`, `asset_ids`, `credited_speakers`) are serialized as strict UTF-8 JSON strings inside CSV cells (`json.loads(...)` round-trips identically to `CANDIDATE_REGISTRY.json` and `CANDIDATE_DELTA.json`).
- **V2 Support Statuses:** In `CLAIM_EVIDENCE.csv`, `support_status = "page_present_unverified_modern_sense"` distinguishes V2 leads backed by a native Wiktionary page + inherited `base_dict_locator`/`base_ekkurup_only` pointer from fully corroborated V1 `"entry"` rows.
- **Tiers:** `V1` (documentary supported, ready to seek native validation — NOT human-approved), `V2` (exploratory/conditional), `F` (familiarization/near-minimal/letter-name), `X` (excluded with evidence), `U` (unresolved).

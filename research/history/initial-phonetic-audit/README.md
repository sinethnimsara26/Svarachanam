# Svarachanam — Final Evidence-Led Phonetic Audit Package

**Audit Date:** 2026-12-12  
**Documentary Audit Status:** `COMPLETE_DOCUMENTARY_AUDIT`  
**Production Scored-Data Status:** `PRODUCTION_DATA_READY = false` (0 items cleared for scored training; native speaker validation & blind perceptual audio QC pending)

## Quick Navigation
- **Start here:** `EXECUTIVE_DECISION.md` and `FINAL_REPORT.md`
- **Offline Interactive Audit Dashboard:** Open `index.html` directly in any modern browser (zero external JS/CDN/fonts; includes playable local CC0/CC BY-SA audio clips and blind preview mode).
- **Canonical Data:** `CANDIDATE_REGISTRY.csv`, `CANDIDATE_REGISTRY.json`, `ORIGINAL_ID_CROSSWALK.csv` (328/328 original IDs mapped to 264 canonical entries).
- **Split Queues:** `NASAL_VALIDATION_V1.csv` (71 V1), `NASAL_EXPLORATORY_V2.csv` (49 V2), `SECONDARY_LATERALS_AND_TRIPLETS.csv` (88 sets including 7 triplets), `EXCLUDED_AND_UNRESOLVED.csv`.
- **Audio & QC:** `AUDIO_FILE_REGISTRY.csv` (66 downloaded & decoded files), `AUDIO_PAIR_MATRIX.csv` (37 open-license same-contributor pairs), `AUDIO_QC.csv`, `AUDIO_RIGHTS_AND_ATTRIBUTION.md`.
- **Discrepancy & Science:** `DISCREPANCY_DOCKET.md` (D01–D08), `SCIENTIFIC_EVIDENCE.md`, `DATA_DICTIONARY.md`, `OPEN_QUESTIONS.md`.
- **Volunteer Ready-to-Share Sheets:** `volunteer/VALIDATION/` (send these first!), `volunteer/PENDING_VALIDATION/` (do NOT record until validated), `volunteer/APPROVED/` (intentionally empty until sign-off).
- **Reproducibility:** Run `python3 tests/test_audit_package.py` to verify schemas, 1-to-1 crosswalk integrity, counts, audio SHA-1/SHA-256 hashes, and gating rules.

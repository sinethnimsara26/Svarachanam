# Resumable Audit Checkpoint

- **Timestamp (UTC):** 2026-12-12T13:25:49.706428+00:00
- **Completion State:** `COMPLETE_DOCUMENTARY_AUDIT`
- **Production Data State:** `PRODUCTION_DATA_READY = false`
- **Completed Stages:** Stage 0 (Manifest & Crosswalk), Stage 1 (Disputes & Primary Phonology), Stage 2 (Full 176 Primary Nasal Union Audit), Stage 3 (199 Commons Audio Discovery + 66/66 Open-License Download, Decode & Technical QC), Stage 4 (Full 88 Secondary Lateral/Approximant Audit & 7 Triplets), Stage 5 (Volunteer Packages, Reports, Offline Dashboard, Verification Suite).
- **How to Resume (Without Repeating Work):**
  1. When volunteers return completed sheets from `volunteer/VALIDATION/`, update `native_status` and `dialect_evidence` in `CANDIDATE_REGISTRY.json` (or an overlay CSV) and re-run `scripts/08_build_volunteer_packages.py` to promote confirmed items into `volunteer/APPROVED/`.
  2. When native listeners complete blind perceptual QC on `audio/AUD-001`..`AUD-066`, update `linguistic_audio_qc_status` in `AUDIO_FILE_REGISTRY.csv` and `production_scored_ready` in `AUDIO_PAIR_MATRIX.csv`.
  3. Re-run `python3 tests/test_audit_package.py` and regenerate `SHA256SUMS.txt`.

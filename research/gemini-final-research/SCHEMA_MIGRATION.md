# Schema Migration Notes (BASE `1d56555c86` → Gemini Continuation)

- **Backward Compatibility:** `CANDIDATE_REGISTRY.csv` and `AUDIO_FILE_REGISTRY.csv` preserve 100% of BASE column names and row IDs (`SV-NAS-*`, `SV-SEC-*`, `ML-*`, `IN-*`, `AUD-*`, `WC-*`).
- **New Deterministic ID Namespaces (Zero Recycling):**
  - Candidates: `GEM-N001..` (primary nasal), `GEM-S001..` (secondary), `GEM-F001..` (familiarization).
  - Audio Assets: `GEM-A101..GEM-A153`.
  - Audio Groups / Edges: `GEM-GRP-*`, `GEM-EDGE-*`.
  - Queue Leads / Deltas / Evidence: `LEAD-001..LEAD-211`, `DEL-*`, `GEM-EV-*`.
- **Parity Guarantee:** `CANDIDATE_REGISTRY.csv` and `CANDIDATE_REGISTRY.json` are generated in a single pass with identical row counts (`436`), UTF-8 NFC native scripts, and JSON-encoded array fields.

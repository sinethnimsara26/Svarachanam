# Transfer Exclusions & Privacy/Size Audit

To keep Git deltas and downloadable packages lawful, portable, and privacy-safe, the following categories are **excluded**:
1. **Upstream Private Windows Archives:** `work/input/`, `work/nested/`, `work/previous/`, raw Kaikki/Datuk dumps, and private local diagnostics excluded from pinned commit `1d56555c86835fcb295eef753672b715991af2c9`.
2. **Restricted / Reference-Only Media:** Funetics J3 MP3s, UCLA Phonetics Archive WAVs, LMU Munich demo WAVs, and raw DSAL Molesworth dictionary scrapes.
3. **Bulk Multi-GB Corpora:** OpenSLR 63/64/65 full tarballs (sentence-level connected speech; referenced via BASE `indexes/slr_hits.csv` only).
4. **Personal Data & Credentials:** Zero volunteer contact details, zero outreach correspondence, zero API tokens or GitHub credentials.
5. **Delta Deduplication:** `Svarachanam_Gemini_Research_Delta.zip` excludes the `100` unchanged BASE original audio files and `100` unchanged BASE review derivatives (reusing them from `research/final-phonetic-audit-closeout/`), whereas `Svarachanam_Gemini_Final_Research.zip` bundles BASE + NEW audio once for fully offline playback.

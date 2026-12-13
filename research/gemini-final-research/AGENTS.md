# Agent Handoff Instructions (`research/gemini-final-research/`)

This directory is a self-contained, OS-independent continuation of pinned commit `1d56555c86835fcb295eef753672b715991af2c9` (`research/final-phonetic-audit-closeout/`).
- **Never** modify `research/final-phonetic-audit-closeout/` or production trainer code/assets.
- **Never** set `production_scored_ready = true` without recorded human blind-listening, native dialect validation, and rights/consent approval.
- **Reproduce & Verify:** Run `python3 tests/test_gemini_research.py` from this directory (Linux or Windows, Python 3.10+, FFmpeg/ffprobe, NumPy).
- **Resume Work:** Read `CHECKPOINT.md`, `OPEN_TASKS.csv`, and `EXECUTIVE_DECISION.md` first — no prior chat history is required.

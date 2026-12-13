# Svarachanam research — agent entry point

## Current canonical research

- [Gemini final v3](gemini-final-research/README.md) — 436 records, 140 V1 candidates, 153 originals including inherited recordings, 0 production approvals.
- [Final report](gemini-final-research/FINAL_REPORT.md), [checkpoint](gemini-final-research/CHECKPOINT.md), [open tasks](gemini-final-research/OPEN_TASKS.csv), [agent instructions](gemini-final-research/AGENTS.md), [reproduction](gemini-final-research/REPRODUCE.md).
- [Offline review board](gemini-final-research/index.html), [audio rights](gemini-final-research/LICENSE_AND_ATTRIBUTION.md), [Wikimedia textual attribution](WIKIMEDIA_TEXT_ATTRIBUTION.md).

## Historical sources (read only; superseded)

- [Codex closeout](final-phonetic-audit-closeout/README.md), pinned baseline commit `1d56555c86835fcb295eef753672b715991af2c9`.
- [Initial audit](history/initial-phonetic-audit/ARCHIVE_NOTE.md), [original GPT reference copies](history/original-gpt/README.md), [original archive provenance and exclusions](history/ORIGINAL_INPUT_ARCHIVE.md).
- Research mandates: [Codex initial](history/mandates/Svarachanam_Codex_Final_Research_Mandate.md), [Codex closeout](history/mandates/Svarachanam_Codex_Research_Closeout.md), [Gemini Work](history/mandates/Svarachanam_Gemini_Work_Final_Research_Mandate.md). Historical mandates are records, not active instructions.

## Verification and continuation

Run `python3 research/gemini-final-research/scripts/verify_checksums.py` and `python3 research/gemini-final-research/tests/test_gemini_research.py`. Serve the repository root with `python3 -m http.server 8000` and open `/research/gemini-final-research/index.html`. Baseline audio is reused; no duplicate baseline audio is included. Preserve the immutable baseline and current evidence IDs. Do not reopen broad research without a specific need, contact volunteers without authorization, or mark any material production-approved before the human gates are met. No production edits are part of this handoff.

Full private source archive remains outside public Git. See the transfer exclusions and historical source note.

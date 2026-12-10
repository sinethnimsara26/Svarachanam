# Prompt #6 — Svarachanam — Phase 01A: Audio Pipeline and Native Tamil Pilot Dataset

Historical archive — condensed reconstruction of original long prompt. Agent: Codex. Completed in PR #2 and incorporated into integration PR #3. Do not rerun.

Repository: https://github.com/sinethnimsara26/Svarachanam
Expected starting commit: ea84b74cc4ea4ef1febc268595ab38529a46827b or verified descendant.
Branch: phase-01a/audio-pipeline-pilot

## Execution rules
Minimize credit use; follow AGENTS.md pre-work checks and read state, requirements, decisions, handoff, known issues and feedback. Infrastructure/rename completed; Gemini/runner deferred. No redesign, force-push, history rewrite or direct main merge. Execute, not just plan.

## Task 1 — Baseline
Inspect audio-processing script, schemas/manifests/tests. Run existing schema and test suite once, reuse dependencies, smallest supported installation or bootstrap only as needed. No unrelated packages/Playwright/SoX/frameworks. Separate baseline failures from regressions.

## Task 2 — Audio pipeline
Improve scripts/process_audio.py: supported integer and float formats, SoundFile/FFmpeg decoding, reject empty/corrupt/non-finite/silent inputs, peak/RMS, documented conservative speech-active RMS normalization for short clips with configurable gain/peak protection and report if peak ceiling limits target. Preserve originals/attribution, original and processed checksums, deterministic output and strict JSON reports. No destructive denoise/EQ/time-stretch/compression/aggressive silence trimming or loss of phonetic cues. Retain explicit legacy peak-only mode if needed; verify அரசு sample. Tests for silent/empty/corrupt/int/float, peak ceiling, loudness, no clipping, original preservation, strict JSON. Synthetic signals for technical tests only.

## Task 3 — Tamil pilot
Search Commons/Lingua Libre first:
- பனி / பணி and மனம் / மணம் (nasals).
- பல்லி / பள்ளி and நீலம் / நீளம் (laterals).
- Fallback வலி / வளி, வால் / வாள், தனி / தணி.
Sriveenkat is a lead, not proof. Verify real source metadata. Prefer matched same-contributor pairs and additional speakers if available. Target 8–16 recordings; cap at 16 clips and 15 MiB audio downloads. No full OpenSLR corpora or repeated retries/broad research. Accept smaller honest set.
Per clip stable ID, spelling, transliteration, target category/context, source URL/title, contributor, exact license/credit, original/processed checksums, measurements, processing history and label verification status. Only licenses permitting redistribution/adaptation; CC BY-SA obligations. No inferred demographics, fake labels or native listening claims; expected-from-transcription differs from human verification; uncertain out of scored modes.

## Task 4 — Acquisition
Targeted reusable script accepts curated inventory, resolves/verifies metadata, downloads, verifies available checksums, caches unchanged files, clearly fails on unavailable source, outputs machine-readable metadata and processes audio. Reuse existing libraries. If network blocked, implement/test with local fixtures, give Windows reproducible acquisition command, mark live acquisition blocked; never fabricate.

## Task 5 — Integrate
Small Tamil pilot with existing manifest architecture, minimal backward-compatible provenance/speaker/label-status extensions. Preserve sample pack. Register actual usable pack and verify referenced audio exists/decodes. No full schema redesign, quiz, adaptive/PWA or major UI changes; budgeted Git assets, no LFS/paid storage.

## Task 6 — Tests and handoff
Schema, existing regressions, new audio pipeline tests, pilot schema, checksum, attribution, missing assets, browser when supported. Record actual passed/failed/blocked/not run. Update CURRENT_STATE, HANDOFF, CHANGELOG, TEST_RESULTS, DATASET_STATUS and relevant KNOWN_ISSUES; record credit efficiency and Codex priority; preserve IDs. Commit/push branch, open PR if possible, no merge. If unavailable give SHA/handoff.

## Success
Foundation intact; specified audio cases handled and tests pass; reusable acquisition mechanism; verified provenance/license and no missing/fake assets; accurate documentation and reviewable commit. If live acquisition blocked, explicitly leave those criteria pending. Final concise branch/SHA, PR, changes, real counts/contributors, tests, blockers, exact next task.

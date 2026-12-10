# Prompt #8 — Svarachanam — Goal: Phase 01A Integration and Verified Closeout

Historical archive — original prompt text. Completed in integration PR #3.

Repository: https://github.com/sinethnimsara26/Svarachanam

## OBJECTIVE

Integrate the completed Phase 01A audio pipeline and Tamil pilot dataset with the new Rust-first, low-vision/TV accessibility and engineering documentation standards.

Produce one tested, reviewable integration branch and pull request.

This is a finite goal. Do not poll indefinitely or request another development assignment after completion.

## INPUT CHECKPOINTS

- Main baseline: `ea84b74cc4ea4ef1febc268595ab38529a46827b`
- PR #1, engineering standards: `83a5b35eee924f2120814aa69d0472798a636ba6`
- PR #2, Phase 01A: `9dcbee99d57468b1e3ef7fb91e8ece48071d88ea`

Fetch current remote state once. Verify these checkpoints or inspect any newer descendants. Preserve unrelated local changes.

## STRICT RESOURCE RULES

- Minimize credit consumption.
- Reuse the existing environment, dependencies and cached audio.
- Do not repeat previous audio acquisition or broad research.
- Do not install unrelated software.
- Do not rebuild the application from scratch.
- Do not begin Rust migration, dataset expansion or UI redesign during this goal.
- Do not perform repeated status polling.

## TASK 1 — Integrate both development branches

Create or resume:

`integration/phase-01a-closeout`

Use the Phase 01A implementation as the working foundation and integrate the engineering standards from PR #1.

Preserve both histories through normal Git operations.

Do not force-push, rewrite shared history, delete branches or merge into main.

Preserve all six pilot recordings, their original and processed files, manifests, checksums, attribution, acquisition scripts and working tests.

Preserve all new engineering policy documents.

## TASK 2 — Reconcile documentation identifiers

Use these canonical IDs:

- ADR-008: Prioritize Codex and conserve credits.
- ADR-009: Rust-first production core.
- ADR-010: Low-vision and TV-first UI.
- ADR-011: Mandatory development-turn evidence and registers.

Feedback IDs:

- FB-005: Credit efficiency.
- FB-006: Rust-first backend.
- FB-007: Low-vision and TV-focused UI.
- FB-008: Strict documentation and engineering records.

Keep REQ-011, REQ-012 and REQ-013 unchanged.

Preserve the original contents of all decisions and feedback entries.

Update every affected cross-reference consistently. Avoid sequential substitutions that accidentally renumber an already-renumbered ID.

Verify there are no duplicate canonical IDs or broken references.

Document the reconciliation and its reason.

## TASK 3 — Apply the engineering contract

Read and enforce:

- AGENTS.md
- docs/ENGINEERING_CONTRACT.md
- docs/RUST_PURITY.md
- docs/UI_DESIGN_STANDARD.md

Complete the six mandatory per-development-turn records and audit all other relevant registers.

Record the existing Python audio pipeline as transitional Rust migration debt, not as the final production architecture.

Do not rewrite working Python or JavaScript during this integration goal.

Record Phase 01A's actual dataset:

- Six genuine Tamil recordings.
- One contributor.
- Two complete minimal pairs.
- Two unmatched recordings.
- Human auditory verification pending.
- No claims of speaker-independent evaluation or phonetic mastery.

Correct any contradictory or stale current-state and handoff statements.

## TASK 4 — Verify the integrated checkpoint

Run the existing schema validation and regression suite:

`npm run validate:schemas`

`uv run --frozen pytest --tb=short`

Reuse installed dependencies.

Also verify:

- Both original branch checkpoints are incorporated.
- All required engineering documents exist.
- No unresolved Git conflict markers remain.
- Canonical documentation IDs are unique.
- All pilot audio files and checksums remain valid.
- No unrelated files, caches or credentials are committed.

If a regression is introduced by integration, fix it within scope and rerun the relevant tests.

Do not attempt unrelated dependency upgrades.

Clearly distinguish passed, failed, blocked and unexecuted tests.

## TASK 5 — Commit and publish

Update the required documentation and commit the integrated checkpoint.

Push the integration branch.

Open one pull request against main, or update an existing integration PR if one already exists.

Do not merge or close PR #1 or PR #2. The integration PR must reference both.

Verify the remote commit and PR exist.

## SUCCESS CONDITIONS

This goal is complete when:

1. Both development branches are incorporated into one integration checkpoint.
2. All intended code, audio and policy documents are preserved.
3. Documentation ID conflicts are resolved.
4. Relevant tests pass, or genuine blockers are explicitly documented.
5. All mandatory closeout records are updated.
6. The committed integration branch is pushed and a reviewable PR exists.

## TERMINATION RULE

Once the success conditions are satisfied, STOP.

If an external blocker prevents completion, make at most two reasonable targeted recovery attempts, preserve the strongest valid checkpoint, report the blocker and STOP.

Do not repeatedly check for new assignments. Do not automatically begin another development phase.

Return a concise final report containing:

- Branch and commit SHA.
- Pull request link.
- Integration status.
- Actual test counts and results.
- Documentation reconciliation status.
- Remaining blockers.
- Recommended next bounded development goal.

Execute this goal now.

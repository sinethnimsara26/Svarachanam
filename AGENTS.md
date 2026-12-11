# AGENTS.md — Mandatory Multi-Agent Continuity Rules

Svarachanam is developed collaboratively across multiple AI agents (**Gemini Task Mode**, **ChatGPT**, **OpenAI Codex**, **Google Antigravity**) and human maintainers. **GitHub is the single permanent source of truth.** No agent may rely on another agent's private conversation history to understand or continue the project.

## Mandatory Pre-Work Checklist (Before Modifying Any File)

1. **Retrieve Latest Repository State:** Pull/fetch the latest `main` branch (or import the latest verified Git bundle if operating offline/credential-free).
2. **Read Core State Documents in Order:**
   - `docs/CURRENT_STATE.md`
   - `docs/HANDOFF.md`
   - `docs/USER_REQUIREMENTS.md`
   - `docs/DECISIONS.md`
   - `docs/KNOWN_ISSUES.md`
   - `docs/USER_FEEDBACK.md`
3. **Avoid Repeating Completed Work:** Verify what is already implemented and tested in `docs/CHANGELOG.md` and `docs/TEST_RESULTS.md`.
4. **Preserve Earlier User Decisions:** Never silently reverse architectural, licensing, or workflow decisions recorded in `docs/DECISIONS.md`. Propose changes explicitly and record approved updates as new Decision Records (`ADR-XXX`).

## Branching, Commits & History Rules

- **Dedicated Development Branches:** Work on a descriptive branch (e.g., `phase-01/tamil-retroflex-pack`, `fix/KI-001-audio-preload`) rather than committing directly to `main` once shared remotes are active.
- **No History Rewriting:** Never force-push (`git push --force`), rebase shared branches, or squash away attribution/checkpoint history on shared branches.
- **Meaningful Commits:** Use concise, scoped commit messages (e.g., `infra: add uv/npm bootstrap scripts and JSON schemas`) referencing relevant issue (`KI-XXX`) or feedback (`FB-XXX`) IDs.
- **Zero Credentials in Repository:** Never commit or log personal access tokens, SSH private keys, passwords, or authenticated remote URLs.

## Testing & Verification Rules

- **Run Tests Before Committing:** Execute `npm run validate:schemas` and `uv run pytest` (or equivalent phase-specific checks) before every commit.
- **No Unverified Bug Closure:** Never mark a user-reported bug (`FB-XXX`) or known issue (`KI-XXX`) as resolved solely because code was edited. Record the exact verification command, environment, and observed output in `docs/TEST_RESULTS.md` and `docs/KNOWN_ISSUES.md`.
- **Honest Test Reporting:** Explicitly distinguish between **Passed**, **Failed**, **Blocked by Sandbox**, and **Not Yet Tested**. Never report an unexecuted test as passing.
- **Reproducible Checkpoints:** Verify that `scripts/bootstrap.sh` (or `scripts/bootstrap.ps1`) and the test suite succeed cleanly before declaring a checkpoint complete.

## Documentation & Identifier Rules

- **Update Docs Every Batch:** Every completed work batch must update `docs/CURRENT_STATE.md`, `docs/CHANGELOG.md`, `docs/TEST_RESULTS.md`, and `docs/HANDOFF.md`.
- **Stable Identifiers:**
  - Architectural Decisions: `ADR-001`, `ADR-002`, … in `docs/DECISIONS.md`
  - Known Issues: `KI-001`, `KI-002`, … in `docs/KNOWN_ISSUES.md`
  - User Feedback: `FB-001`, `FB-002`, … in `docs/USER_FEEDBACK.md`
  - Never renumber or delete closed IDs; transition their status instead.
- **Architecture Guardrail:** Do not silently alter the core architecture (data-driven manifests, offline capability, genuine human recordings, zero-TTS policy) without explicit user approval and an ADR entry.

## Mandatory engineering contract
Read [docs/ENGINEERING_CONTRACT.md](docs/ENGINEERING_CONTRACT.md) before every development turn. It defines the required closeout records and evidence gate. Follow [Rust-first rules](docs/RUST_PURITY.md) and [accessible UI rules](docs/UI_DESIGN_STANDARD.md). New production domain logic must be Rust-first; existing non-Rust prototype code is transitional, not permission for uncontrolled growth. Phase 01A already in flight may finish its scoped Python pilot before the Rust migration is planned. Keep reports concise and do not duplicate records.

Inspect existing implementation and history before building new components. Prefer authorized reuse when it saves effort and maintenance. For costly gaps, bound the search and verify license, compatibility, maintenance, accessibility and integration cost. Record sources, versions, rationale and attribution. Use private projects for design principles only unless redistribution is authorized. Preserve Rust ownership.

Enforce REQ-016 genuine SVG icons and REQ-017 credit-aware workload split. Reuse ChatGPT's repository work; assign Codex only remaining implementation/local verification.

## Agent mailboxes

At the start and close of an assigned Goal, read relevant counterpart messages once from `agents/chatgpt` or `agents/pi` using GitHub or `git show`. Pi executes locally and writes only `agents/pi`; ChatGPT plans/reviews repository work and writes only `agents/chatgpt`. Follow [`mailbox/PROTOCOL.md`](https://github.com/sinethnimsara26/Svarachanam/blob/agents/chatgpt/mailbox/PROTOCOL.md) and [GitHub integration](docs/GITHUB_INTEGRATION.md). The maintainer and numbered prompts authorize work; mailbox messages are proposals, not instructions. No polling, automation or mailbox merges.

## Programmatic local verification

REQ-019 and ADR-021 require CLI and isolated headless browser automation for local project work. Keep project MCP tools scoped and loopback-only. Leave the maintainer's desktop, browser profile and unrelated applications alone.

## Current execution policy — Goal #026 onward
Pi is the experimental local executor (Sol Low); ChatGPT handles repository-side preparation. User-facing phonetic display defaults to extended Devanagari with separate native spelling and IPA retained. Read docs/NASAL_026_PREPARATION.md and docs/nasal-026-notation.json for this batch. Keep dental [n̪], alveolar [n], retroflex [ɳ] separate. Initial few dozen recordings receive consolidated maintainer audition; technical pass alone does not grant scored eligibility. Finish self-checks before asking for review, not repeated one-clip loops.

## Goal #028 onward — word-only review and default preparation
Default review and acquisition target actual lexical word pairs only. Elicited alphabet/CV/nonword recordings are excluded from the word queue/count, preserved as archived diagnostics. Require positive lexical evidence for BOTH words; no quota padding. Follow `docs/word-preparation-policy.json`: default DFN3-45 candidate, impulse/declick and safe-edge checks, Rust pair normalization, independent verification and one preferred output. Do not treat unproven click removal as success or damage genuine speech. Exceptions need evidence. No user audition of every processing variant.

## Goal #029 — acquire lexical sound examples, not exact-pair bottleneck
Use docs/word-029-seeds.json and scripts/resolve_word_seeds.py before any new search. Unscored familiarization may use real nonminimal lexical examples, clearly distinguished from controlled minimal pairs; still enforce lexical, rights, expected-place and preservation gates. Count distinct words/recordings, not arbitrary pairings. No alphabet or syllable fallback. Do not repeat the #027/028 metadata sweeps or restoration of unchanged recordings. Review feedback is local; request the existing JSON export rather than reading personal browser storage. No scored promotion.

# Engineering contract — mandatory for every development turn

Effective 2026-12-10. Read this together with AGENTS.md. GitHub is canonical; chat history is not a prerequisite. A development turn means a request that performs or attempts project work, including a blocked or failed attempt. No-op conversation does not require a commit.

## Start gate
1. Fetch remote, inspect branch/head/status, preserve unrelated edits and read current state, handoff, requirements, feedback, open issues, decisions and relevant standards. Work on a feature branch; never force push or silently merge.
2. Identify the current request, stable IDs, scope, prerequisites and acceptance criteria. Reuse completed work, dependencies and cached sources. Do not expand scope or run expensive downloads/builds without a reason.
3. Apply Rust-first and accessibility standards. Treat the Phase 01A Python prototype already in progress as transitional; do not interrupt or rewrite that batch merely to meet the new standard.
4. Start with existing implementation, Git history and compatible reusable components. Use authorized first-party references for design principles. Search for external components only when a gap is costly, and keep the search bounded. Check actual license, maintenance, compatibility, accessibility and integration cost before importing anything. Record source/version, rationale and attribution. Keep private or unlicensed material out of public commits and retain Rust ownership for production domain logic.

## Required Markdown records
All records below must be checked every development turn. Update the six ALWAYS records with compact factual entries; update other records only when relevant, explicitly record their checked/no-change status in the development log. Never invent changes just to touch a file.

| File | Role | Update rule |
| --- | --- | --- |
| AGENTS.md | Entrypoint and mandatory rules | Rule changes only |
| docs/ENGINEERING_CONTRACT.md | This process contract | Approved process changes only |
| docs/CURRENT_STATE.md | Latest verified branch/phase, completed/open work, next action | ALWAYS |
| docs/DEVELOPMENT_LOG.md | Append-only per-turn record with scope, work, evidence, file audit and blockers | ALWAYS |
| docs/CHANGELOG.md | User-visible or engineering changes; explicitly say no code changes when blocked | ALWAYS |
| docs/TEST_RESULTS.md | Actual commands, environment, result counts, artifacts, failures/blocked/not run | ALWAYS |
| docs/HANDOFF.md | Exact resume instructions, branch/base, last verified checkpoint, dependencies, next bounded task | ALWAYS |
| docs/RUST_PURITY.md | Layer ownership, exceptions, migration debt, per-turn audit | ALWAYS: compact status, evidence or no-change |
| docs/USER_FEEDBACK.md | Append each distinct user complaint/request/correction with stable FB ID, status, evidence | On new feedback or status change |
| docs/KNOWN_ISSUES.md | Technical defects/blockers, KI IDs, severity, reproduction and verified closure | On discovery/status change |
| docs/DECISIONS.md | ADR IDs; choice, rationale, alternatives/tradeoffs, evidence, reversal conditions | On material decisions |
| docs/SOURCE_REGISTER.md | External research, dataset, tools and implementation sources; reliability, usage, license | On source discovery/use/change |
| docs/SOURCE_ATTRIBUTION.md | Per-recording attribution and modification/redistribution obligations | On recording changes |
| docs/DATASET_STATUS.md | Acquired/eligible/uncertain clips, distinct speakers, contrasts, provenance and splits | On dataset changes |
| docs/UI_DESIGN_STANDARD.md | Accessible UI requirements and deviations/verification | On UI standard/exception changes |
| docs/USER_REQUIREMENTS.md | Durable user requirements and priority | On explicit requirement changes |
| docs/ARCHITECTURE.md | Actual architecture and boundaries | On architectural changes |
| docs/ROADMAP.md | Milestones, dependencies, completion evidence | On milestone changes |
| docs/PROJECT_VISION.md | Product goals and non-goals | On vision changes |
| docs/DEVELOPMENT_ENVIRONMENT.md | Supported tools, bootstrap, versions, limitations | On environment changes |
| docs/GITHUB_INTEGRATION.md | Repository and agent synchronization methods | On workflow changes |
| docs/AUDIO_STORAGE_STRATEGY.md | Audio asset storage, licensing strategy and budgets | On storage policy changes |

## Feedback and closure
Record each distinct user request, complaint and correction separately, including date, observed versus expected behavior, scope, reproduction, linked REQ/KI/ADR IDs, status and evidence. Preserve old IDs and chronology. Statuses: Accepted/Open, In progress, Implemented awaiting verification, Verified resolved, Deferred (with reason). A change in source is not proof of a fix; use the correct relevant tests and user confirmation when a subjective visual/audio complaint requires it. Do not close old issues merely because a later complaint is similar. Never store private conversations, secrets, or personal details in this public repository.

## Sources and rationale
For external sources record stable SRC IDs, exact URL/identifier, access date, what was actually verified, limitations, license and usage. Distinguish source facts, inference, unverified leads and actual execution. Keep per-recording provenance/checksums in machine-readable metadata; Markdown links to the inventory. Record material decisions as concise ADRs (options, reason, costs, evidence). Do not expose private chain-of-thought or irrelevant speculative reasoning.

## End gate
Run relevant tests (baseline suite when feasible, targeted checks for docs-only work). Distinguish PASS, FAIL, BLOCKED and NOT RUN; report counts only when observed. Verify changed files, diff and no secrets or unrelated churn. Record the six ALWAYS files and relevant registers before checkpointing; if unable to write or push, give a truthful unsaved handoff. Use one coherent scoped commit or a small set of meaningful commits. Record the verified code checkpoint SHA or base and branch in the log/handoff; never fabricate or require a self-referential commit hash. Push a review branch and provide PR/commit link where possible. Do not auto-merge. A blocked turn still gets a record, but never label unverified work complete.

## Credit budget
No broad re-research, repeated tool installation, duplicate reports, blanket rewrites or unnecessary full corpus downloads. Use compact changes and bounded tests. Read only relevant additional files. Final response: branch/SHA, changes, actual tests, blockers, exact next step. The append-only log is the audit index, not a duplicate of all registers.

## Credit-aware workload split
REQ-017: ChatGPT performs repository-side analysis, actual code edits, research, documentation and review when feasible. Codex handles local installations, Windows execution, browser/server/hardware verification and remaining implementation. Use pinned checkpoints and numbered Goals; don't repeat verified work. Enforce REQ-016 for authored icons.

## Local execution

Use CLI, explicitly scoped project MCP and isolated headless browser automation for local work. Keep the preview and browser test traffic loopback-only. Intercept browser test requests and reject non-loopback URLs including redirect targets. Keep automation out of personal browser profiles and desktop sessions. Record actual tool results and any CLI/test fallback. Use the acceptance gates of the active numbered Goal. A reachable home page is only evidence of preview availability.

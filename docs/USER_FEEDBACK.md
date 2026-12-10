# User Feedback Log

Maintain stable `FB-XXX` identifiers. Never mark a feedback item resolved without recording verification evidence in `docs/TEST_RESULTS.md`.

| ID | Date | Status | Feedback / Directive | Action Taken & Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **FB-001** | 2026-12-09 | Implemented & Verified | Adopt multi-agent workflow (Gemini Task Mode, ChatGPT, OpenAI Codex, Google Antigravity) with GitHub as permanent source of truth. | Created `AGENTS.md`, `CONTRIBUTING.md`, full `docs/` state structure, and `docs/GITHUB_INTEGRATION.md`. |
| **FB-002** | 2026-12-09 | Implemented & Verified | Keep reusable dev tools separate from project dependencies and provide reproducible Linux + Windows bootstrap scripts. | Installed reusable tools under `$HOME/.local/`; created `scripts/bootstrap.sh`, `scripts/bootstrap.ps1`, `scripts/check-environment.py`, `uv.lock`, `package-lock.json`. |
| **FB-003** | 2026-12-09 | Implemented & Verified | Establish a credential-free Git bundle fallback and document free-tier audio storage before Phase 01 dataset acquisition. | Verified Git bundle round-trip and documented Windows PowerShell import/push steps and storage tiers. |

| **FB-004** | 2026-12-09 | Accepted | Rename PhonoLab to Svarachanam, develop publicly, and proceed step by step. Minimize repeated manual handoffs; consider the previous Windows runner workflow when useful. | Public repository created and initial history published; current project identifiers renamed. Gemini write path and Windows runner status remain pending. |
| **FB-005** | 2026-12-10 | Accepted | Prioritize Codex while its allowance is available. Minimize tokens, repeated investigation, dependency installation, file churn, and reporting. | Recorded as ADR-008 and applied to the bounded Phase 01A pilot. |
| **FB-006** | 2026-12-10 | Accepted | Make the production backend Rust-first; maintain a Rust purity audit. | Policy defined; implementation/migration not yet verified. See REQ-011, ADR-009, RUST_PURITY.md. |
| **FB-007** | 2026-12-10 | Accepted | Make UI low-vision and TV-focused, following established language-reader design principles. | Standard defined; UI implementation and distance usability not yet verified. See REQ-012, ADR-010. |
| **FB-008** | 2026-12-10 | Accepted | Maintain strict per-turn complaint, development, source, reasoning, testing and handoff records; minimize credit usage. | Contract and registers defined; future compliance to be verified. See REQ-013, ADR-011. |

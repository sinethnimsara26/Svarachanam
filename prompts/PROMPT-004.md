# Prompt #4 — PhonoLab — Phase 00B: Shared Development Infrastructure and GitHub Integration

Historical archive — condensed reconstruction of the original long prompt. Agent: Gemini Task Mode. Completed infrastructure phase; do not rerun.

## Mission
GitHub is the permanent source of truth for Gemini Task Mode, ChatGPT, Codex and Antigravity. Recover Phase 00A, test actual workspace/tool persistence and disk/RAM, identify reusable tool locations, create dedicated phonolab workspace without touching other projects. Reuse successful probe components.

## Toolchain
Inspect before installing; use trusted upstream, unprivileged local/project installs, no blind scripts, unnecessary system changes, root assumptions or sandbox bypass. High priority Git, gh, supported Node LTS/npm, Python/uv, pytest, AJV or JSON Schema tooling, FFmpeg/FFprobe. Scientific NumPy/SciPy/SoundFile/Praat-Parselmouth/pydub where useful. Chromium/Selenium; Playwright if practical; Git LFS/SoX conditional. Verify each installed tool functionally and use alternatives when blocked. No redundant tooling.

## Reproducible setup
Create scripts/bootstrap.sh, scripts/bootstrap.ps1, scripts/check-environment.py, pyproject.toml and lockfile, package.json and lockfile, docs/DEVELOPMENT_ENVIRONMENT.md. Detect existing tools, idempotently install missing dependencies, verify versions, report failures, cross-platform Linux/Windows, no secrets or machine-specific paths, no admin unless authorized. Separate required/optional tools.

## GitHub investigation
Compare native import, connected apps/auth, browser, gh, Git and Git bundles for discovery/private access/clone/fetch/branch/commit/push/PR. Non-destructive public tests. Verify scoped secure write mechanism, not assumed from read-only import. Do not ask for secrets in chat or place credentials in URLs, scripts, code, args, logs, docs, archives. Explain exact authorization and scopes. No remote creation/auth/push without specific approval. Implement credential-free fallback: local Git, meaningful commits, git bundle export/verify, clone to temp, verify matching commit history. Supply Windows import/push instructions, no force-push.

## Repository documentation
README, AGENTS, CONTRIBUTING, .gitignore, .gitattributes; docs PROJECT_VISION, USER_REQUIREMENTS, ARCHITECTURE, ROADMAP, CURRENT_STATE, DECISIONS, CHANGELOG, KNOWN_ISSUES, USER_FEEDBACK, DATASET_STATUS, HANDOFF, TEST_RESULTS, DEVELOPMENT_ENVIRONMENT. Extensible multilingual genuine audio, accessible, offline, scientifically informed, Tamil/Malayalam initial focus. Do not begin full Phase 01 acquisition. AGENTS rules: fetch, read state/requirements/decisions/handoff/feedback/issues, don't repeat completed work, preserve decisions, branches, meaningful tested commits, docs each batch, record failures, no force/rewrite, no silent architecture change, reproducible checkpoints, stable issue IDs and verified bug closure; no chat history dependency.

## Storage
Separate source, manifests, metadata, attribution, small licensed clips, large corpora and regenerable assets. No multi-GB raw corpus in ordinary Git. Investigate free Git LFS and release limits, reproducible downloads, recording license and attribution; don't finalize paid storage.

## Tests/delivery
Actual Git commit and bundle round-trip, Python isolated environment and packages, JS install, schema validation, decoding, pytest, browser where supported and bootstrap reproducibility. Report pass/fail/blocked/not run. Deliver complete foundation repository, bootstrap, verified bundle, backup ZIP, environment report, auth report, continuity docs. Report installed/persistent tools, failures, secure write support, user auth steps, bundle pass and Phase 01 readiness. Execute rather than describe.

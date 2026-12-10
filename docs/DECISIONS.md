# Architectural & Process Decision Records

| ID | Date | Status | Decision | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **ADR-001** | 2026-12-09 | Accepted | **Data-driven JSON language packs (`web/data/`)** | Allows adding new languages and phoneme contrasts without changing core HTML/CSS/JS logic (`REQ-001`). |
| **ADR-002** | 2026-12-09 | Accepted | **Genuine human recordings only (zero TTS)** | Phonetic auditory training requires authentic articulatory and acoustic cues from native speakers (`REQ-002`). |
| **ADR-003** | 2026-12-09 | Accepted | **Use `uv` + `pyproject.toml` + `uv.lock` for Python isolation** | Creates fast, lockfile-pinned `.venv` environments on both Windows and Linux—including Debian containers lacking `python3.11-venv`. |
| **ADR-004** | 2026-12-09 | Accepted | **Use Chromium + Selenium for in-sandbox E2E browser testing (skip redundant Playwright download)** | Chromium `156.0.8078.114` and ChromeDriver are pre-installed; installing Playwright's bundled browser would duplicate ~300 MB of binaries without bypassing the sandbox's `http://127.0.0.1` policy. |
| **ADR-005** | 2026-12-09 | Accepted | **GitHub as permanent source of truth + portable Git bundle fallback** | Gemini Task Mode has no official direct GitHub write connector; portable Git bundles allow credential-free, history-preserving handoff to the user's authenticated local Git repo. |
| **ADR-006** | 2026-12-09 | Accepted | **Free-tier audio storage split (Git for small samples/metadata, Releases/scripts for large corpora, no default Git LFS)** | Keeps repository clones fast and avoids exhausting GitHub's free Git LFS bandwidth/storage quota while preserving 100% reproducibility. |

| **ADR-007** | 2026-12-09 | Accepted | **Rename project to Svarachanam; public GitHub source of truth** | User selected the coined Sanskrit-inspired name and public development. Preserve existing history; keep private learning data and credentials out of the repository. |
| **ADR-008** | 2026-12-10 | Accepted | **Prioritize Codex while its allowance is available** | Keep batches credit-efficient through bounded investigation, dependency reuse, targeted edits, and concise reporting. Gemini integration and Windows runner setup are deferred. |
| **ADR-009** | 2026-12-10 | Accepted | **Rust-first production core; thin browser glue** | User explicitly requires Rust-first backend. Preserve existing Python pilot as transitional; design Rust native/WASM boundaries before migration, keep offline operation and document exceptions. |
| **ADR-010** | 2026-12-10 | Accepted | **Low-vision and TV-distance UI** | User requires the accessibility principles of the existing language reader, with high contrast, large readable controls and distance-friendly navigation. |
| **ADR-011** | 2026-12-10 | Accepted | **Mandatory development-turn evidence and registers** | User requires reliable complaint, development, source, rationale, Rust purity and handoff records to prevent multi-agent drift while conserving credits. |

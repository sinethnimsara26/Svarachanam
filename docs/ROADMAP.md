# Project Roadmap

- **Phase 00A — Capability Probe (Completed 2026-12-09):** Verified remote sandbox OS/tools, Wikimedia Commons Tamil audio processing, minimal data-driven player, headless Chromium testing, and ZIP export.
- **Phase 00B — Shared Development Infrastructure & GitHub Integration (Completed 2026-12-09):** Established `phonolab/` foundation repo, user-local toolchain (`uv`, `gh`, Node v22 LTS, `git-lfs`), reproducible Linux/Windows bootstrap + lockfiles, JSON Schemas, Pytest + Praat-Parselmouth + Selenium test suite, GitHub integration analysis, credential-free Git bundle workflow, audio storage strategy, and multi-agent continuity rules.
- **Phase 01A — Tamil audio pipeline and listening pilot (integration verified 2026-12-10):** Six single-contributor recordings with provenance and processing reports. Native Tamil auditory verification is pending.
- **Phase 01R-A — Rust core foundation (verified 2026-12-10):** Portable validation and stimulus eligibility, native CLI, WASM build and runtime smoke test.
- **Prototype v0.1 (ready for hands-on review):** Windows ZIP with Rust WASM, Tamil library, two comparisons and unscored blind listening. User review precedes further feature work.
- **Remaining Phase 01 — Tamil & Malayalam Nasal/Lateral Retroflex Contrast Pack:** Curate openly licensed multi-speaker minimal pairs/contrasts (e.g., `/n̪, n, ɳ/` and `/l, ɭ, ɻ/`) from Lingua Libre / Wikimedia Commons / OpenSLR SLR65 & SLR63, normalize and acoustically verify tokens, and author validated language packs.
- **Phase 02 — Auditory Training Engine:** Implement AX/ABX/2AFC discrimination and identification drills, HVPT speaker-variability scheduling, local progress persistence (`IndexedDB`), and accessible keyboard/screen-reader flows.
- **Phase 03 — Offline PWA & Additional Languages:** Add Service Worker + Cache API offline pack downloads, export/import progress, and onboard additional language packs via data files only.

- **Repository publication / rebrand (2026-12-09):** Svarachanam public repository established and original Phase 00B history published. Gemini read/write workflow verification is deferred.

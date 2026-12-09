# Changelog

All notable checkpoints and verified changes are recorded here.

## [0.1.0-phase-00b] — 2026-12-09
### Added
- Dedicated `phonolab/` foundation repository with `.gitignore`, `.gitattributes`, `AGENTS.md`, `CONTRIBUTING.md`, and complete `docs/` suite.
- User-local toolchain installation (`uv 0.13.13`, `gh 2.106.1`, Node.js `v22.24.0` / `npm 10.9.9`, `git-lfs 3.8.1`).
- Reproducible bootstrap scripts (`scripts/bootstrap.sh`, `scripts/bootstrap.ps1`, `scripts/check-environment.py`) with `pyproject.toml`, `uv.lock`, `package.json`, and `package-lock.json`.
- Draft-07 JSON Schemas (`schemas/pack-index.schema.json`, `schemas/language-pack.schema.json`) validated with Python `jsonschema` and Node `ajv-cli`.
- Automated Pytest suite (`tests/test_schemas_and_assets.py`, `tests/test_audio_analysis.py`, `tests/test_browser_e2e.py`) verifying SoundFile, Praat-Parselmouth, pydub, FFmpeg, AJV, local HTTP serving, and headless Chromium E2E playback.
- Portable Git bundle export/verification script (`scripts/create-bundle.sh`) and Windows PowerShell import/push guide (`docs/GITHUB_INTEGRATION.md`).
- Free-tier audio storage and licensing strategy (`docs/AUDIO_STORAGE_STRATEGY.md`).

## [0.0.1-phase-00a] — 2026-12-09
### Added
- Initial capability probe verifying sandbox OS/resources, Wikimedia Commons Tamil audio (`அரசு`), peak normalization (`-1.00 dBFS`), minimal data-driven player, and Chromium E2E test.

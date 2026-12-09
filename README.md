# Svarachanam

Formerly PhonoLab. The project name is a user-coined blend of Sanskrit *svara* and *rachanam*.

An extensible, offline-capable, multilingual phonetic auditory training platform built around genuine human pronunciation recordings, data-driven language packs, accessible design, and scientifically informed auditory learning methods.

**Initial Language Focus:** Tamil and Malayalam nasal and lateral retroflex contrasts (Phase 01).

## Quick Start (Linux & Windows)

### Prerequisites
- **Git** (`>= 2.30`), **Python** (`>= 3.11`), **uv**, **Node.js LTS** (`>= 20.0`), **npm** (`>= 10.0`), **FFmpeg/FFprobe**.
- See [`docs/DEVELOPMENT_ENVIRONMENT.md`](docs/DEVELOPMENT_ENVIRONMENT.md) for full tool versions and optional tools (`gh`, `git-lfs`, Chromium/ChromeDriver).

### Bootstrap & Verify
**Linux / macOS:**
```bash
bash scripts/bootstrap.sh
uv run pytest
```

**Windows (PowerShell):**
```powershell
.\scripts\bootstrap.ps1
uv run pytest
```

### Run the Web Application Locally
**Windows (PowerShell):**
```powershell
py -m http.server 8000 --directory web
```
**Linux / macOS:**
```bash
python3 -m http.server 8000 --directory web
```
Open `http://localhost:8000` in your browser.

## Repository Layout

- `web/` — Static HTML/CSS/JS frontend, language-pack manifests (`web/data/`), and small verified audio samples (`web/assets/audio/`).
- `schemas/` — JSON Schema (Draft-07) definitions validating pack indexes and language-pack manifests.
- `scripts/` — Reproducible bootstrap (`bootstrap.sh`, `bootstrap.ps1`), environment check, audio processing, and Git bundle export tools.
- `tests/` — Automated Pytest suite (JSON Schema validation via Python `jsonschema` + Node `ajv`, acoustic analysis via `soundfile` + `praat-parselmouth` + `ffmpeg`, local HTTP serving, and headless Chromium E2E tests).
- `docs/` — Architecture, requirements, multi-agent handoff, decisions, GitHub integration, and audio storage strategy.

## Multi-Agent Collaboration

This repository is maintained collaboratively by multiple AI development agents (Gemini Task Mode, ChatGPT, OpenAI Codex, Google Antigravity) with GitHub as the permanent source of truth. Every contributor and agent **must** follow [`AGENTS.md`](AGENTS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).

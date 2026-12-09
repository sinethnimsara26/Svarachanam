# Multi-Agent Handoff

- **Completed Checkpoint:** Phase 00B — Shared Development Infrastructure & GitHub Integration (`2026-12-09`)
- **Prepared By:** Gemini Task Mode
- **Next Phase:** Phase 01 — Tamil & Malayalam Nasal and Lateral Retroflex Contrast Pack

## Immediate Next Steps for Human Maintainer
1. Create an empty GitHub repository for PhonoLab (e.g., `phonolab`) in your GitHub account.
2. Import the verified `phonolab-phase-00b.bundle` into your local Windows repository and push `main` to GitHub using the exact PowerShell steps in [`docs/GITHUB_INTEGRATION.md`](GITHUB_INTEGRATION.md).
3. Verify the app locally on Windows via `py -m http.server 8000 --directory web` and run `.\scripts\bootstrap.ps1` + `uv run pytest` (which will also exercise Chromium over `http://127.0.0.1` without the sandbox URL policy).

## Immediate Next Steps for the Next AI Agent (Phase 01)
1. Follow [`AGENTS.md`](../AGENTS.md): read `CURRENT_STATE.md`, `DECISIONS.md`, `KNOWN_ISSUES.md`, and `AUDIO_STORAGE_STRATEGY.md`.
2. Create branch `phase-01/tamil-malayalam-retroflex` from `main`.
3. Build a reproducible Wikimedia Commons / Lingua Libre query & download script targeting Tamil (`tam`) and Malayalam (`mal`) nasal (`/n̪, n, ɳ/`) and lateral (`/l, ɭ, ɻ/`) retroflex minimal pairs/contrasts.
4. Normalize audio to `-1.0 dBFS` (zero clipping), verify acoustic quality with `praat-parselmouth` and `soundfile`, record full attribution in `docs/SOURCE_ATTRIBUTION.md`, and validate all manifests with `npm run validate:schemas` and `uv run pytest`.

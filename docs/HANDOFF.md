# Multi-Agent Handoff

- **Completed Checkpoint:** Phase 00B — Shared Development Infrastructure & GitHub Integration (`2026-12-09`)
- **Prepared By:** Gemini Task Mode; handoff updated by ChatGPT
- **Next Phase:** Phase 01 — Tamil & Malayalam Nasal and Lateral Retroflex Contrast Pack

## Immediate Next Steps for Human Maintainer
1. Initial push is complete. Sync the existing Windows checkout using `git pull --ff-only`.
2. Verify Gemini can clone/fetch the public repository and investigate supported scoped write access. Use the bundle fallback if unavailable.
3. Windows bootstrap and local browser testing remain pending; do not treat this as a blocker for cloud development.

## Immediate Next Steps for the Next AI Agent (Phase 01)
1. Follow [`AGENTS.md`](../AGENTS.md): read `CURRENT_STATE.md`, `DECISIONS.md`, `KNOWN_ISSUES.md`, and `AUDIO_STORAGE_STRATEGY.md`.
2. Create branch `phase-01/tamil-malayalam-retroflex` from `main`.
3. Build a reproducible Wikimedia Commons / Lingua Libre query & download script targeting Tamil (`tam`) and Malayalam (`mal`) nasal (`/n̪, n, ɳ/`) and lateral (`/l, ɭ, ɻ/`) retroflex minimal pairs/contrasts.
4. Use documented speech-active loudness normalization with clipping protection; peak normalization alone is insufficient, verify acoustic quality with `praat-parselmouth` and `soundfile`, record full attribution in `docs/SOURCE_ATTRIBUTION.md`, and validate all manifests with `npm run validate:schemas` and `uv run pytest`.

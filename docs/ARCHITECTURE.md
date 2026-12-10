# Architecture Overview

This is the Phase 01A transitional implementation. ADR-009 assigns future production domain logic to Rust and keeps browser integration thin. The [Rust purity audit](RUST_PURITY.md) records the current Python audio pipeline and the parity requirement for its replacement.

## Layered Design

1. **Static Frontend (`web/`):**
   - Vanilla HTML5, CSS3, and ES-module JavaScript (zero heavy framework build step required for core playback, keeping offline packaging and Windows/Linux local serving effortless).
   - `web/js/manifest-loader.js`: Fetches `web/data/pack-index.json` and individual language-pack manifests, validating required fields at runtime.
   - `web/js/app.js`: Manages UI state, Web Audio API `decodeAudioData()` verification, `HTMLAudioElement` playback, and attribution rendering.
2. **Schema & Data Layer (`schemas/`, `web/data/`):**
   - `schemas/pack-index.schema.json` and `schemas/language-pack.schema.json` enforce structural integrity for all language packs via both Python `jsonschema` and Node `ajv-cli`.
3. **Offline Audio & Linguistic Pipeline (`scripts/`):**
   - Python (`uv`-managed `.venv`) with `numpy`, `scipy`, `soundfile`, `praat-parselmouth`, `pydub`, and `ffmpeg`/`ffprobe` for dataset filtering, peak/RMS metering, clipping-free normalization, and acoustic validation (F0/formants/duration).
4. **Verification Suite (`tests/`):**
   - `pytest` runs schema validation, acoustic checks, local HTTP serving checks, and headless Chromium + Selenium end-to-end UI/audio tests.
5. **Future Offline PWA Layer (Planned Phase 02+):**
   - Service Worker + Cache API for offline pack caching on standard `https://` / `http://localhost` origins (to be verified on local workstations and GitHub Pages).

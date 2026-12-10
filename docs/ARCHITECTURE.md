# Architecture Overview

ADR-009 assigns production domain logic to Rust. The Phase 01R-A workspace (ADR-012) establishes the pack model and eligibility layer alongside the Phase 01A player. See the [Rust purity audit](RUST_PURITY.md) for browser and audio migration debt.

## Rust workspace

- `svarachanam-core` decodes typed JSON separately from semantic validation. It retains language-pack extension fields and keeps the index shape closed per its schema. Category and recording IDs are unique per pack. Index pack IDs and manifest paths are unique per index.
- The core distinguishes valid exploratory material from scored modes. Scored identification requires explicit auditory verification and phonetic focus. Matched-pair discrimination and speaker-independent evaluation require explicit pair links and speaker splits, respectively. These are absent from the current interchange format. Contributor names alone supply no speaker identity. Reports include per-recording exclusions and mode totals; a single item can have multiple exclusion reasons.
- `svarachanam-cli` reads local files and optionally checks assets against a canonical web root. Its index command checks that the referenced manifest exists and matches the entry's pack ID and language. Asset paths are literal web-root-relative paths with an optional leading `./`, with traversal, URL escapes and platform-specific separators rejected.
- `svarachanam-wasm` exposes the same pack inspection as a JSON-in/JSON-out binding. The current web UI continues to use the Phase 01A loader. AJV and Python remain independent schema references.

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

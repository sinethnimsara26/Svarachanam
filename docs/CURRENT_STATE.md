# Current State

- **Last Updated:** 2026-12-10
- **Checkpoint for review:** Prototype v0.1 on `prototype/v0.1-review`, based on `902762b216a50bed089b21893275098b6bb9065d` from [Rust foundation PR #4](https://github.com/sinethnimsara26/Svarachanam/pull/4).
- **Active Agent:** Codex, prioritized while its allowance is available (FB-005, ADR-008).

## What Is Built & Verified
- The browser runs the Rust validator and eligibility logic through WASM. Sound library, side-by-side N/L comparison and unscored blind listening are available, with large text, keyboard navigation and bundled playback.
- A clean extraction of `Svarachanam-v0.1-prototype.zip` launched on Windows and passed the browser checks without external host resolution. The review runtime uses installed Python 3.9+ and a browser.
- Both packs are available for exploratory listening. All six pilot recordings remain excluded from scored identification, matched-pair discrimination and speaker-independent evaluation. Explicit pair links and speaker splits are unavailable in the current format.
- Prototype v0.1 passed 16 Rust tests, 27 Python/browser tests and validation for the index and both packs. See [Test Results](TEST_RESULTS.md).
- Phase 01A adds SoundFile/FFmpeg validation, configurable speech-active RMS normalization, peak protection, strict processing reports, and a reproducible Wikimedia Commons acquisition script.
- The registered Tamil listening pilot contains six genuine, checksum-verified Tamil recordings from one Lingua Libre contributor, with two complete minimal pairs and two unmatched recordings. Expected phonetic labels await native Tamil auditory review. Scope is unscored listening only. The original verification pack remains available.
- Rust-first ownership, low-vision/TV guidelines, and the development-turn contract are recorded in ADR-009–011. The existing Python audio pipeline is transitional. The current browser check covers playback and selection, with full low-vision/TV acceptance still pending.
- Public GitHub repository: https://github.com/sinethnimsara26/Svarachanam; original Phase 00B history preserved at `282254d6bd8d6e0883b457ef28a6cfbdce863de8`. User confirmed first push from Windows.
- Dedicated `svarachanam/` repository initialized with Git, `.gitignore`, `.gitattributes`, `AGENTS.md`, `CONTRIBUTING.md`, and full `docs/` set.
- Reproducible bootstrap scripts (`scripts/bootstrap.sh`, `scripts/bootstrap.ps1`, `scripts/check-environment.py`) with locked Python (`uv.lock`) and JavaScript (`package-lock.json`) dependencies.
- JSON Schema (Draft-07) validation (`schemas/`) verified via both Python `jsonschema` and Node `ajv-cli`.
- Acoustic/linguistic Python stack verified on real Tamil audio (`tam_arasu_normalized.wav`): `soundfile 0.14.0`, `praat-parselmouth 0.4.7`, `pydub 0.25.1`, `numpy 2.4.6`, `scipy 1.17.1`, `ffmpeg 5.1.9`.
- Integration validation passed for the index and both packs. All 21 regression tests passed on Windows, including headless Chrome and pilot asset verification. See [Test Results](TEST_RESULTS.md).
- Credential-free Git bundle workflow verified (`git bundle create`, `git bundle verify`, clone into fresh temp directory, commit history match).

## What Is Explicitly Deferred
- Gemini authenticated write access and optional private Windows runner remain unverified.
- Formal open-source software license selection remains pending; preserve third-party audio licensing.
- Additional matched Tamil pairs, Tamil auditory verification, and the full Tamil/Malayalam retroflex dataset.
- Service Worker / PWA offline caching (planned for Phase 02/03; cannot be tested in sandbox Chromium due to `http://127.0.0.1` policy).

# Current State

- **Last Updated:** 2026-12-10
- **Active Phase:** Phase 01A audio pipeline and Tamil listening pilot.
- **Active Agent:** Codex, prioritized while its allowance is available (FB-005, ADR-008).

## What Is Built & Verified
- Phase 01A adds SoundFile/FFmpeg validation, configurable speech-active RMS normalization, peak protection, strict processing reports, and a reproducible Wikimedia Commons acquisition script.
- The registered Tamil listening pilot contains six checksum-verified clips from one Lingua Libre contributor. Expected phonetic labels await Tamil auditory review before scored use. The original verification pack remains available.
- Public GitHub repository: https://github.com/sinethnimsara26/Svarachanam; original Phase 00B history preserved at `282254d6bd8d6e0883b457ef28a6cfbdce863de8`. User confirmed first push from Windows.
- Dedicated `svarachanam/` repository initialized with Git, `.gitignore`, `.gitattributes`, `AGENTS.md`, `CONTRIBUTING.md`, and full `docs/` set.
- Reproducible bootstrap scripts (`scripts/bootstrap.sh`, `scripts/bootstrap.ps1`, `scripts/check-environment.py`) with locked Python (`uv.lock`) and JavaScript (`package-lock.json`) dependencies.
- JSON Schema (Draft-07) validation (`schemas/`) verified via both Python `jsonschema` and Node `ajv-cli`.
- Acoustic/linguistic Python stack verified on real Tamil audio (`tam_arasu_normalized.wav`): `soundfile 0.14.0`, `praat-parselmouth 0.4.7`, `pydub 0.25.1`, `numpy 2.4.6`, `scipy 1.17.1`, `ffmpeg 5.1.9`.
- Full `pytest` suite (`7/7` tests passed, including headless Chromium + Selenium E2E test).
- Credential-free Git bundle workflow verified (`git bundle create`, `git bundle verify`, clone into fresh temp directory, commit history match).

## What Is Explicitly Deferred
- Gemini authenticated write access and optional private Windows runner remain unverified.
- Formal open-source software license selection remains pending; preserve third-party audio licensing.
- Additional matched Tamil pairs, Tamil auditory verification, and the full Tamil/Malayalam retroflex dataset.
- Service Worker / PWA offline caching (planned for Phase 02/03; cannot be tested in sandbox Chromium due to `http://127.0.0.1` policy).

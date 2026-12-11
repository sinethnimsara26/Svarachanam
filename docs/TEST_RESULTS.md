# Test Results

## DEV-029 / Goal #029

- **Passed:** Windows locked Rust build, 16 tests, Clippy `-D warnings`, 89-entry notation registry and npm schema validation (3). Resolved exact Commons titles and cached headwords; 35 originals checksum-verified. DFN3/declick/edge preparation on 34 staged recordings; independent final K/true peak on 22 selected; checksum and exact mono timing preserved.
- **Passed:** `python -m pytest -q --tb=short tests/test_nasal_027.py tests/test_nasal_batch.py` (2 in combined run). `tests/test_nasal_029.py` played all 22 preferred files via HTTP/hash/decode; initial desktop fold assertion failed, then passed after compacting navigation (1). Notes isolated, warm reload and 1366×650 / 390×844 checked. **Passed live at 8765:** all 44 source/preferred HTTP hashes, all 22 preferred playbacks, blocked inventory/retry, warm reload, exact equal nonzero digital L/R, and separate earlier contrasts. Local screenshots: `work/qa-029-screenshots/qa-029-{1366x650,390x844}.png`. **Not run:** full bootstrap/suite, native/physical listening; #028 flag export unavailable.

## DEV-027 / Goal #028

- **Passed:** Windows native `cargo fmt -p svarachanam-audio-qa`, locked build, 15 tests and Clippy `-D warnings`, v2 notation check (55), npm schema check (3). The archived lexical regression excludes all drills plus the unverified lexical candidate unless supplied positive evidence. Corrupt cached report held one pair and did not block the other; default review summary accepted current and refused stale compound hashes.
- **Passed:** pinned DFN3/FFmpeg real integration (two pairs), resume, signed-residue and sample-count verification, independent K and peak remeasurement. An initial four-byte RIFF interpretation was corrected without removing any PCM; an initial Windows publish rename failure was fixed by closing the report before atomic rename. No rerun of the accepted compound trial was needed for the guarded alternative.
- **Passed:** `python -m pytest -q --tb=short tests/test_nasal_027.py tests/test_nasal_batch.py` (2): both archival views, six default playbacks, warm reload, lexical-only options, changed candidate feedback isolation, controls, viewport.
- **Passed live at 8765:** 12 exact HTTP asset hashes, all six preferred playbacks, blocked inventory/retry (no fallback), warm reload, 3 word pairs and 21/2 archival entries, nonzero sample-exact equal digital left/right. Local screenshots `work/qa-028-screenshots/qa-028-{1366x650,390x844}.png`.
- **Not run:** full bootstrap/suite, human/native listening, independent coverage of extra corpora. [Detailed evidence](NASAL_028_DELIVERY.md).

## DEV-025 / Goal #027

- **Passed:** reused Windows/Chrome 158/Python 3.12.16, schema validation (3), locked native Rust tests (11), Clippy, locked build, v2 notation (55), measured FFmpeg/independent K and true peak on real assets, prepared 19 pairs with one explicit hold. First impulse fixture showed an abrupt synthetic signal boundary can flag; subsequent assertion verifies it remains review-only rather than treating it as a click.
- **Passed:** `python -m pytest -q --tb=short tests/test_nasal_027.py tests/test_nasal_batch.py` (2): all 42 default-view tokens played in real browser via HTTP/digest/mono checks, retained view and previous playback controls, warm reload, note isolation, viewport and keyboard checks.
- **Passed:** joined `review-summary` accepted a sample Marathi flag only with the current notation revision and rejected the same hashes without the revision (`REVIEW_STALE_IDENTITY`).
- **Passed on the actual 8765 listener:** 84 asset HTTP checksums; blocked new inventory did not silently fall back; Retry, warm reload, visible 21 pairs and selected live playbacks passed; nonzero browser offline stereo render matched sample-for-sample left/right. Local screenshots: `work/qa-027-screenshots/qa-027-{1366x650,390x844}.png`.
- **Not run:** full bootstrap/full suite, native/physical listening, corrupt-payload injection or human click repair acceptance. Original preferred Marathi hashes verified; see [delivery](NASAL_027_DELIVERY.md).

## DEV-024 / Goal #026

- **Passed:** Windows 11, reused Python 3.12.16/FFmpeg/Chrome 158, `cargo test --locked -p svarachanam-audio-qa` (10), `cargo clippy --locked -p svarachanam-audio-qa --all-targets -- -D warnings`, `npm run validate:schemas` (3), Rust notation CLI (15 words), and batch preparation (4 REVIEW).
- **Passed:** `python -m pytest -q --tb=short tests/test_nasal_batch.py` after correcting a metadata collision and viewport assertion. Played all four preferred files via HTTP/hash/mono decoding, warm-reloaded local feedback, checked keyboard, stop/replay, four viewports and zoom. The earlier combined run passed the six targeted Tamil/practice regressions (`tests/test_replacement_qa.py` and library/comparison/blind/layout cases in `tests/test_browser_e2e.py`); initial new-batch failures were fixed and verified separately.
- **Passed / limitation:** four synthetic K fixtures and nine real candidate/reference comparisons, see [delivery](NASAL_026_DELIVERY.md). **Failed parity target:** synthetic true peak; FFmpeg retained. **Not run:** full bootstrap/full suite, physical listening or native validation, comprehensive new-batch stale/corrupt/export browser tests.

## Goal #019 · 2026-12-11

- **Stage A PASS before Stage B:** ran `pytest tests/test_qa_channels.py -q` twice against the live preview, first for the existing route and then for the centered and dual-mono controls. Each run passed two tests. Tested 22 files and 28 stereo renders in the completed Stage A run. Live graph, decoded channels/rate, offsets, routing and gain were instrumented. An independent stereo OfflineAudioContext mirror gave maximum sample delta 0 and correlation +1 with nonzero equal RMS. The left-only and unequal-gain negative controls both failed balance as expected. Main learning player remained on its unmodified HTMLAudioElement route.
- **Stage B PASS:** executed `uv run --frozen python scripts/generate_deepfilter_strengths.py --deepfilter PATH-TO-PINNED-V056-CLI`. Four distinct new PCM16 files and four signed residues. Verified mono, exact lengths, zero residual lag, unchanged prior hashes and no clipping. Peak ceiling and acoustic comparisons against baseline and DFN3-18 passed. [Channel evidence](channel-019-checkpoints.json) · [strength evidence](deepfilter-019-checkpoints.json).
- **Schema PASS:** all three AJV documents. **Full regression run:** 42 passed, one failed when an old locator clicked the new balance disclosure instead of acoustic diagnostics. Corrected the locator and reran the affected live QA check and both channel tests. **Final focused rerun PASS:** three tests. The measured final evidence covers 30 files and 36 stereo renders, including both new strengths, residues and diagnostic routes. Browser checked exact paths/hashes, the known-mono rejection guard, feedback, replay/stop, missing variant, keyboard, reflow and no external requests. The existing pydub audioop warning is unchanged.
- **Preservation PASS:** Shipped WAV, prior review WAV and WASM checksums verified, no changes to Rust/eligibility inputs. The ordinary WASM Library, Compare and Blind regressions passed. The existing listener PID 21400 serves the latest QA page and all eight new files by matching bytes.
- **NOT RUN:** Physical earbud output, human balance or native pronunciation assessment, cue-removal acceptance, and physical TV. No Rust sources changed, so no Rust rebuild or Rust suite was needed.

## Goal #018 · 2026-12-11

- **PASS:** Reused existing valid edge QA. Ran the locked generator for both FFT strengths and official DeepFilterNet 0.5.6 on Windows. Verified six distinct aligned 44.1 kHz candidates and six signed residues. Each candidate matches the baseline sample count and all true peaks are at or below −4.0 dBTP. Source hashes, existing edge candidates, training pack and WASM remain unchanged. An independent render reproduced all 12 WAV hashes. Full actual measurements and provenance are in [the trial report](AUDIO_DENOISE_TRIALS.md).
- **PASS:** `npm run validate:schemas` passed all three schema checks. Windows Python/Selenium regression suite passed 39 tests with the existing pydub `audioop` deprecation warning. Final focused rerun passed six tests covering corrupt input, true peak, exact signed residue reconstruction, and regenerated deterministic Float32 residue playback.
- **PASS:** Live headless Chrome and loopback HTTP verified denoise manifest, every generated WAV hash and browser decoding/routing for FFT and DeepFilterNet, same gain, default FFT moderate, missing variant behavior, stop/replay and rapid switching, time-window routing, feedback hash isolation, SVG and forced-colors checks, and 360/1280/1920 pixel layouts. No external QA request or severe browser console error. Ordinary WASM Library, Compare and Blind checks passed. Existing listener PID 21400 serves the current checkout.
- **NOT RUN:** Maintainer listening, subjective cue removal, native phonetic verification and physical display review. Rust tests and builds were not rerun because no Rust or WASM inputs changed.

## Goal #017 · 2026-12-11

- **PASS:** Ran `scripts/generate_edge_qa.py` and `scripts/audit_nasal_noise.py` in the existing locked environment. Served baseline, original, candidate and residue hashes matched the generated inventory. Confirmed tam-002 protected samples 4,410–43,920 equal before and after the existing edge-only cleanup, including matching interior frame and spectral evidence. Corrupted candidate input was rejected. Findings are in [the fine-time audit](AUDIO_EDGE_QA.md#goal-017-investigation).
- **PASS:** `npm run validate:schemas` validated all three documents. The live Windows Python/Selenium suite passed 34 tests with the existing pydub `audioop` warning. The final targeted QA check verified the exact local route on isolated headless Chrome with request interception.
- **PASS:** Confirmed default pair identity, honest missing-variant behavior, exact browser playback paths for both words and all same-word/residue controls, timed offsets and replay, interruption/stop, feedback version and hash, historical feedback isolation, invalid time rejection, expandable diagnostics, SVG references and native forced-colors affordances. Checked exact 360, 1280 and 1920 pixel viewports and captured the headless layouts.
- **PASS:** Existing WASM initialization and Library, Compare and Blind regressions passed. Shipped audio and eligibility inputs unchanged. Existing loopback listener PID 21400 serves the updated review checkout.
- **NOT RUN:** No second cleanup was scientifically justified. Physical audition, exact audible cue localization, native Tamil judgment and physical TV review remain open. No Rust source changed, so no Rust rebuild or Rust test run. Reused Selenium; no MCP setup changes were needed.

## Goal #016 · 2026-12-11

| Gate | Observed result |
| --- | --- |
| A · Local toolkit and audit | **PASS.** `uv run --frozen python scripts/audit_edge_noise.py` verified six normalized hashes and emitted the 20 ms traces. FFmpeg/FFprobe N-127142-g12b7b9891b-20261003, afftdn and ebur128 are available. NumPy 2.5.5, SciPy 1.18.1, SoundFile 0.14.0, Parselmouth 0.4.7 / Praat 6.1.38. Python 3.12.16 test environment, uv 0.13.13, Node 24.21.0, npm 11.19.0 and Cargo 1.99.0. |
| B · Diagnostics and trials | **PASS.** Generator verified 12 pilot hashes and produced six diagnostics, two experimental candidates and four residues. PCM round-trip, unchanged protected PCM, full-scale sample count, sample alignment and input rejection passed. FFprobe confirmed mono PCM16 at 44.1 kHz. Candidate B **NOT RUN** because a noise-only profile was not established. |
| C · Listening lab | **PASS.** Exact `/qa/` route presented both blind comparisons, originals and all residues. Tested playback completion, matched output controls, interruption and replay, keyboard focus, saved feedback and gated reveal. |
| D · Headless and HTTP | **PASS.** 34 pytest cases passed with the existing pydub audioop deprecation warning. Three AJV documents and Windows bootstrap passed. Test target `SVARACHANAM_REVIEW_URL=http://127.0.0.1:8765/`, Selenium 4.54.0 / Chrome 158.0.8127.108 / ChromeDriver 158.0.8127.107. HTTP identity, application WAV decode, resize and no foreign browser requests or severe QA console errors passed. Initial Selenium BiDi interception stalled and was superseded by passing Chrome Fetch interception. Playwright MCP package 0.0.86 passed direct stdio tool discovery (25 tools), QA navigation and snapshot. Codex did not discover the project-local entry in this session. |
| E · SVG and preservation | **PASS.** Brand/favicon, selectors, disclosure and control sprite reference/geometry guard. QA select uses the SVG in ordinary colors and the native affordance in forced colors. Library, Compare and Blind passed with live WASM and original eligibility. No changed shipped WAVs, manifests or Rust sources. WASM SHA-256 `7fcf266f201bad545859ac39471a041550f1a8691e027e19e74e7b27814c4c22` before and after. |
| F · Records | **PASS.** Updated the six mandatory records and relevant registers, including the incomplete #015 history, test fallback and CLI/headless policy. |
| G · Review checkpoint | Publication evidence comes from the branch head and [PR #5](https://github.com/sinethnimsara26/Svarachanam/pull/5). |
| H · Preview | **PASS.** PID 21400 serves the verified review checkout on `127.0.0.1:8765`. Reused the live listener without personal desktop interaction. |

**NOT RUN:** Standalone Praat and Audacity were checked for availability. Praat v7.0.03 and Audacity 4.0.2 distributions were available; neither was needed or installed. No model download, Rust rebuild or Rust test run. Physical audio audition, native Tamil review, noise-cue acceptance and physical TV acceptance remain open.

## Goal #014 — 2026-12-10

- **Pass:** `npm run validate:schemas` validated all three documents. Python/Selenium suite against the live loopback preview passed 30 tests, with one existing `audioop` warning. Three focused checks passed again after the final mobile label and audit handling refinements.
- **Pass:** The [loudness audit](AUDIO_LOUDNESS_AUDIT.md) verified all 14 served hashes. Chrome traced both N comparison buttons with and without cache, and verified library and blind routing at volume 0.8, rate 1. Playback, rapid switching, expected-label gating and local operation passed.
- **Pass:** Captured and inspected desktop library and comparison, mobile and 1080p screenshots. Layout, contrast, icon sizing, full mobile Compare label, Devanagari wordmark and keyboard focus passed. Opened the final localhost revision in Brave.
- **Not run:** Physical playback audition, user loudness matching, native Tamil label review and physical TV review. Rust/WASM inputs were unchanged and the existing browser build was reused.

## Goal #013 visual redesign — 2026-12-10

- `npm run validate:schemas` passed all three documents. The existing Python/Selenium suite passed **27 tests** against `http://127.0.0.1:8765/`. After a final CSS refinement, the focused branding/layout case passed again. The existing `audioop` warning remains. The Rust suite and WASM build were not repeated because their inputs were unchanged.
- Chrome verified original and normalized playback, replay, stop, unscored blind listening, pack validation, bundled WASM and same-origin assets. Brave loaded the redesigned live page at the existing address. The detached listener was reused.
- Inspected screenshots from Chrome at 1280×900, 390×844 and 1920×1080. The tested views met 4.5:1 text contrast and 56 CSS px control height, with visible arrow-key focus, no horizontal overflow or clipped select labels, and playback controls visible in the desktop viewport. A 640×450 viewport exercised narrow reflow. Seeded legacy Light/Night and scale values did not restore presets. Header image, favicon, SVG controls and coined Devanagari text loaded.
- User acceptance, actual TV viewing comfort, pronunciation review and physical display readability were not tested.

## Persistent Windows preview — 2026-12-10

- Started the existing server as a detached process bound to `127.0.0.1:8765`. The page returned HTTP 200 and the WASM asset returned `application/wasm`. Existing build assets were reused.
- Two targeted Selenium/Chrome checks passed against the detached listener with `SVARACHANAM_REVIEW_URL=http://127.0.0.1:8765/`. They exercised WASM initialization, sample and all six pilot recordings, Dark and large-text defaults, and preference persistence. The index and both pack schemas passed `npm run validate:schemas`.
- Opened the same URL in Brave and observed the loaded Svarachanam page with Dark selected, Large text on, and the playback control enabled.

## Prototype v0.1 accessibility revision — 2026-12-10

- Rebuilt `Svarachanam-v0.1-accessibility.zip` with the locked WASM build. The launcher passed clean Windows extraction and loopback verification. WASM, manifests and all 14 recordings match the prior ZIP byte for byte. ZIP SHA-256 `586afdd86cc186336458da02fe385c8444c64992d8f9543a3d426bd9cf408fb7`.
- `npm run validate:schemas` passed all three documents. The clean-ZIP check ran `uv run --frozen pytest --tb=short` with 27 passing, 0 failed and 0 skipped. The existing pydub warning remains (KI-002).
- Chrome at 390×844, 1280×900 and 1920×1080 confirmed dark surfaces, at least 4.5:1 contrast on tested text, controls at least 80 CSS px high in large mode, keyboard focus, no horizontal overflow and no clipped selected labels in tested views. An early layout check caught a narrow contrast label. The final revision uses compact IPA options and passed. Theme and text size persisted after reload.
- Captured mobile, desktop and 1080p Dark screenshots. User comfort and physical TV/remote review remain pending (FB-011, KI-005).

## Prototype v0.1 — 2026-12-10

Windows 11, Rust/Cargo 1.99.0, wasm-bindgen 0.2.130, Python 3.12.16 for the regression suite, Node 24.21.0, and headless Chrome via Selenium.

| Check | Observed result |
| :--- | :--- |
| `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace` | Passed. 16 Rust tests, including contrast reference integrity, listening state, label reveal and repetition prevention. |
| `npm run validate:schemas` | Passed for the index and both language packs. |
| `scripts/build-prototype.ps1` with the locked WASM build | Passed. Web bindings and WASM packaged with 14 WAV files and third-party notices. Final ZIP SHA-256 `428dbca3c6e74c3896911d9c25f3f7e731e8d02915cc656098a6ea72bd537583`. |
| `uv run --frozen python scripts/check-prototype.py <zip>` (pytest via `uv run --frozen pytest --tb=short`) | 27 passed, 0 failed, 0 skipped. Includes the Windows CMD launch from a clean extraction, port collision handling, WASM MIME type, and a test of the resolved URL sent to the default-browser API. The clean-extraction regression run used `--no-browser` and drove Chrome separately. Existing warning KI-002. |
| Playback and errors | Chrome played the verification sample and all six pilot clips, switched audio versions, exercised both N/L comparisons, and interrupted old playback when changing recordings or modes. Rust rejected invalid manifest paths. Missing WASM and audio surfaced visible status messages. |
| Blind listening and local operation | Answers were disabled until playback completed. The DOM and accessibility tree contained neither the current word nor its recording ID before submission. The expected label appeared afterward. Chrome used loopback with external name resolution blocked, and the page's resource entries were local. |
| Layout and inputs | Chrome at 100% browser zoom, 390×844, 1280×900 and 1920×1080. Standard controls met 56 CSS pixels and tested large-text controls met 72 CSS pixels. Primary text contrast exceeded 4.5:1. No horizontal overflow in the tested views. Keyboard arrows, Enter and Escape exercised. Captured desktop library, 1080p comparison and blind-listening screenshots. |
| Preservation and scope | All 14 WAVs and existing recording metadata matched `902762b`. Native Tamil auditory review, physical TV/remote readability, subjective audio quality, minimum Python 3.9 and PWA installation were not run. |

## Phase 01R-A — 2026-12-10

Windows 11 x86-64 MSVC, Rust and Cargo 1.99.0, Node.js 24.21.0, wasm-bindgen 0.2.130, and the existing locked Python 3.12.16 and npm environments.

| Check | Result |
| :--- | :--- |
| `cargo fmt --all -- --check` and `cargo clippy --workspace --all-targets -- -D warnings` | Pass. |
| `cargo test --workspace` | 13 passed, 0 failed, 0 ignored. Eleven Rust domain cases and two native CLI cases. |
| `npm run validate:schemas` | Pass for the index and both packs. |
| `uv run --frozen pytest --tb=short` | 21 passed, 0 failed, 0 skipped. Existing pydub deprecation warning (KI-002). Includes browser playback and pilot asset checksums and attribution. |
| `cargo run --locked -p svarachanam-cli -- pack <manifest> web` | Both packs passed local asset resolution. Sample: 1 recording, 1 contributor, 0 documented speaker IDs. Pilot: 6 recordings, 1 contributor, 1 documented speaker ID. Exploratory counts were 1 and 6. All scored mode counts were 0. The native index test checked both pack links. |
| `cargo build --locked -p svarachanam-wasm --target wasm32-unknown-unknown --release` | Pass. Cargo reused the installed WASM target. |
| `wasm-bindgen --target web` and `node crates/svarachanam-wasm/tests/smoke.mjs` | Pass for both manifests, malformed JSON and an unsafe path. Node loaded the generated web binding and reported its package module-type advisory. |
| Preservation | Git diff against the integrated base was empty for `web/`, `datasets/`, `scripts/`, `tests/` and `schemas/`. |
| Not run | Minimum Rust 1.85 build, live audio acquisition, browser player WASM adoption, human auditory review and TV acceptance. |

## Phase 01A integration closeout — 2026-12-10

Reused Windows 11 dependencies (Python 3.12.16, uv 0.13.13, Node.js 24.21.0, npm 11.19.0, FFmpeg and headless Chrome/Selenium).

| Check | Result |
| :--- | :--- |
| `npm run validate:schemas` | Passed for the index and both packs. |
| `uv run --frozen pytest --tb=short` | 21 passed, 0 failed, 0 skipped. Confirmed Chrome sample and pilot playback and all 12 pilot WAVs' existence, decoding, checksums and attribution. One existing `audioop` deprecation warning (KI-002). |
| Integration audit | Both exact parent checkpoints preserved. Phase 01A non-documentation content unchanged, required records present, canonical IDs unique, references checked, and no unresolved conflict markers, caches or credential strings found in the reviewed diff. |
| Unexecuted | Native Tamil auditory review and low-vision/TV acceptance testing. Live downloads were not repeated for this integration. |

## Phase 01A — 2026-12-10

Windows 11, Python 3.12.16, uv 0.13.13, Node.js 24.21.0, npm 11.19.0, FFmpeg N-127142-g12b7b9891b, and headless Chrome via Selenium 4.54.0.

| Check | Result |
| :--- | :--- |
| Baseline `ea84b74`, `scripts/bootstrap.ps1` | Passed. Frozen dependency installation and both baseline AJV validations succeeded. |
| Baseline `uv run --frozen pytest --tb=short` | 5 passed, 1 failed, 1 skipped. The AJV test invoked bare `npm` through Windows CreateProcess and raised WinError 2. The browser lookup skipped because it did not find Chrome on PATH. |
| Final `npm run validate:schemas` | Passed for the index and both language packs. |
| Final `uv run --frozen pytest --tb=short` | 21 passed. Includes legacy அரசு peak normalization, Chrome sample and pilot playback, pilot SHA-1/SHA-256 and embedded attribution checks, and successful decoding of every referenced pilot WAV. The existing pydub audioop deprecation warning remains (KI-002). |
| Live acquisition and cache replay | Six sources downloaded and verified. A replay into a separate directory reused the six original cache entries and reproduced all twelve WAVs byte for byte. The manifest replay matched before the subsequent addition of explicit Commons MediaInfo IDs. |
| Human Tamil auditory verification | Pending for all six recordings. |

The first Windows Chrome run reached pilot recording selection and failed only on a pre-existing missing favicon request. The final run used Chrome on PATH and completed with zero severe console errors.

## Phase 00B Infrastructure Verification

**Execution Date:** 2026-12-09  
**Environment:** Debian GNU/Linux 12 (`x86_64`), Python `3.11.2`, `uv 0.13.13`, Node.js `v22.24.0`, `npm 10.9.9`, FFmpeg `5.1.9`, Chromium `156.0.8078.114`

## 1. Tests Passed (Actually Executed)

| Test Area | Command / Mechanism | Observed Result |
| :--- | :--- | :--- |
| **Environment Check** | `python3 scripts/check-environment.py` | **PASSED** — All 7 required tools (`git`, `python`, `uv`, `node`, `npm`, `ffmpeg`, `ffprobe`) verified above minimum versions; 4 optional tools (`gh`, `git-lfs`, `chromium`, `chromedriver`) verified. |
| **Idempotent Bootstrap** | `unset BASH_ENV && bash scripts/bootstrap.sh` (executed twice) | **PASSED** — Run 1 & Run 2 exited `0`; `uv sync --frozen` checked 31 packages in `0.23 ms`; `npm ci` + `npm run validate:schemas` passed. |
| **JSON Schema Validation (AJV + Python)** | `npm run validate:schemas` & `pytest tests/test_schemas_and_assets.py` | **PASSED** — `web/data/pack-index.json` and `web/data/packs/tam-in-sample.json` valid under Draft-07 schemas. |
| **Local HTTP Serving** | `pytest tests/test_schemas_and_assets.py::test_local_http_serving_all_assets` | **PASSED** — All 8 web/manifest/audio assets served with HTTP `200` on `127.0.0.1`. |
| **Audio & Linguistic Analysis** | `pytest tests/test_audio_analysis.py` | **PASSED** — `soundfile 0.14.0` (`62,068` samples, `44,100 Hz`, peak `-1.00 dBFS`, zero clipping), `praat-parselmouth 0.4.7` (`1.4074 s`, mean F0 `220.2 Hz`, `69` voiced frames), `pydub 0.25.1`, and `ffmpeg` decode (`rc=0`). |
| **Browser E2E Automation** | `pytest tests/test_browser_e2e.py` (Chromium + Selenium `4.54.0`) | **PASSED** (via `file://` fallback) — Page loaded, Tamil manifest loaded (`அரசு`), Web Audio API decoded (`1.4074 s`), Play button succeeded (`playCount=1`), `0` `SEVERE` console errors. |
| **Git Init, Commits & Bundle Round-Trip** | `git init`, `git commit`, `git bundle create`, `git bundle verify`, `git clone <bundle> <tmp>` | **PASSED** — Verified bundle integrity and exact commit SHA/history match in fresh cloned temp directory. |

## 2. Tests Failed
- **None** in the final Phase 00B checkpoint.
- *(Historical installation note: `python3 -m venv` failed in Phase 00A due to missing `python3.11-venv`; permanently resolved in Phase 00B by installing `uv 0.13.13`.)*

## 3. Tests Blocked by the Sandbox
- **Chromium over `http://127.0.0.1`:** Blocked by sandbox Chromium enterprise URL blocklist policy (`"This page is blocked"`, tracked as `KI-001`). Workaround: `tests/test_browser_e2e.py` falls back to `file://` with `--allow-file-access-from-files`.
- **Authenticated `gh` / `git push` to GitHub:** Intentionally blocked / unauthenticated because no official write-capable GitHub OAuth flow exists in Gemini Task Mode and credentials are never shared in chat.

## 4. Features Not Yet Tested
- **Windows PowerShell bootstrap (`scripts/bootstrap.ps1`):** Authored to standard PowerShell 5.1+ syntax without admin requirements, but cannot be executed inside a Linux container; must be verified on Windows.
- **Physical audible playback:** Headless Chromium runs muted with no audio hardware.
- **Service Worker / PWA offline caching:** Deferred to Phase 02/03 and requires a non-blocked `https://` or `http://localhost` browser origin.

## Repository publication checkpoint — 2026-12-09
- User PowerShell output confirmed `git fsck --full` and successful initial push of main. ChatGPT GitHub connector independently resolved main to `282254d6bd8d6e0883b457ef28a6cfbdce863de8` before the rename.
- Runtime/browser regression suite after rename: not yet rerun. Original Phase 00B results above are historical, not evidence of post-rename execution.

## DEV-009 — repository-side checks
- PASS: six normalized WAV blobs fetched and decoded in JS; first/last window RMS and 20 ms energy gate measurements recorded in AUDIO_EDGE_NOISE_AUDIT.md. First-gate N values 240/320 ms.
- PASS: static source assertions for SVG brand/favicon references and SVG selector/disclosure replacements. Existing control sprite retained.
- NOT RUN: new Python CLI reproduction, full regression suite, local browser/forced-color/visual validation, human audition and protected speech boundaries. Container direct Git network unavailable (DNS); GitHub connector worked. No audio or WASM changed.

## DEV-011 — informal listening feedback
- Repository PR head and QA report verified by ChatGPT. Goal #016 reported 34 tests and three schema checks; not independently rerun this turn.
- Maintainer reports most background noise cleared with small residue remaining and difficulty distinguishing the N sounds. No structured per-token A/B reveal results or native phonetic validation supplied. Human quality gate remains open. Documentation-only; no new automated tests run.

## DEV-012 — correction
Prior informal positive audition (DEV-011) is withdrawn because the listener confused same-word A/B with cross-word contrast. Retroflex background cue reportedly persists; exact version/time not confirmed. Source inspection establishes existing A/B workflow and protected window only. No new tests run, no acoustic or subjective acceptance claimed.

## DEV-014 — ChatGPT preparation
- PASS (synthetic only): fft_trial ran two actual FFmpeg filters on a seeded tone/noise fixture; same length, finite changed output, bounded delay 1102 samples, unity gain; four invalid inputs rejected. Synthetic first-100-ms RMS reductions 8.32 and 16.98 dB. Not Tamil speech evidence. Published source recheck uses explicit exception instead of tested local assertion.
- NOT RUN: full generator on repository WAVs (direct container DNS unavailable), Windows regression and headless playback, neural enhancement, subjective/phonetic review. No training audio or WASM modified.

## DEV-016 — subjective review / source inspection
- Goal #018 report and current code inspected by ChatGPT. Codex reports 39 regression tests, three schema checks and six final focused tests; not independently rerun. Report says mono 44.1 kHz candidates; QA graph uses shared gain 0.8 and direct destination, no explicit pan. These are not device-output measurements.
- Maintainer reports DFN3 closest to removing noise, residual cue and left/right imbalance in newer trials. No variant-specific channel measurements or phonetic acceptance. Channel-render tests, actual device-path comparison and further denoising NOT RUN. Documentation only.

## DEV-022 — Goal #025
- **PASS** (Windows, Rust 1.99.0): `cargo test --locked -p svarachanam-audio-qa` (6 integration tests), `cargo clippy --locked -p svarachanam-audio-qa --all-targets -- -D warnings`, `cargo build --locked -p svarachanam-audio-qa`. An initial fixture compile error and two initial assertion failures (square-cut synthetic edge, one impulse mistaken for sustained gate activity) were corrected and rerun. Covers malformed input, source preservation, deterministic reports/status, bounded fades, quiet endings, separated impulses and no inferred cut for ambiguous activity.
- **PASS:** `python scripts/review_tail_batch.py --binary <native-exe> --audit <temp-dir>` classified 16 rows: 0 pass, 15 review, 1 reject (strict RIFF/known old source; retained). Cross-check on 15 measurable clips: peak/RMS max absolute delta 1.4e−13 dB. Ogg channels averaged only in the adapter; K/true peak imported. Candidate prefix byte-equivalent PCM through 58299, 61740 samples and −11.3 dBTP; residue −48.9 dBTP. Initial run exposed the old WAV RIFF mismatch; adapter now reports it explicitly and keeps a separate analysis-only decode. See [policy, measurements and limits](AUDIO_QUALIFICATION.md).
- **PASS:** `npm run validate:schemas` (3), `python -m pytest -q --tb=short tests/test_replacement_qa.py` (2) on Windows isolated Chrome. Served-byte identity, original/45 playback, tail/unchanged playback, warm reload, retry, stop/replay, mono/equal-render guards, unchanged view and cache upgrade. **NOT RUN:** full Rust/WASM rebuild, physical device/native verification or corpus-scale calibration.

## DEV-021 — Goal #024
- **PASS:** Verified Windows DFN CLI SHA-256 and help, ran `python scripts/generate_replacement_cleanup.py --deepfilter <pinned-0.5.6-exe>` (eight candidate PCM16 WAVs and eight aligned signed residues). First run stopped in staging due to a Praat list indexing error; fixed shape handling, reran successfully; no pinned files overwritten. Original/gain hashes matched before and after. See [acoustic measurements](AUDIO_REPLACEMENT_CLEANUP.md).
- **PASS (Windows, existing Python 3.12.16/FFmpeg/Selenium/Chrome):** `npm run validate:schemas` (3), `python -m pytest -q --tb=short tests/test_replacement_cleanup.py tests/test_replacement_qa.py tests/test_denoise_trials.py::test_strengths_keep_pinned_default_and_validate_parameters` (7). Arbitrary-rate resampling/alignment fixture at 32/44.1/48 kHz; independently checked real PCM rate/count, true peak, signed residues and K targets. Headless browser played all 16 versions/words, verified bytes/channels and equal rendered channels, exercised warm reload/upgrade, unavailable/corrupt assets, rapid selection, notes, stop/replay, bounds and Advanced navigation.
- **NOT RUN:** Full regression/Rust rebuild (unchanged Rust/WASM), device listening or native verification. No new installations or old-pair denoising.

## DEV-020 — Goal #023
- Previous live #022 server: fresh and warm Chrome loaded and finished ordinary gain playback without severe errors; unversioned JS was reused (0 bytes transferred on reload observation), conditional GET returned 304. No service worker. In a controlled same-origin cache upgrade, preloaded #019 JS remained cached while #022 HTML loaded, reproducing indefinite loading with the old lab active. Exact state of the reporter's Brave cache is unverified.
- **PASS:** `npm run validate:schemas` (3). Windows / Python 3.12.16 / installed headless Chrome and ChromeDriver: `python -m pytest -q --tb=short tests/test_replacement_qa.py tests/test_browser_e2e.py::test_live_edge_qa tests/test_browser_e2e.py::test_library_plays_sample_and_every_pilot_recording tests/test_edge_qa.py` initially 6 passed, 1 failed (diagnostic waited on Advanced initialization). Moved diagnostic before that async work; `python -m pytest -q --tb=short tests/test_replacement_qa.py` then 2 passed. Verified normal/warm cache upgrade, fresh and fragment navigation, all eight actual playbacks and path/hash/channel identities, shared 0.8 gain, non-silent equal offline stereo, stop/replay, stale selection cancellation, local notes, 404/corruption/invalid/timeout and retry. Advanced legacy playback and shipped learning playback passed the first run.
- **PASS:** Chrome bounds/keyboard, genuine SVG controls; first screen includes both play controls and selectors at 1366×650, 1600×780 and 1920×1080, stacked 390×844 and CSS 125–150% zoom checks have no horizontal overflow. Screenshot artifacts `qa-023-{1366x650,1600x780,1920x1080,390x844}.png`. Representative palette ratios: card body 12.18:1, secondary 8.93:1, primary play text 8.78:1, play focus 6.04:1, control boundary 3.62:1. Normal playback test reported no severe console errors or external requests.
- **NOT RUN:** Rust rebuild/full regression (unchanged Rust/WASM); physical TV/earbud output and subjective/native acceptance unverified.

## DEV-019 — Goal #022
- **PASS (Windows, Python 3.12.16, installed FFmpeg/ChromeDriver and isolated headless Chrome):** `npm run validate:schemas` (index and two packs); `python -m pytest -q tests/test_replacement_qa.py tests/test_browser_e2e.py::test_live_edge_qa tests/test_browser_e2e.py::test_library_plays_sample_and_every_pilot_recording tests/test_process_audio.py tests/test_schemas_and_assets.py` (20 passed). Old QA, learning playback and assets remained intact.
- **PASS (focused follow-up):** `python -m pytest -q --tb=short tests/test_replacement_qa.py` (1 passed with eight real decodes, shared gain and non-silent exact L/R equality in offline mirrors). First expanded run failed because the test also counted offline starts in the live replay counter; narrowed instrumentation to live AudioContext and reran. Also verified local paths, licensing, original SHA-1 and all eight SHA-256s, routing by pair/version, stop/replay, accessible SVG controls and hash-bound feedback. `git diff --check` passed.
- **NOT RUN:** bootstrap/full suite/Rust rebuild (existing verified tools and unchanged Rust/WASM); physical output, native phonetic review and cleaner-source listening remain unverified. See [measurements](replacement-022-measurements.json).

## DEV-018 — user audition
- Screenshot shows DFN3 45 dB selected for both N words. Maintainer reports strongest noise improvement but identifiable remaining retroflex background cue. Not a blinded or native phonetic test; exact cause/time unconfirmed. No new automated tests run. #019 digital equality evidence retained, FB-037 withdrawn; no hardware claim. Pi launch observed, actual Pi push not yet verified.

## DEV-023 — ChatGPT preparation
- Computed four synthetic fixed-mask K reference values at 32/44.1/48/96 kHz with SciPy 1.17.0 using repository algorithm (meter-026-reference.json). No actual new recordings or phonetic validation. Rust compiler/cargo unavailable in this environment; Rust tests, integration, true-peak/resampler parity, browser tests NOT RUN. Pi must verify before using. No existing tests rerun.

## #028 preparation
Static inspection: #027 report contains 18 elicited pairs, 1 new word candidate, 2 retained pairs. Default filter should yield 3 provisional lexical entries, archive 21; assertions updated. Browser and full tests NOT RUN in ChatGPT environment. Pi must execute both routes, feedback retention and cached update checks. No audio or DSP tested.

## #029 ChatGPT preparation
18 exact linked file titles inspected via public dictionary/file pages, 20 indexed leads; no audio byte verification. Container Commons API DNS failed. Static patch checks only; resolver live API, Rust fmt/build/tests and browser tests NOT RUN. Pi must verify actual metadata and execute relevant regression before serving new assets.

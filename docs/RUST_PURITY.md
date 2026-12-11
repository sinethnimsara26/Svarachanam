# Rust-first ownership and purity audit

DEV-029: native familiarization admission and a digitally guarded alternate reuse the existing Rust restoration/qualification. Python resolves, downloads, stages and independently checks files; DFN3/FFmpeg remain pinned external stages. RP-001 remains open.

DEV-027 / RP-001 open: Rust owns evidence admission, source integrity, padded alignment/resampling, conditional audio selection, atomic candidate staging, native gain/qualification and the independent-tool guard. Existing DFN3 and FFmpeg are narrow pinned external tools. Python bridges acquisition/catalogs and performs independent reference checks. [Delivery](NASAL_028_DELIVERY.md).

DEV-025: new Rust `impulse-report`, joined review binding and notation validation; FFmpeg `adeclick` only as explicit diagnostic adapter (not preferred). Python handles bounded fetch/decode and independent acoustic evidence; native gain/qualification policy unchanged. RP-001 remains open, including native true-peak parity.

DEV-024 / RP-001 remains open: native fixed-mask K and constant gain are in service for review; native true peak failed synthetic parity and FFmpeg independently guards headroom. The Python adapter handles acquisition, sample-exact RIFF canonicalization, reference checks and assembly only. See [delivery](NASAL_026_DELIVERY.md).

## Target
Rust owns production domain logic: phonetic category/contrast model, schema/domain validation, audio DSP and normalization, stimulus eligibility, scheduling, randomization, quiz scoring, progress-domain calculations and reusable data tooling. Prefer a portable Rust library with native CLI and a WebAssembly interface for offline browser use, subject to an architecture decision and feasibility testing. Do not add a server solely to make the backend Rust. Do not duplicate algorithms across Rust and JavaScript.

HTML/CSS remain appropriate for accessible rendering. Keep JavaScript/TypeScript thin: DOM, accessibility, browser audio APIs, WASM bindings, IndexedDB/Cache/Service Worker integration and other browser APIs. Python, FFmpeg, Praat, Selenium and existing Node tooling can serve development, acquisition, scientific verification and temporary migration needs; a third-party executable or dependency is not automatically a purity violation. Keep them out of required end-user runtime where possible. New non-Rust production logic requires a documented justification, bounded scope, alternatives and migration/review trigger.

## Baseline (2026-12-10)
No production Rust core has been established at the last checked main checkpoint. Existing Phase 00B JavaScript player, Python audio pipeline and Python/Node tests are legitimate prototype/development infrastructure. Phase 01A already running may finish its bounded pilot; do not initiate a parallel rewrite. After reviewing Phase 01A, plan a small Rust core migration with behavioral parity tests. Do not delete working scripts before replacements are verified. No arbitrary LOC percentage target: audit domain ownership and dependency boundaries, not generated code, assets or markup.

| Layer | Current known implementation | Target | Status |
| --- | --- | --- | --- |
| Audio processing | Python prototype + FFmpeg | Rust DSP/core, external tools allowed for verification | Transitional (RP-001) |
| Phonetic model | Portable Rust pack types and validators; independent JSON Schema checks | Rust validated domain model, JSON interchange | Implemented for core, CLI and WASM boundary |
| Listening engine | Rust stimulus eligibility, contrast validation and unscored question state | Rust core | Scoring and scheduling pending |
| Browser UI | HTML/CSS/JS rendering, input, audio and WASM transport | HTML/CSS + thin browser glue | Loader cutover verified (RP-002) |
| Research/test tooling | Python/Node/Selenium/Praat | Keep justified developer tools | Allowed |

## Per-turn audit
Append one short dated entry with changed logic, owning language, exception/debt IDs if any, evidence, and next migration step. Record new exceptions as RP-001 etc.; do not report a purity percentage unless measured and defined.

- 2026-12-10 — Policy checkpoint: documentation only; no runtime change. Baseline main ea84b74; Phase 01A implementation unreviewed. No purity score claimed.
- 2026-12-10 — DEV-002 integrates Phase 01A as the transitional reference under ADR-009. RP-001 covers Python decoding, metering and normalization in `scripts/process_audio.py`. Chrome playback and the 21-test suite passed with the existing ownership boundaries. Acquisition and tests remain developer tooling. Review RP-001 when a Rust pipeline is proposed with parity tests for both normalization modes, input validation, attribution and reports.
- 2026-12-10 — DEV-003 puts typed pack validation and eligibility in the portable Rust core (ADR-012). CLI owns the filesystem. WASM owns JSON transport for web hosts. Native and WASM checks passed. RP-002 covers the existing JavaScript loader during the browser cutover. Review it after WASM validation is wired into the player and offline/playback parity is verified. RP-001 remains open.
- 2026-12-10 — DEV-004 closes RP-002 with browser WASM validation and tested loopback playback. Rust owns contrast integrity, eligibility, random choice, repetition prevention, playback gating and expected-label evaluation. JS dispatches playback completion, provides entropy and renders state. The Python loopback server serves files only. RP-001 remains open for audio processing.
- 2026-12-10 — DEV-005 changes only web presentation and stored display preferences. Rust/WASM practice logic, recording assets and launcher behavior retain their existing ownership. RP-001 remains open.
- 2026-12-10 — DEV-006 reuses the existing Python loopback file server and built Rust browser assets. RP-001 remains open.
- 2026-12-10 — DEV-007 changes presentation, removes stored appearance-mode reads and adds local brand assets. Existing Rust/WASM domain logic, playback lifecycle and recording data are retained. RP-001 remains open.

- 2026-12-10 — DEV-008 uses Python/SciPy and FFmpeg only to measure existing WAVs and simulate candidate gains. No production audio math or new dependencies. Rust/WASM, assets, eligibility and playback code remain intact. RP-001 remains open.

- 2026-12-10 — DEV-009: Python script is read-only developer QA, not production normalization. SVG/CSS presentation only. No production ownership changes; RP-001 remains open. Future reusable cleanup DSP is Rust-first, external analysis tools permitted.

- **DEV-010 / Goal #016:** Python validates and produces experimental developer-only WAVs and acoustic traces. Browser JS does QA presentation, randomization, playback and local review feedback. No new production domain logic or expansion of existing migration debt. Rust sources, browser WASM and scored eligibility are unchanged. No Rust rebuild required for this checkpoint.

- DEV-011: documentation-only listening review; no new production or QA logic, no changed language ownership or migration debt. RP-001 remains open.

- DEV-012: documentation-only correction, no new production logic or debt. RP-001 remains open.

- **DEV-013 / Goal #017:** Python reads existing QA assets for a narrower acoustic audit. Web Audio schedules exact windows in the developer-only QA page. No Rust source, WASM, training selection or production audio processing changed.

- DEV-014: Python/FFmpeg trial generator is developer-only QA, not production DSP or required runtime. No domain ownership changes; RP-001 remains open. Future accepted production cleanup requires Rust-first plan.

- **DEV-015 / Goal #018:** Python orchestrates review-only FFmpeg and the upstream Rust DeepFilterNet CLI. Browser JS supplies experimental audition and hash-bound feedback. Production Rust ownership, WASM and eligibility unchanged.

- DEV-016: documentation-only review, no production DSP or ownership changes. Future diagnostics are QA-only; RP-001 remains open.

- **DEV-017 / Goal #019:** Python runs two developer-only settings on the existing upstream Rust DFN3 CLI. Browser diagnostics use Web Audio without changing normal mono routing. Rust/WASM sources, shipped audio, learning logic and eligibility are preserved.

- DEV-018: documentation-only feedback and Pi transition; no DSP, runtime or ownership changes. RP-001 remains open.
- **DEV-019 / Goal #022:** Python reuses existing developer-only normalization. Browser QA validates and plays source comparisons through the existing shared path. No new production domain logic, Rust/WASM changes or migration debt; RP-001 stays open.
- **DEV-020 / Goal #023:** Split browser QA presentation and reused one Web Audio decode/integrity/playback graph. Python loopback server adds HTML revalidation only. No production learning logic, audio, Rust or WASM changed; RP-001 unchanged.
- **DEV-021 / Goal #024:** Python orchestrates the existing pinned Rust DFN CLI and fixed-reference metering for developer auditions only. Browser JS validates variants and uses the existing audio graph; no shipped audio, learning logic or Rust/WASM changes. RP-001 unchanged.
- **DEV-022 / Goal #025:** Native Rust owns WAV qualification, edge features, pair rules and explicit sample-bounded fade/residue. Python is a temporary Ogg/import and independent K/true-peak metering adapter. No dependency enters WASM; RP-001 remains open until calibrated K/true-peak and preparation parity.

- DEV-023: new native-only library module meter.rs owns baseline mask and full-signal 48 kHz K-filter accumulation; no new dependency or WASM change. Not integrated, compilation and independent parity pending; arbitrary-rate resampling, true peak, normalization and DFN orchestration remain RP-001. No Python production additions.

- #028 preparation: presentation-only queue filter and policy JSON; no new Python DSP or production logic. Rust acquisition admission/cleanup orchestration pending; RP-001 stays open.

- #029 preparation: lexical.rs explicit familiarization kind retains evidence gate, no new DSP. Python resolver is metadata-only I/O adapter, no admission/processing policy; actual native stage and scoring separation pending verification. RP-001 remains open.

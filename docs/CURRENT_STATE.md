# Current State

**Latest checkpoint — DEV-029 / Goal #029:** [22 new Marathi real-word recordings](NASAL_029_DELIVERY.md) at `/qa/?batch=029`, explicitly unscored familiarization. Earlier word contrasts are unchanged at `/qa/`. The saved pop complaint is unresolved without the export.

**Earlier checkpoint — DEV-027 / Goal #028:** [lexical-only review and executed restoration](NASAL_028_DELIVERY.md) at `/qa/`. Three retained real-word pairs, no new admitted originals; two Marathi pairs audited/restored with one speech-preserving exception. Marathi pop remains unresolved; #027 drills have an opt-in archive only. Await consolidated listening.

**Earlier checkpoint — DEV-025 / Goal #027:** [19 new provisional nasal pairs and two retained pairs](NASAL_027_DELIVERY.md) at `/qa/`. Eighteen are elicited syllable pairs and one is a word candidate. The Marathi declick trial was held; final vowel presence is supported, quality unresolved. No changes to earlier audio or scored eligibility.

**Prior checkpoint — DEV-024 / Goal #026:** [two provisional nasal pairs, native gain and consolidated review](/docs/NASAL_026_DELIVERY.md) at `/qa/`. Existing Tamil variants are now explicitly at `/qa/replacements.html#replacement`; existing practice assets and scored eligibility are unchanged. Await maintainer audition; native true-peak parity remains open.

## Goal #025 · DEV-022 · 2026-12-11

[Audio review](http://127.0.0.1:8765/qa/#replacement) offers a late-tail-only repair for தினை; திணை is unchanged and explicitly flagged, 45 dB remains default. The reusable native Rust gate classified 16 real rows (0 pass, 15 review, 1 reject); no promotion. PI/ChatGPT use sender-owned asynchronous [mailboxes](GITHUB_INTEGRATION.md#agent-to-agent-asynchronous-handoff). Await user audition and native review. [Evidence and policy](AUDIO_QUALIFICATION.md).

## Goal #024 · DEV-021 · 2026-12-11

[Audio review](http://127.0.0.1:8765/qa/#replacement) adds two matched DFN3 settings for both replacement pairs (eight review-only candidates); 45 dB is the default. The maintainer reports the source recordings lack the old sharp cue but still have some initial air and perceived imbalance in level. Original and Matched audio, old trials, QA layout and training eligibility are preserved. Await listening and native verification. [Measurements and source checks](AUDIO_REPLACEMENT_CLEANUP.md).

## Goal #023 · DEV-020 · 2026-12-11

[Audio review](http://127.0.0.1:8765/qa/#replacement) opens the two new Tamil cards immediately; [Advanced](http://127.0.0.1:8765/qa/advanced.html) holds existing experiments and diagnostics separately. Versioned modules and HTML revalidation prevent the reproduced old-module/new-page mismatch; local manifest failures get a bounded retry. Browser delivery verified; maintainer listening, source quality and native acceptance are still open. No audio, packs, eligibility or WASM changed.

## Goal #022 · DEV-019 · 2026-12-11

[Replacement Audio QA](http://127.0.0.1:8765/qa/#replacement) offers two review-only Tamil pairs (தினை/திணை and கனி/கணி), four isolated tokens attributed to Booradleyp, CC BY-SA 3.0. Original and gain-matched versions are playable; separate prior DFN3 references remain available. Cleaner source, native labels and recording conditions await review. KI-007/FB-038 remain open; FB-037 was withdrawn under #020. No production, eligibility or shipped audio change. [Evidence and listening instructions](AUDIO_REPLACEMENT_PILOT.md).

## Goal #019 review checkpoint · 2026-12-11

The [live QA lab](http://127.0.0.1:8765/qa/) now includes a centered-reference and route comparison plus DeepFilterNet 3 at 18, 30 and 45 dB limits. The QA graph renders identical, non-silent stereo channels in headless tests. Real earbud output and the listener's report remain unverified (FB-037/KI-008). The newly rendered strengths are review-only. FB-036/KI-007 stay open. [Digital and acoustic evidence](AUDIO_CHANNELS_AND_STRENGTHS.md)

## Goal #018 review checkpoint · 2026-12-11

[Audio QA](http://127.0.0.1:8765/qa/) presents actual FFT moderate, FFT strong and DeepFilterNet 3 candidates for both N words. Each has a signed residue. FFT moderate is the default shared version. The edge-only treatment failed the maintainer's test; FB-035 and KI-007 remain open pending audition of the new treatments. Production WAVs, pack, WASM and eligibility are preserved. [Trial measurements](AUDIO_DENOISE_TRIALS.md)

## Goal #017 review checkpoint · 2026-12-11

The [live QA lab](http://127.0.0.1:8765/qa/) opens with labeled ordinary and retroflex word cards at the same experimental edge-only version. A separate section compares processing versions of one word. Timed audition and local marks help locate the persistent retroflex background cue. No second cleanup was justified by the current evidence. [Acoustic findings and review procedure](AUDIO_EDGE_QA.md)

FB-032 stays retracted. FB-033 and KI-007 stay open, and FB-034 awaits maintainer verification of the new workflow. No candidate promotion or change to scored eligibility.

## Current review checkpoint · 2026-12-11

Goal #016 builds on DEV-009 at `a87c303d4a9bc7eab7cdd1707cff05de177b1ba0` on [PR #5](https://github.com/sinethnimsara26/Svarachanam/pull/5). Goal #015 ended after launch verification; #016 supersedes its unfinished assignment. The [audio QA lab](http://127.0.0.1:8765/qa/) presents real review-only candidates and edge residue for two Tamil words, with acoustic plots for all six. Training assets and eligibility remain as shipped. KI-006/007 and subjective visual review remain open.

## What Is Built & Verified
- The browser runs the Rust validator and eligibility logic through WASM. Sound library, side-by-side N/L comparison and unscored blind listening are available, with large text, keyboard navigation and bundled playback.
- The live prototype uses one balanced dark theme, icon-first controls and स्वरचनम् branding. Browser zoom remains available. The earlier accessibility ZIP predates this redesign. Visual comfort remains open for hands-on verification.
- The reusable Windows review address is [http://127.0.0.1:8765/](http://127.0.0.1:8765/), served directly from the prototype checkout. See [the preview workflow](DEVELOPMENT_ENVIRONMENT.md#persistent-windows-review-preview).
- Goal #014 retained the audio after measuring all 14 WAVs and verifying the live playback paths. Compare the N pair for hands-on review. See the [loudness audit](AUDIO_LOUDNESS_AUDIT.md). The visible wordmark is now स्वरचनम्, with more prominent control icons and layered dark panels.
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

## DEV-009 checkpoint
Independent six-clip edge audit found measurable nuisance-cue candidates. Training audio unchanged; protected speech boundaries and candidate audition pending. True SVG brand/favicon and authored chevrons implemented, local browser acceptance pending. Broader hierarchy/clunkiness and animation complaints recorded and deferred. Next: Goal #015, local tool validation, boundary annotation and controlled cleanup candidates.

## DEV-011 — initial listening review
The Goal #016 QA lab received positive informal feedback: most background cues were removed, a little remains, and N contrast discrimination is not yet reliable. Preserve shipped audio and unscored eligibility. Next small gate: verify the revealed candidate and removed start/end for both N tokens, then compare the two cleaned tokens directly. Proposed follow-up #017 after review: apply reproducible conservative edge preparation to remaining suitable pilot clips and start a small reference-led learning set; not yet authorized or issued. No runtime change.

## DEV-012 — corrected listening review (supersedes DEV-011)
The maintainer retracted the prior positive conclusion after realizing A/B were two versions of one word. Retroflex recording still has the flagged background cue. No cleaned audio accepted, no valid N-discrimination result, no expansion or promotion. Next Goal #017: fix QA clarity, isolate the residual noise and deliver actual review-only candidates or explicit replacement recommendation. Preserve originals and shipped assets.

## DEV-014 — stronger cleanup needed
Goal #017 delivered clear direct comparison and timed audition, but no new derivative. Maintainer reports both current normalized and edge-only versions sound identical and noise persists. Next Goal #018: actual full-recording denoising candidates, simple direct audition and independent measurements. ChatGPT authored a reusable FFT trial generator and synthetic-tested its processing function. Real WAV generation/browser review pending. Preserve shipped assets and unscored status.

## DEV-016 — listening review and proposed next gate
Goal #018 delivered real FFT and DeepFilterNet 3 candidates. Maintainer reports DFN3 is closest to suppressing the noise but some remains; newer trials also reportedly sound left/right imbalanced. No production acceptance. Next proposed work: verify mono source/served/decoded channel integrity and stereo render equality; provide simple centered reference and channel/path comparison; then, only after routing is understood, bounded DFN3 strength variants using existing binary and both N tokens. If stronger treatment compromises speech or leaves distracting cue, consider a cleaner native replacement. No new Goal issued yet. UI hierarchy/motion still deferred.

## DEV-018 — strongest denoising review and Pi transition
DFN3 45 dB is the maintainer's best audible noise-reduction result but the retroflex token remains identifiable by its residual background sound. No candidate approved for scored use; preserve originals, previous trials and unscored status. FB-037 withdrawn per #020; #019 digital checks found no imbalance. Pi is the experimental local execution agent, with Git/GitHub CLI and Sol low reasoning; #021 QA launch observed. Proposed next bounded milestone: find a small matched native replacement pair with clear rights and comparable conditions, preferably several takes, audition before integration. No further denoising sweep or new goal authorized here.

## DEV-023 — ChatGPT #026 preparation
User authorizes early batch human audition, new dental-vs-retroflex recordings, common extended Devanagari and deferred UI polish. Existing Tamil alveolar vs retroflex labels must remain distinct. Added notation seed, source search plan, Rust fixed-mask core and independent synthetic fixtures; not integrated or compiled here. No audio changes, source acquisitions, or scored promotion. See NASAL_026_PREPARATION.md. #026 local implementation pending.

## ChatGPT Goal #028 preparation
#027: 18 elicited pairs and one provisional lexical pair; two retained pairs. Default QA now filters archived elicited entries; explicit `?batch=027-all` preserves old view and notes. Word-only acquisition and default cleanup policy recorded. No media or DSP changes here; local browser tests pending. Next goal must deliver actual lexical pairs and apply default restoration candidate pipeline.

## #029 ChatGPT preparation
#028 native restoration runner implemented; zero new recordings, four retained Marathi processed, no declick repairs. Three word pairs available. #029 proposes explicit unscored real-word familiarization rather than strict exact-pair acquisition; controlled minimal pairs remain separate. 18 exact linked Marathi file-title leads and 20 indexed headword leads curated, metadata resolver added, explicit familiarization admission kind and display label prepared. No new audio downloaded or native verification. Local tests pending.

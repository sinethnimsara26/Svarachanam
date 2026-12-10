# Prompt #10 — Svarachanam — Goal: Deliver Reviewable Prototype v0.1

Historical archive — condensed reconstruction of original long prompt. Completed in PR #5; subsequent accessibility and local preview goals refine it. Do not rerun.

Repository: https://github.com/sinethnimsara26/Svarachanam
Starting checkpoint: 902762b216a50bed089b21893275098b6bb9065d (phase-01r/rust-core-foundation; PR #4 includes PR #3).
Branch: prototype/v0.1-review.

## Objective and resource rules
Deliver complete runnable local prototype for hands-on review in one finite Goal, not another infrastructure checkpoint. Fetch/verify once, base on PR #4 if main behind; no direct merge, preserve histories/local work. Follow AGENTS, ENGINEERING_CONTRACT, RUST_PURITY, UI_DESIGN_STANDARD and mandatory state docs. Reuse existing Rust/WASM/audio/deps; no repeated research/install, heavy frameworks, needless rewrite, speculative features, polling, paid services/accounts.

## Browser Rust integration
Browser must actually invoke existing inspect_language_pack Rust/WASM validation and eligibility; minimal extensions, reliable init, accessible validation and asset errors, remove redundant JS validation, no silent bypass on WASM failure, relative paths and reproducible locked builds. Thin JS for DOM/browser/audio/events/bindings only. Python DSP migration deferred and recorded.

## Accessible UI
Large bold high-contrast text, native/Sinhala/IPA glyphs, big controls (56 CSS px minimum, larger TV), symmetrical icons, spacing/alignment, visible focus, keyboard/directional navigation, mobile/desktop/16:9 TV layouts, adjustable text or TV mode, no clipping/tiny controls/clutter/low contrast. Follow Hindi reader design principles without private assets. Semantic HTML/light CSS, distance readability, secondary technical details. Later Prompt #11 strengthens dark and large-text defaults.

## Three working modes
A. Sound library: language/contrast/category/recording selection, play/stop/replay, spelling/Sinhala equivalent when appropriate/IPA/transliteration, source and verification, original/normalized toggling.
B. Sound comparison: data-driven complete pairs பனி / பணி (ordinary/retroflex N), பல்லி / பள்ளி (ordinary/retroflex L), large labels/dedicated playback, multiple examples where possible, unmatched library only. Minimal backward-compatible Rust/schema extension if needed; no hardcoded frontend contrasts.
C. Exploratory blind listening: select contrast, random clip, replay, choose perceived category, reveal expected label, next. Rust owns selection/eligibility/evaluation/domain state; browser entropy allowed. Hide spelling, answer/metadata/recording IDs and accessible answer cues before submission; require playback before answer; prevent overlapping/stale audio; avoid immediate repetition when possible. Explicitly unscored; no scientifically verified correctness, mastery, accuracy percentages or independent speaker evaluation before actual human review.

## Data scope
Preserve six existing Tamil clips and originals/processed/checksums/attribution. Optional small licensed extra Tamil/Malayalam clips only if easy and fully documented; must not delay prototype. No fabricated/TTS audio, fake available languages or changed human verification status.

## Local review distribution
Simple Windows launcher (Start-Svarachanam.cmd or equivalent), self-contained site + built WASM + manifests/audio + runtime or documented readily available server dependency; open browser automatically, clear dependency/port errors, no admin or external network needed. Reproducible packaging command, Svarachanam-v0.1-prototype.zip, no caches/credentials/toolchains, clean extract/run without missing files, exact ZIP path/launch command. No false PWA claim; local no-external-network playback enough.

## Verification
Rust fmt/Clippy/tests, WASM build and actual browser init and Rust calls, invalid manifest/WASM failure, sample/six pilot clips, library and comparison playback, blind reveal/no answer leakage, rapid switching/interruption, keyboard/directional, mobile/desktop/1080p TV layouts, large-text overflow, no external network, clean ZIP launch. Reuse Selenium/Chrome, capture desktop and TV screenshots; physical readability/listening subjective quality pending. Distinguish actual pass/fail/blocked/not run; fix prototype blockers.

## Documentation and delivery
Six mandatory closeout docs, relevant feedback/issues/decisions/sources/attribution/dataset/architecture/roadmap. Record remaining debt, human review, full DSP, mastery, physical TV acceptance, full PWA, dataset expansion pending. Commit/push, open/update PR against main and note unmerged dependencies, no merge/rewrite/delete. Provide actual working ZIP and verify launch.
Acceptance: launch, accessible UI, browse real clips, compare N/L, unscored blind listening, replay/reveal, keyboard/large controls, bundled audio offline, genuinely integrated WASM, tests/docs/package. At most two targeted attempts for external blocker, preserve working checkpoint, report and STOP. No auto-next-phase. Final readiness, exact local ZIP/launch, branch/SHA/PR, implemented features, actual tests, limitations, screenshots. Next is user review.

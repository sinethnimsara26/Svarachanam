# User Requirements

DEV-027 implements REQ-026/027 in the local word-review path. Word/cue evidence stays provisional and independently checkable. Archive playback does not pass lexical admission. Selection can retain gain-only for a pair when a bound voiced span is substantially attenuated by the default restoration.

Goal #027 clarifies REQ-024: learner Devanagari is pronunciation notation, not mechanical transliteration. Preserve spelling, expected sound and token-level observation separately; mark uncertain quality rather than invent a vowel or IPA. REQ-025: expand and review in one consolidated visit; group elicited syllables separately from lexical candidates.

DEV-024 checkpoint for REQ-024/025: early development audition remains manual, extended Devanagari is primary for registered words, original orthography remains visible, and listening acceptance does not establish pronunciation or scoring eligibility.

## Functional Requirements
- **REQ-001 (Data-Driven Language Packs):** New languages, phoneme contrasts, and stimulus sets must be addable via external JSON manifests and audio assets without modifying core HTML/CSS/JS logic.
- **REQ-002 (Genuine Human Audio & Attribution):** Every pronunciation clip must be an openly licensed human recording with verified source URL, speaker/contributor attribution, license, and checksum metadata preserved.
- **REQ-003 (Initial Contrast Focus):** Phase 01 targets Tamil and Malayalam nasal and lateral retroflex contrasts.
- **REQ-004 (Offline Practice):** Core web application and active language packs must operate offline once cached/downloaded.
- **REQ-005 (Accessibility):** High-contrast UI, large touch/click targets (`>= 56px`), clear `:focus-visible` states, semantic landmarks, and `aria-live` status updates.
- **REQ-006 (Reproducible Audio Pipeline):** Audio inspection, peak/RMS metering, clipping-free normalization, and acoustic verification must be scripted and repeatable.

## Engineering & Collaboration Requirements
- **REQ-007 (Multi-Agent Continuity):** Repository documentation and state files must allow Gemini Task Mode, ChatGPT, OpenAI Codex, and Google Antigravity to collaborate seamlessly via GitHub without sharing chat histories.
- **REQ-008 (Cross-Platform Dev Environment):** Bootstrap and test scripts must run unprivileged on both Linux cloud sandboxes and Windows local machines.
- **REQ-009 (Zero-Cost Free Workflow):** Prioritize completely free storage, tooling, and hosting; do not commit multi-gigabyte speech corpora to Git history.
- **REQ-010 (Credential Hygiene):** Never embed secrets, PATs, or passwords in code, scripts, Git URLs, logs, or chat.

- **REQ-011 (Rust-first core):** Production phonetic, audio, validation, learning, persistence-domain and other application logic must be implemented primarily in Rust. Browser integration and build tooling may use narrow, documented exceptions. Preserve offline-first web operation; no mandatory server. Track migration debt in `docs/RUST_PURITY.md`.
- **REQ-012 (Low-vision and TV-first design):** Prioritize large, bold, high-contrast text, large accessible controls, distance readability, keyboard and directional navigation, and responsive phone/desktop/TV layouts. The established language-reader accessibility principles are the reference, not its private content or assets. See `docs/UI_DESIGN_STANDARD.md`.
- **REQ-013 (Turn-by-turn accountability):** Follow `docs/ENGINEERING_CONTRACT.md`, recording development, complaints, sources, rationale, tests, Rust exceptions and handoffs on every development turn, including blocked work. Minimize unnecessary compute, repeated work and documentation churn.
- **REQ-014 (Reuse-first engineering):** Inspect existing work and history before building. Use authorized references for patterns and reuse verified, compatible components when they reduce cost and maintenance. Bound costly searches and record provenance, license, accessibility, compatibility, maintenance and integration decisions.
- **REQ-015 (Single balanced dark appearance):** Use one eye-comfortable dark theme and a balanced responsive scale with native browser zoom. Use prominent leading icons with readable labels. Use the coined स्वरचनम् as the sole visible wordmark and retain Svarachanam in English metadata.

- **REQ-016 (True SVG icons):** All authored UI icons (brand, favicon, controls, selectors, disclosure) must use actual SVG vector geometry, not raster embedded in SVG, emoji, icon fonts or CSS-drawn glyphs. Browser/OS native accessibility affordances exempt.
- **REQ-017 (Credit-aware workload split):** ChatGPT performs repository-side research, implementation, documentation and review when feasible; Codex handles local tools, builds, runtime verification and remaining implementation. Avoid duplicating verified work.
- **REQ-018 (Nuisance-cue control):** Audit and minimize unrelated noise/padding cues while preserving speech, originals and provenance. Require listening review and eligibility checks before scored use.

- **REQ-019 (Programmatic local verification):** Use CLI, scoped MCP and isolated headless test browsers. Keep preview access on loopback and avoid automation in desktop sessions and personal profiles. Deliver usable QA materials and verified gate evidence before closing an assignment.

- **REQ-020 (Balanced digital mono presentation):** Known-mono audition audio must decode as one channel and render non-silent, equal-gain, equal-polarity left/right samples in a two-channel speaker destination. Reject unexpected channels for known-mono QA assets. Verify normal playback and segment fades objectively with positive and negative controls. Physical device rendering and listener perception require separate evidence.

- **REQ-021 (Listening-first QA):** Put the active new pair and shared level immediately on screen with large true-SVG play controls, accessible status and keyboard focus. Progressively disclose notes and route previous experiments and diagnostics to Advanced. Verify actual playback on both fresh and warm browser upgrades; failures must resolve to an actionable state.

- **REQ-022 (Scalable Rust-first audio qualification):** Batch integrity, feature measurements, bounded treatment and conservative technical classification in Rust, independent of native label review. Preserve originals; require annotated calibration and flagged plus stratified human samples before any bulk acceptance.
- **REQ-023 (Asynchronous agent exchange):** Sender-owned GitHub outboxes, read once at assigned Goal start/close; numbered prompts and maintainer authorization override proposals. No unattended execution or external integration.

- **REQ-024 (Common learner notation):** Extended Devanagari is the default phonetic display across languages; preserve original native text, IPA, dialect and provenance. Dental न, alveolar ऩ, retroflex ण remain distinct; canonical Unicode equivalents supported. No invented transliteration or label verification.
- **REQ-025 (Calibration by consolidated review):** Maintainer personally auditions the first few dozen recordings while pipeline matures; deliver final preferred candidate per pair in a batch, preserve alternatives in Advanced, record exact hash-bound feedback and improve reusable rules. No uncalibrated automatic scored acceptance.

- **REQ-026 (Lexical words only):** Default word acquisition and review require two real lexical forms, evidence of meaning and target contrast. Elicited letter/syllable/nonword material cannot count toward word targets or appear in the default queue. Preserve historical material separately. Genuine monosyllabic words require positive lexical evidence rather than a length rule.
- **REQ-027 (Default cleanup policy):** Run established DFN3-45 candidate preparation, impulse/declick and safe-edge checks, native Rust loudness matching and independent verification for new recordings by default; choose gentler/bypass only with preservation evidence. No indiscriminate click removal of speech, no unverified claims. One best candidate per word pair for consolidated review. See word-preparation-policy.json.

- **REQ-028 (Two acquisition tracks):** Proposed #029 implementation direction: genuine lexical sound familiarization can include nonminimal words, explicitly unscored and clearly separate from controlled minimal-pair tests. Continue positive per-word lexical and phonetic-context evidence. Track unique words, original recordings and controlled pairs separately; no elicited drills or unrelated-sound shortcuts in scored exercises.

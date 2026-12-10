# Prompt #014 — Svarachanam: perceptual loudness investigation and targeted visual polish

Issued 2026-12-10. Agent: Codex. Finite Goal. Audio investigation is the primary task; branding, icon hierarchy and glass-like styling are necessary secondary work. The maintainer likes the direction of the revised prototype and does not want another wholesale redesign.

## 1. Recover the correct working state

Repository: https://github.com/sinethnimsara26/Svarachanam
Verified PR #5 head at issuance: `fe2ba77d9ad901dfb11c585998fc8694c7e03325`, branch `prototype/v0.1-review`.

Fetch once, inspect status and preserve newer legitimate work and local changes. Continue on the current review branch (or a clearly identified successor if already integrated). Never reset to outdated main or overwrite unrelated work. Do not merge, force-push or rewrite history. Do not switch to the instruction archive branch. Follow AGENTS.md, docs/ENGINEERING_CONTRACT.md, RUST_PURITY.md and UI_DESIGN_STANDARD.md, read state/handoff/feedback/issues/decisions, and record Goal #014 and its pinned archive SHA.

### Resource priorities

Devote the majority of the effort to audio. Use existing six Tamil pilot clips plus the separate verification sample; no new corpus acquisition. Reuse the installed FFmpeg, Python scientific stack, Rust, WASM and Selenium. Use independent existing scientific tools for investigation; production domain algorithms must remain Rust-first. Do not migrate unrelated DSP or redo the entire frontend. Search trusted existing project code and established open-source implementations before writing complex algorithms; verify licenses and compatibility. Avoid installing dependencies unless genuinely justified, paid APIs, redundant builds, extensive UI frameworks and repeated polling.

## 2. Reproduce and isolate the reported loudness discrepancy (mandatory)

The maintainer listened to the nasal comparison on the actual local Brave preview and heard the second recording, பணி (paṇi, /ɳ/), as noticeably louder than பனி (paṉi, /n/). Treat this as a genuine perceptual report, not a proof of a particular cause. Do not dismiss it because numeric RMS values match. The aim is to minimize irrelevant loudness cues while retaining natural speech and the acoustic distinctions being taught.

The prior independent GitHub review found these recorded baseline values (not fresh measurements):
| Metric | tam-001 பனி | tam-002 பணி |
| --- | --- | --- |
| Original RMS dBFS | -19.35 | -26.17 |
| Normalized full-clip RMS dBFS | -23.59 | -24.13 |
| Normalized speech-active RMS dBFS | -20.00 | -20.00 |
| Normalized sample peak dBFS | -4.49 | -4.04 |
| Duration s | 0.8705 | 1.0359 |
| Normalization gain dB | -4.24 | +2.05 |

Both clips are from the same documented contributor, and the existing comparison renderer selects normalizedPath with HTMLAudioElement.volume = 0.8 for both. These observations do not establish what the actual browser served or what the human perceived.

Before changing assets:
- Inspect the real files, manifest, processing algorithm (20 ms frames, relative gate -25 dB, floor -70 dBFS, target active RMS -20 dBFS and peak ceiling -1 dBFS) and playback code.
- Verify source and processed SHA-256, format, duration, channel count and decode; remeasure actual WAVs independently of metadata. Determine whether any peaks are ceiling-limited.
- Inspect the localhost listener/process and served directory. Fetch actual HTTP audio bytes, compare hashes against the intended files and check browser cache behavior. In browser automation verify each button requests the expected normalized asset, same gain/volume and rate, no original/normalized mixup, duplicate processing, hidden automatic gain, overlapping audio, stale playback or wrong recording. Audit library, compare and blind paths; distinguish code inspection from actual observed runtime evidence.
- Note device/OS/browser sound enhancements or volume leveling as possible external factors; do not change global Windows, Brave or audio device settings without permission. If direct hardware audition is unavailable, explicitly say so.

## 3. Investigate loudness measurement scientifically, not by guesswork

Do a bounded but substantive research pass. Consult authoritative technical documentation and relevant primary research on perceptual loudness of short speech tokens, speech-active level, frequency weighting and auditory training stimulus control. Useful starting leads: ITU-R BS.1770, EBU R128 / Tech 3341, ITU-T P.56, FFmpeg ebur128/loudnorm documentation, and maintained Rust loudness implementations (e.g. ebur128 ecosystem). Verify current applicability, versions and licenses; do not assume a standard designed for long programme material provides a validated perceptual match for sub-second words. Record exact sources and limitations in SOURCE_REGISTER.md. Limit to focused sources and at most a small number of method candidates.

Compare, for every original and current processed clip:
- Sample peak and true peak where reliably measurable; clipping and headroom.
- Full-clip RMS, existing active RMS, speech-active duration and gate behavior, silence/noise padding, crest factor, short-frame RMS distribution (e.g. median and upper percentiles), intensity envelope and vowel-region energy where defensible.
- At least one frequency-weighted measurement (e.g. K-weighted energy over a justified speech-active interval), and conventional BS.1770/EBU measurement only where valid. Label any nonstandard short-token metric precisely; never call a custom active-window K-weighted metric standards-compliant LUFS.
- If useful, inspect spectral distribution and vowel/context effects; no claims of identifying the actual phoneme or human loudness solely from spectral/formant measurements. Compare the N pair first, L pair second, and all other existing clips for outliers.
- Handle insufficient duration, gating artifacts, silence, non-finite measurements and meter failure explicitly; report unavailable values as unavailable, not zero or fabricated numbers.

Generate a compact machine-readable per-clip audit and a readable table in docs/AUDIO_LOUDNESS_AUDIT.md (or existing equivalent), with method/version, reproducible commands, source hashes, measured values and interpretation. Keep candidate comparisons reproducible. Explain what evidence supports or contradicts the suspected discrepancy. Numerical equality is not perceptual equality. Do not claim that the user's listening report has been disproven.

## 4. Evaluate and implement a justified correction

Use the findings to distinguish a playback defect, stale assets, normalization metric weakness, natural acoustic differences or an unresolved perceptual effect. Fix any demonstrated playback/source/cache issue first.

Compare the current baseline with one or two well-justified alternatives, preferably a constant-gain method using a robust speech-active weighted level estimate. Reuse a vetted implementation if appropriate rather than writing a complex psychoacoustic model. Use gain only, preserving sample order, phonetic duration, spectral ratios, natural dynamics and timing. Use conservative common headroom and peak/true-peak protection; if one clip cannot reach the target without clipping, consider lowering the common target instead of compressing that clip. Avoid excessive boost of quiet/noisy inputs. Never optimize by maximizing a chosen metric at the cost of the actual learning signal.

Proposed acceptance targets for a selected metric: matched-pair level difference at most about 1 dB where feasible; no new clipping and at least -1 dBFS sample peak ceiling, with true-peak safety checked when supported. These are engineering targets, not proof of equal subjective loudness. Report actual measured before/after differences and exceptions. Do not invent a gain adjustment for the retroflex category as a whole or hardcode arbitrary per-phoneme compensation. No compression, limiting that alters dynamics, EQ, denoise, time stretching, trimming of phonetic cues, TTS or modified pronunciation. If the evidence does not justify replacing the existing normalized copies, retain them and provide a reproducible human comparison instead; document why. Do not force a change simply to meet a metric.

If implementing new reusable production normalization math, implement that bounded logic in Rust (native/offline CLI appropriate; no need to move DSP into browser). Use existing vetted Rust dependencies where justified, locked versions, small footprint, focused tests. Python/FFmpeg/Praat are allowed as independent investigative/reference/QA tools and existing acquisition infrastructure; do not grow a parallel permanent Python normalization engine. Do not port the entire existing audio pipeline during this Goal. Clearly document any transitional adapter or exception, parity evidence and debt in RUST_PURITY.md.

If processed assets change:
- Preserve original files byte-for-byte and all original source identifiers. Use reproducible gain-only regeneration from originals, not repeated processing of PCM copies. Avoid double normalization or hidden runtime compensation.
- Update all affected processing parameters, audio metadata, original/processed checksums, provenance, derivative attribution and CC BY-SA obligations, manifests and any machine-readable inventories atomically. Keep original-vs-normalized library functionality.
- Ensure comparisons and blind listening use the same chosen training assets with the same global volume and no answer-specific cues.
- Preserve prior normalized version in Git history and document rollback. Do not duplicate unnecessary binary assets in the committed web distribution.
- Test all actual clips, decoding, silence/corrupt/nonfinite inputs, very short input, integer/float handling where relevant, clipping/headroom, deterministic output, waveform timing and constant-gain invariance within quantization tolerance. Ensure the actual served assets match the new checksums.

## 5. Provide a small local listening review (mandatory)

Human perception is the final check for this complaint, and the agent must not claim it listened if it cannot. Give the maintainer a simple way to compare the two N recordings again under the revised normal comparison view at http://127.0.0.1:8765/. If a new candidate normalization was implemented, make a small temporary local QA page or an existing secondary review affordance for blind/randomized A/B comparison of the baseline and candidate for the same recordings; do not clutter normal learning modes, add appearance presets or introduce an answer-specific volume slider. Keep baseline/candidate identity concealed until feedback is recorded or revealed, prevent overlapping playback, use same output level, provide repeat and equal/louder/quieter/unsure feedback. No automatic mastery or statistical claims from one listener. If unable to provide an A/B tool within scope, provide a simple exact manual review procedure and explain why. Record subjective loudness acceptance as pending the maintainer's response. Native Tamil phonetic label review remains pending separately; no scored eligibility change.

## 6. Secondary task: targeted UI refinements

The maintainer likes the new balanced dark layout and wants to keep its general scale, readability and structure. Address only the following remaining issues; do not restart the design or introduce another theme system.

### Devanagari-only visible branding
- Replace the dual header name with **स्वरचनम्** as the sole visible brand name, rendered as actual Unicode text with appropriate language and font fallback. Keep the neutral English subtitle “Phonetic listening lab” if useful. Retain Svarachanam in repository/package identifiers, document metadata, accessible/searchable English context and filenames. No renaming the repo, no Tamil-specific global branding.
- Keep the current ear-shaped logo; no new image-generation expense unless a genuine asset defect requires a fix. The maintainer has not requested another logo replacement.
- Verify the Devanagari glyphs, final virama, spacing and baseline do not clip at supported sizes.

### Real ICON FIRST hierarchy
- Current code uses .icon width/height 1.06em, so icons technically precede text but lack visual prominence. Make icons meaningful visual anchors, not punctuation.
- Reinspect the Hindi textbook reader's established icon-first patterns and relevant existing Svarachanam SVG symbols. Reuse the existing local icons where good, improve paths/sizing if necessary. For primary navigation and playback, start around 1.5–1.8em or 28–36 CSS px at typical desktop scale, adjusting to actual screenshots; secondary icons may be smaller. These are design starting points, not fixed values. Keep labels clear and bold, icons symmetrical, consistent stroke and visible unclipped boundaries; align icon then label in a deliberate leading layout or icon-led navigation tile. Use accessible names and visible text; no icon-only critical controls. Do not make all buttons or text comically large again.
- Ensure the play/stop/replay and answer controls receive coherent treatment, not just the top tabs. Preserve 56px primary targets where appropriate, keyboard/TV directional focus, and enough content in the normal desktop viewport.

### Glass-like visual refinement and smooth interaction
- Current stylesheet relies mainly on solid charcoal panels and a faint gradient. Improve tangible depth with a calm dark layered backdrop, restrained translucent panel fills or gradients, subtle edge highlights, refined consistent radii, modest shadow separation and smooth hover/active/focus transitions. Keep the established dark palette and strong contrast. A static or modest backdrop blur is optional only if lightweight and demonstrably improves the effect; provide opaque fallback, no heavy full-page blur, animated backgrounds, glare or excessive decoration. Respect prefers-reduced-motion. Maintain readability of native scripts/IPA and secondary labels.
- Apply the effect consistently to top navigation, sidebar, comparison/library cards and blind listening rather than isolated cosmetic patches. Use actual inspected screenshots to judge the difference, not simply assert that CSS contains a gradient. Avoid needless whitespace, scrolling, layout shift and changes to learning workflow.
- Keep a single coherent dark theme and ordinary browser zoom; do not restore the rejected appearance presets. Preserve all existing features, accessibility and WASM ownership.

## 7. Verification and delivery

Run focused audio and browser tests and the relevant existing regression suite once at the end. If Rust changes, run fmt, Clippy and workspace tests; rebuild WASM only if its code/build inputs changed. Validate schemas and metadata, source and asset hashes, playback consistency in library/compare/blind, expected-label gating, no unintended answer leakage, rapid switching, focus and keyboard navigation, contrast/reflow, desktop/mobile/1080p layout. Capture and inspect revised screenshots (especially comparison at desktop and TV dimensions). Test local network-independent operation. Separate actual PASS/FAIL/BLOCKED/NOT RUN. Do not claim physical TV or subjective audio/visual acceptance.

Refresh the existing local preview on Windows, preferably http://127.0.0.1:8765/. Identify the process and served directory before any restart; do not kill unrelated processes or change global settings. Verify a real HTTP response, correct updated assets and browser load, actual Rust WASM invocation and successful playback. Open/refresh Brave if available; leave the local server running. Return the exact clickable URL first. No new ZIP unless actually needed. No user-side commands for routine preview.

## 8. Mandatory records and closeout

Register the audio loudness discrepancy separately with reproduction (N comparison, second clip perceived louder), observed/expected result, evidence and status. Record the new Devanagari-only preference as superseding the dual-name instruction, and the unresolved icon-first/glass-like complaints as follow-ups to FB-015/FB-018, retaining the prior history and allocating unused IDs. Record positive feedback on the balanced dark direction without claiming full accessibility approval. Update the six required per-turn files: CURRENT_STATE.md, DEVELOPMENT_LOG.md, CHANGELOG.md, TEST_RESULTS.md, HANDOFF.md and RUST_PURITY.md; relevant USER_FEEDBACK, KNOWN_ISSUES, DECISIONS, SOURCE_REGISTER, SOURCE_ATTRIBUTION, DATASET_STATUS, USER_REQUIREMENTS, UI_DESIGN_STANDARD and ARCHITECTURE where applicable. Audit the other registers and record no-change where appropriate. Link the loudness audit, measurement method and evidence; record exact code/asset versions, and what remains for human review. Do not store private medical information or private reader assets in the public repo.

Commit/push the scoped work and update PR #5 or the appropriate successor; verify the remote checkpoint. No merge. Final response concise, in this order: clickable local preview URL, loudness root-cause findings and confidence, N-pair before/after measurements and any correction/limitation, how to conduct the human review (A/B link if available), UI changes, actual test results, branch/SHA/PR, screenshot locations and remaining blockers.

## Completion and termination

Finish the actual investigation and justified fix (or documented evidence-based decision not to alter audio), targeted UI refinement, tests, records and verified local preview. The Goal is complete when the maintainer has a usable revision and concrete evidence to judge the loudness issue; subjective acceptance is explicitly pending. Stop after delivering the review checkpoint. Make at most two targeted recovery attempts per external blocker, preserve the strongest valid checkpoint and state unmet conditions. Do not poll or automatically expand datasets, introduce new learning modes, migrate unrelated DSP, regenerate branding or start another phase.

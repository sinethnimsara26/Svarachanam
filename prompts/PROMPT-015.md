# Prompt #015 — Local audio cleanup pilot and genuine SVG verification

Issued 2026-12-10. Finite Goal. ChatGPT has already performed research, direct WAV analysis, repository edits and documentation. Do not repeat this work. Main priority is identifying and removing recording-specific background cues without damaging the phonetic signal. UI work is limited to verifying the already implemented true SVG changes.

## 1. Synchronize and use the existing work

Repository: https://github.com/sinethnimsara26/Svarachanam
Review branch: prototype/v0.1-review
Required base (ChatGPT DEV-009): a87c303d4a9bc7eab7cdd1707cff05de177b1ba0
Fetch and fast-forward safely, preserve any unrelated local changes, and verify this commit or a newer descendant. Read AGENTS.md, engineering contract, state/handoff, docs/AUDIO_EDGE_NOISE_AUDIT.md, docs/AUDIO_LOUDNESS_AUDIT.md and relevant registers. Record this Goal and pinned instruction SHA. Do not merge main, force-push, or switch to the archive branch.

The N pair has equal active RMS but a residual slight loudness difference reported on earbuds. The retroflex token has a recognizable lead-in background cue. ChatGPT independently measured 80 ms more leading sub-gate material, 2.27 dB higher first-200-ms RMS and 7.99 dB higher last-100-ms RMS for the second token. These are energy observations, not verified noise or speech boundaries. Do not redo #014's full loudness audit.

## 2. Establish the useful local toolkit (bounded)

Check existing FFmpeg, SoundFile, SciPy, Parselmouth, Rust and Node. Run the already-authored read-only audit:
`uv run --frozen python scripts/audit_edge_noise.py`
Verify hashes and compare reported values with the prior audit. Add small focused tests of the script (silence, short clips, bad input), fix any bugs only if needed.

Check whether official Praat GUI and Audacity are installed. Install missing ones using official verified Windows packages or winget with minimal user-local scope, no admin bypass, no paid software, no bundled extras; stop if a permission prompt or installation restriction blocks it and document the precise fallback. Verify actual versions and launch/function. Use existing command-line alternatives where possible. Prepare waveform, spectrogram and time annotations for the N pair and remaining pilot recordings; use TextGrid or equivalent machine-readable boundary candidates. Existing tools should cover first-pass analysis. Silero VAD (prefer small ONNX if needed), RNNoise or DeepFilterNet are optional escalation candidates only if clear evidence shows the simple approach is insufficient. Do not install a large ML stack just because it is available; verify licenses, pinned versions, cost and fit. Do not claim GUI listening, human annotation or native review if not performed.

## 3. Candidate cleanup: protect the actual speech

Start with the N pair, then inspect the L pair and remaining two clips for similar cues. Use waveform, wide/narrow spectrograms, energy traces and where appropriate formants to distinguish possible recording noise from speech. Treat initial stop closures, bursts, nasal murmur, low energy consonants, vowel onsets/tails and reverb as potentially relevant; never use an energy gate or VAD alone as a cutter. Preserve all originals and shipped derivatives.

Create a small pilot comparison of current normalized baseline versus conservative candidate(s), **not promoted into the training pack**:
- If boundaries can be justified, standardize only confirmed non-speech padding with short fades and common lead/tail padding. Do not equalize actual word duration. If boundaries are uncertain, preserve a generous protected region or wait for human review. Record proposed bounds in milliseconds and reason/confidence.
- If residual steady background noise overlaps speech and there is a defensible noise-only profile, test at most one restrained profile-based denoising candidate (existing FFmpeg afftdn or Praat), compare removed residue and inspect speech alterations. Do not aggressively gate, EQ, compress, replace voice or use generative reconstruction. Neural enhancement optional only if clearly necessary and bounded; don't use as default.
- For padding-only candidates, verify protected sample region remains unchanged before gain (or expected PCM quantization); for any denoised candidate compare time alignment, duration, F1–F3/intensity/spectral changes where interpretable and flag possible phonetic damage. Do not claim these measurements prove preservation. Recheck active RMS, weighted level where meaningful, peak/headroom, clipping and source/checksums. Use only justified gain adjustments; no category-specific compensation. Keep provenance and CC BY-SA derivative attribution.
- If safe cleanup cannot be established, make the review tool with boundary candidates and existing baseline, report limitations, and stop; do not manufacture results.

Keep research/QA scripts as developer tools; Rust-first for any new production-domain DSP. No production DSP migration in this Goal. Existing Python/FFmpeg may generate isolated QA candidates, not silently become a second permanent training engine. No scored eligibility changes.

## 4. Provide a usable, local listening review

Create a small separate QA page (or secondary review affordance) linked from the local preview, not cluttering the main learning UI. Let the maintainer listen to baseline and candidate for each N token, separately audition proposed leading/trailing removed material at the same safe level, and judge background cues, naturalness, relative loudness and whether speech appears clipped. Randomize A/B presentation where useful and reveal version only after choice; no answer-specific loudness compensation. Use one comfortable playback level, prevent overlap, allow replay and stop. Clear labels, large true SVG leading icons, accessible focus and current dark palette. Do not pretend the user's judgments are native phonetic verification. Keep any experimental files in a review-only location outside registered training packs, with documented provenance; avoid committing redundant binaries if reproducibly generated locally. Provide exact clickable QA link and regular preview URL. Leave server running after verifying the real HTTP/browser response and served bytes. Do not change global Windows/audio settings or kill unrelated processes.

## 5. Verify urgent SVG rule only

ChatGPT has already changed runtime brand/favicon to true SVG and replaced authored select/disclosure chevrons with genuine SVG. Existing controls use the local SVG symbol sprite. Verify every authored icon reference resolves, vector geometry rather than embedded raster or emoji/icon fonts/CSS glyphs, and browser rendering at desktop/mobile/1080p. Preserve native accessibility affordances in forced-color environments. Add a compact automated source/asset guard if appropriate. Do not redesign the interface or motion; FB-029/030 are deferred. The user has not accepted icon hierarchy or animation quality. No new logo generation.

## 6. Closeout

Run relevant targeted tests and one regression pass as feasible. Distinguish actual PASS/FAIL/BLOCKED/NOT RUN. Update six mandatory records and relevant feedback/issues/decisions/sources/attribution, record actual installed versions, candidate parameters, checksums and limitations. Keep KI-006/007 and FB-025/026 open pending human review. Keep broader UI complaints open. Commit and push scoped work, update PR #5 or successor; no merge. Final report: exact local QA and regular preview links first, candidate findings and how to listen, tools installed/verified, actual tests, commit and PR, blockers. Stop once the review is usable or a genuine blocker is documented; at most two targeted attempts per blocker. No polling, next-phase work, new datasets or broad UI redesign.

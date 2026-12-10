# Prompt #016 — Recover incomplete Goal #015; executable phonetic cleanup laboratory and programmatic testing

Issued 2026-12-11. Full replacement Goal, not a preview-launch task. Supersedes Goal #015's execution instructions and all older stop/pause instructions for this assignment. The maintainer reports that Codex stopped after opening the website and explicitly left the cleanup work pending. GitHub PR #5 still points to ChatGPT's DEV-009 commit a87c303d4a9bc7eab7cdd1707cff05de177b1ba0; no subsequent Codex checkpoint is visible. Local partial work may exist. Do not assume it is absent or discard it.

## 0. Mission lock — read before any action

Your only active assignment is THIS numbered Goal #016. Ignore previous goals' completion and stop rules. The user's current instruction authorizes resuming and completing the unfinished audio work. Do not pause merely because the site opens, an installer is absent, a screenshot is captured, or human review will be needed at the end. Do not repeatedly ask what to do. Do not claim a completed Goal if acceptance gates are unmet. A genuine permission, safety, quota or technical blocker may prevent a particular action; record it, use the documented fallback, and complete all independent tasks. If externally interrupted, save a resume checklist without inventing results. Do not start another Goal.

Success is a functioning local phonetic QA laboratory with real review audio, verified toolchain, reproducible analysis and candidate generation, browser-level automated checks, and a published checkpoint. Opening the ordinary preview is only one final subtask, NEVER a success condition by itself.

## 1. Recover the correct source and prove identity

Repository: https://github.com/sinethnimsara26/Svarachanam
Review branch: prototype/v0.1-review
Required baseline: a87c303d4a9bc7eab7cdd1707cff05de177b1ba0 or its verified descendant.
Fetch origin once, inspect status, branches and actual working directory; preserve unrelated or partial local edits. Fast-forward safely, never force/reset/overwrite unrelated work. Resolve only project-related conflicts if necessary. Read AGENTS.md, docs/ENGINEERING_CONTRACT.md, docs/HANDOFF.md, docs/CURRENT_STATE.md, docs/AUDIO_EDGE_NOISE_AUDIT.md, docs/AUDIO_LOUDNESS_AUDIT.md, docs/USER_FEEDBACK.md, docs/RUST_PURITY.md and docs/UI_DESIGN_STANDARD.md. Record #016 and exact archive SHA. Do not switch to instruction archive. Do not redo completed #014/#015 research or SVG edits. Check latest PR and existing local artifacts first; reuse valid evidence.

Mandatory initial log: actual working tree SHA, base ancestry, served directory and existing listener PID, existing candidate files/tools. If server serves old checkout or ZIP, identify it and correct the preview at the end. The old dark/large-text modes were superseded; testing them is evidence of a stale build, not success.

## 2. Permanent no-desktop-control rule and ready tool stack

Use local PowerShell/CMD, Git, Python/uv, Rust and FFmpeg commands directly. No clicking Windows menus, moving pointer, typing into the user's active browser, screen-coordinate automation, personal Brave profile, user documents or unrelated apps. No screenshot-driven PC operation. Browser DOM/locator actions in an isolated automated test browser are permitted and preferred; screenshots as test evidence are permitted. The user's own manual audition remains separate. Return URLs rather than opening personal browser windows. Use loopback preview only; no tunnels/public listeners, remote desktop, unrestricted shell MCP or unrelated access. Retain existing permission boundaries, no admin bypass, no security disablement.

### Ready-to-use terminal checks (PowerShell 5.1+)
Run from actual project root, adapting executable paths only when detected:
```powershell
git status --short
git rev-parse HEAD
git merge-base --is-ancestor a87c303d4a9bc7eab7cdd1707cff05de177b1ba0 HEAD
Get-Command uv,ffmpeg,ffprobe,node,npm,cargo,python -ErrorAction SilentlyContinue | Select-Object Name,Source
ffmpeg -version
ffmpeg -hide_banner -h filter=afftdn
ffmpeg -hide_banner -h filter=ebur128
uv run --frozen python -c "import numpy,scipy,soundfile,parselmouth; print(numpy.__version__,scipy.__version__,soundfile.__version__,parselmouth.__version__)"
uv run --frozen python scripts/audit_edge_noise.py
```
If missing dependency, reuse existing bootstrap and only repair relevant package; inspect each exit code. Use UTF-8 JSON and avoid shell interpolation of untrusted text. Record exact versions. FFprobe command for a specific trusted path:
`ffprobe -v error -show_streams -show_format -of json INPUT.wav`.
FFmpeg decoding/metering:
`ffmpeg -hide_banner -i INPUT.wav -af ebur128=peak=true -f null -`.
Use scripts and machine-readable output, not desktop UI.

### Scientific toolkit
Required working tools: FFmpeg/FFprobe, NumPy/SciPy, SoundFile, Praat/Parselmouth, and a working browser test runner. Check optional official Praat Windows CLI and Audacity distribution; install missing useful packages via verified upstream release or exact winget package discovered with winget search/show, user-scope where supported. Do not guess package IDs, download arbitrary installers, elevate or bypass prompts. Praat supports command-line scripts: official https://praat.org/manual/Scripting_6_9__Calling_from_the_command_line.html and https://praat.org/download_win.html. Existing Parselmouth is a sufficient non-GUI Praat analysis fallback. Audacity is optional for the user's future manual residue audition, not a requirement to automate its GUI. Record installed/available/blocked/unneeded separately.

For independent activity estimates, use a pinned official Silero VAD ONNX model with CPU onnxruntime if needed (https://github.com/snakers4/silero-vad); use a 16 kHz analysis copy and map times to original 44.1 kHz. Treat VAD as approximate, never a trim boundary. Reuse existing packages; no Torch/GPU stack by default. If overlapping stationary noise merits a second method, use existing afftdn (https://ffmpeg.org/ffmpeg-filters.html) or Praat noise removal. Optional escalation RNNoise or DeepFilterNet only if justified by concrete failed simpler trials; verify upstream, model license, checksum, supported sample rates and offline CPU usage. Do not download a giant model collection. Do not use generative speech reconstruction.

## 3. Scoped MCP and headless browser test setup (mandatory attempt, nonblocking fallback)

Use official Microsoft Playwright MCP, preferably existing configured instance if safe, plus existing Selenium/ChromeDriver and scripted HTTP checks. Do not install many overlapping third-party MCPs merely to increase tool count. No filesystem MCP with unrestricted disks, shell proxy, browser extension attached to personal sessions, debugger attached to existing Brave, cloud audio upload or third-party telemetry.

Official docs checked 2026-12-11:
- https://developers.openai.com/codex/mcp/ (redirects to current ChatGPT Learn MCP setup; CLI supports codex mcp list/add).
- https://github.com/microsoft/playwright-mcp (supports headless, isolated browser profiles and allowed origins; explicitly not a security boundary).
- https://github.com/microsoft/playwright-mcp/blob/main/README.md
Use official npm package @playwright/mcp, resolve exact stable version and inspect npm registry metadata/repository/license before installation. Pin it; never use @latest in durable config. Reuse existing browser binaries (Edge channel or Chrome) and no redundant download unless required. Example terminal preflight:
```powershell
Get-Command codex,npx.cmd,npm.cmd -ErrorAction SilentlyContinue
codex mcp list
npm.cmd view @playwright/mcp version repository.url license dist.integrity --json
```
For trusted project-local configuration, inspect existing .codex/config.toml, preserve other entries. Use supported project configuration, not global account changes; if project config cannot be loaded or would require trust approval, don't alter approval rules. Example template (substitute verified literal VERSION and available browser channel; check pinned package --help first):
```toml
[mcp_servers.svarachanam_browser]
command = "npx.cmd"
args = ["-y", "@playwright/mcp@VERSION", "--headless", "--isolated", "--browser", "msedge", "--allowed-origins", "http://127.0.0.1:8765;http://localhost:8765"]
```
Prefer a locked project-local installed executable if convenient. Use stdio, no HTTP MCP listener, no --no-sandbox, unrestricted file access, storage state import, extension or personal profile. Treat origin allowlist as an accidental-navigation guard only; enforce client permissions, test only loopback and use request interception in automated tests to block non-loopback requests including redirects. Do not add secrets/config with personal paths to public Git. Document setup, exact version and removal/disable instructions. Verify tool discovery and an actual navigate/DOM/network or screenshot call if MCP becomes available in this session. If client requires new session or approval, record configuration status accurately, continue now with existing Selenium or direct Playwright CLI/test runner. Do not stop or ask user to restart merely for MCP. No custom audio MCP required; direct CLI is more efficient and testable. Optional developer-only read-only MCP wrapping fixed project audit commands may be considered later, not build now. Record permanent CLI/headless-first policy in AGENTS/ENGINEERING_CONTRACT and feedback/requirements/decisions (unused IDs).

## 4. Actually produce audio diagnostics and real candidates

Scope: existing six Tamil pilot clips, prioritized பனி tam-001 and பணி tam-002, then பல்லி/பள்ளி and two unmatched tokens. No new dataset. ChatGPT's edge audit already found 240/320 ms first gated frames, 2.27 dB first-200-ms difference and 7.99 dB last-100-ms difference. These are not speech boundaries. Run independent local audit once. Verify actual original and normalized hashes; never alter originals or shipped normalized assets in this Goal.

Implement a reproducible developer QA generator, reuse existing processing and audit modules. Generate per-token waveform, spectrogram (wide/narrow or equivalent), energy trace and where interpretable pitch/formants, estimate possible non-speech spans; output JSON or TextGrid with time intervals, rationale and confidence. Label machine estimates explicitly. No fabricated listening or annotation. Do not call sub-gate material confirmed noise. Protect possible stop closures, bursts, nasal energy, breath, quiet onset and decay. Compare signal and background characteristics of the N pair.

For both N clips create actual experimental audio, not numerical predictions only:
- Baseline: exact shipped normalized audio.
- Candidate A: conservative edge-only cleanup using generous protected speech region selected from independent waveform/spectral evidence. Short ramps outside protected region, consistent silent padding if defensible. Keep all protected samples byte-identical before any documented global gain (or quantization-equivalent). Do not cut at activity threshold or force equal word lengths. If bounds uncertain, produce a clearly labeled non-promotable diagnostic candidate using only very conservative edge treatment, or expose adjustable proposed boundary and generate preview from it; never mark it safe solely from an algorithm.
- Candidate B (if evidence supports): restrained noise-profile reduction using confirmed or provisionally identified noise-only region, with small reduction e.g. 3–6 dB starting point and explicit parameter logs. Use FFmpeg afftdn or equivalent trusted tool. Do not copy a 400 ms profile from docs into a short word; it might contain speech. If no defensible profile, skip B and explain. Export removed edge segments/residue at original comparable gain, no boosted surprise. Verify timing, peaks, clipping, active RMS/K-weighted where meaningful and alignment. For candidate B inspect spectral/formant change and residue, not just SNR; never claim objective proof of phonetic preservation. Use gain-only correction where justified, no category gain hack, compression, pitch shift, time stretch, broad EQ or synthesis. Preserve natural acoustic cues.
- If actual cleanup cannot be justified automatically, STILL create the baseline review and a boundary audition tool with editable proposed boundaries and generated review-only edge candidates clearly flagged experimental. No production promotion without human review. Do not silently omit all useful artifacts or claim audio fixed.

Use original sample rate, preserve attribution, document method/parameters, version, source and derivative SHA-256, sample indices and all actual measurements. Use safe relative paths, no arbitrary execution from manifest, no overwrite of originals. Candidate files stay outside registered training pack (local generated ignored review directory under web/qa/ is acceptable). Commit reproducible code/metadata and documentation, not giant binaries. Human verification/score restrictions unchanged. Review-only scientific tooling may use Python; production algorithms remain Rust-first and debt documented.

## 5. Build the actual local QA page, not just a report

Required stable route: http://127.0.0.1:8765/qa/ (or explicitly documented equivalent). Link from main preview using a small secondary SVG-led QA link; do not redesign main UI. Create a functional offline page using current dark palette, readable balanced text and true SVG icons. For both N words, expose baseline versus candidate A, candidate B if present, original reference and removed edge/residue where available; allow replay/stop, prevent overlap/stale playback, equal global output gain, randomized A/B version order (no answer leak in visible text/accessible name until reveal), reveal mapping and record local feedback (noise, loudness, naturalness, clipped/unsure). No score or native-phonetic validation claim. Add compact waveform or spectrogram plots with proposed protected region and human-readable timing. If boundary uncertainty prevents fixed cleanup, provide boundary review with numeric inputs or clear controls, regenerate offline with a documented command or safe in-browser preview. No arbitrary shell endpoint or API; static local files preferred. Review-only candidates must be clearly separated from actual training stimuli. No new theme modes. Do not demand user feedback before delivering the functioning page.

## 6. Programmatic testing and genuine SVG

Reuse Python Selenium existing test suite; add targeted tests for QA generation and QA page. Execute CLI checks, then isolated headless browser. Tests: original/shipped hashes unchanged, real generated candidate(s) differ as intended, PCM decode/no clipping, protected region preservation for edge-only, malformed input and invalid bounds rejected, JSON strict and provenance present; candidate/edge audio served and decoded, A/B mapping hidden until reveal, stop/replay/rapid switch, feedback, keyboard focus, mobile/desktop/TV overflow, no external requests or errors. Verify real WASM initialization and all three ordinary activities still function. Verify all authored SVG references, actual vector paths no embedded raster, brand/favicon, controls and chevrons from DEV-009; add compact automated guard. Native browser accessibility indicators exempt. Broad icon hierarchy, clunkiness and animation deferred. No new logo or UI redesign. Run relevant regression suite once and Rust tests only if Rust touched. Use headless screenshots or DOM evidence, not desktop interaction.

## 7. Delivery gate (must check every box before declaring completion)

A. Verified tool inventory and successful local audio audit.
B. Actual local diagnostics and experimental audio candidates or explicit documented reason with functional boundary audition fallback.
C. Working local QA route with real playable comparison/review material (not a static screenshot or the ordinary preview).
D. Actual headless browser and HTTP checks of that exact route and current served files; programmatic MCP setup attempted and result recorded, fallback tested if unavailable.
E. SVG changes verified; originals, shipped training audio, WASM/eligibility preserved.
F. All six mandatory records plus relevant registers updated; record aborted Goal #015 and new programmatic-only policy. Report genuine PASS/FAIL/BLOCKED/NOT RUN; no false closure. Keep audio/noise and deferred UI complaints open pending maintainer review.
G. Commit/push scoped changes to review branch, update PR #5 or successor, verify remote SHA. No merge or force-push.
H. Identify correct preview process/root, refresh only the project listener if needed using command line; leave loopback server running. Provide exact clickable QA URL and ordinary preview URL. Do NOT open or manipulate the user's personal desktop.

Before stopping, check A–H explicitly. If any independent task remains feasible, do it. Only stop after the full review deliverable is ready, or a concrete external blocker remains after at most two targeted recovery attempts with partial work preserved. Do not pause just because user listening is pending; human review is the NEXT step after this Goal. If usage limit interrupts, checkpoint and resume the same checklist on next authorized execution. Never claim Goal achieved for launch-only work.

Final concise report: QA URL FIRST, current code SHA/PR, tool versions and MCP actual status, candidates produced and how to compare, measurements/limitations, tests, checklist A–H and any genuine blocker. Then STOP. No next assignment polling.

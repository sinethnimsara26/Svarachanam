# Known Issues

DEV-029 / FB-053: the user's saved #028 pop flag remains open and unidentified without an explicit export. No old clip was repaired or reprovisioned based on the screenshot.

DEV-027 tests DFN3 and adeclick on retained Marathi: no evidence the reported KI-012 pop was removed; the compound remains flagged. Reported drill pops (FB-052) are archive calibration evidence only, not automatic repair targets. KI-007/010/011 and RP-001 remain open.

**KI-012 (Open; FB-051):** Marathi compound pair intermittent popping and uncertain final vowel quality. Whole-clip Rust/FFmpeg analysis did not isolate a repairable click; reprised source and preferred are aligned, final vowel periodic. Await listening evidence; see [DEV-025](NASAL_027_DELIVERY.md). KI-007/010/011 unchanged.

DEV-024 does not close KI-011 or establish true-peak parity; see [delivery](NASAL_026_DELIVERY.md). Prior Tamil tail version remains unaccepted.

Maintain stable `KI-XXX` identifiers. Never delete closed issues; mark them `Resolved` with verification evidence.

| ID | Status | Severity | Summary & Mitigation |
| :--- | :--- | :--- | :--- |
| **KI-001** | Open (Sandbox Limitation) | Low | **Chromium enterprise policy blocks `http://127.0.0.1` inside the Gemini remote sandbox.** `tests/test_browser_e2e.py` automatically detects `"This page is blocked"` and falls back to `file://` with `--allow-file-access-from-files`. Does not affect standard Windows/Linux developer machines. |
| **KI-002** | Open (Dependency Warning) | Low | **`pydub 0.25.1` emits a Python `DeprecationWarning` for `audioop` (removed in Python 3.13).** Currently runs cleanly on Python `3.11.2`. For Python 3.13+ compatibility in future phases, prefer `soundfile` + `scipy` + `ffmpeg` over `pydub`. |
| **KI-003** | Open (Sandbox Environment) | Low | **Container `BASH_ENV` profile resets working directory on sub-shell `bash` invocation.** When invoking `bash scripts/bootstrap.sh` inside the Gemini sandbox, unset `BASH_ENV` (`unset BASH_ENV && bash scripts/bootstrap.sh`) or execute from the repository root with `BASH_ENV=""`. Does not affect standard Linux/Windows shells. |
| **KI-004** | Open (Optional Tool) | Low | **`sox` is not installed in the unprivileged sandbox** (requires system package manager privileges). All Phase 00B/01 audio needs are covered by `ffmpeg`, `ffprobe`, `soundfile`, `scipy`, and `praat-parselmouth`. |
| **KI-005** | Open (Acceptance) | Low | **Physical TV and assistive-input acceptance pending.** Review the single dark Goal #013 interface on the intended display and remote setup for comfort, distance readability and navigation. See FB-011 and FB-013 through FB-018. |
| **KI-006** | Open (Perceptual review) | Medium | **N-pair perceived loudness differs.** Compare /n/ and /ɳ/ on the local preview and play the two cards at fixed volume. File integrity and equal playback settings passed. The perceptual cause remains unconfirmed. See FB-020 and the [audit](AUDIO_LOUDNESS_AUDIT.md). |

| **KI-007** | Open (Stimulus quality) | High | Recording-specific background/edge timing may reveal answers independently of phoneme. FB-026; [edge audit](AUDIO_EDGE_NOISE_AUDIT.md). Confirm speech bounds and audition candidates before promotion; keep unscored. |

KI-006/007 remain open after DEV-010. The [review-only trials](AUDIO_EDGE_QA.md) allow audition of both baselines, candidates and residues. No inference of perceptual loudness matching, native-phonetic preservation or scored eligibility has been made.

DEV-011: initial maintainer audition reports substantial improvement in background sound, with minor residue. No final loudness verdict, per-token revealed preference, or confirmation that removed residues contain no speech. Keep KI-006/007 open; next gate is residue audition and review-only cross-token comparison, followed by bounded cleanup expansion if accepted.

DEV-012 correction: FB-032 favorable review was retracted; FB-033 reports the retroflex cue persists. KI-007 remains open at high priority. The exact version played is not established. QA usability defect: same-token A/B was mistaken for cross-token comparison (FB-034); fix before gathering further acceptance evidence.

KI-007 remains open after Goal #017. Suspected early and late regions are described in the [fine-time audit](AUDIO_EDGE_QA.md#goal-017-investigation). The unchanged interior can be auditioned with exact start/end times from the current or edge-only version. The audible cue and its source are still unconfirmed.

DEV-014: FB-035 rejects the edge-only method as ineffective for the audible retroflex background cue. Keep KI-007 open. Stronger review-only full-recording FFT and offline enhancement trials planned; exact event remains unconfirmed. No training promotion.

KI-007 remains open after Goal #018. The edge-only method failed the maintainer's comparison. The [new trials](AUDIO_DENOISE_TRIALS.md) use stronger treatment and may alter speech. Acoustic changes alone do not establish that the recognizable cue is gone.

| **KI-008** | Withdrawn / unconfirmed (#020; historical report below) | High | Reported left/right presentation imbalance in newer QA trials (FB-037). Goal #018 reports mono PCM16 candidates; QA source uses a common gain and direct destination connection, no explicit pan. Actual device output and rendered L/R equality not independently tested. Verify source, HTTP bytes, decoded channels, isolated stereo rendering and device-path comparison. No arbitrary balance correction. |

DEV-016: DeepFilterNet 3 is the user's closest audible improvement so far, but the cue persists. KI-007 remains open. Separate the playback-channel investigation from noise suppression before further trials.

KI-008 remains open after a digital pass. All tested QA stereo renders had identical non-silent L/R samples and the unmodified learning player was confirmed at volume 0.8. The physical output path has not been measured. KI-007 remains open pending review of the final 18/30/45 dB comparison.

| **KI-009** | Repair verified in isolated Chrome and playback confirmed by maintainer (#024) | High | FB-041: #022 displayed loading indefinitely with old QA controls. Browser-cache test reproduced #022 HTML using cached #019 JS, not proof of Brave's exact state. Versioned module/style URLs and QA HTML revalidation, bounded validated manifest and retry. `python -m pytest -q --tb=short tests/test_replacement_qa.py` passed fresh/upgrade/reload, playback and fault recovery (Windows/headless Chrome). |

| **KI-010** | Review pending | Medium | FB-045: retroflex perceived louder on gain-only replacements. Screenshot: கனி/கணி at Matched. Cross-check shows existing active RMS equal and K-weighted energy favors ordinary, so cause/subjective equality unknown. Goal #024 adds common K-target auditions; see [exact tests and evidence](AUDIO_REPLACEMENT_CLEANUP.md). |

| **KI-011** | Open; partial audition only | High | FB-047: K-like ending in 45 dB தினை / திணை. Source-supported late ordinary event attenuated in a separate candidate; uncertain earlier or retroflex features preserved. No demonstrated digital playback end discontinuity. Listen for exact cue before further edits. [Evidence](AUDIO_QUALIFICATION.md). |

DEV-022: KI-007 and KI-010 stay open. FB-046 is scoped positive initial-air feedback, not proof of complete cleanup, perceived level match or native acceptance.

DEV-021 (#024): KI-007 remains open. Maintainer notes relative source improvement but starting air remains (FB-043/044). No candidate accepted as free of identifiable cues. FB-041 user observed playback works; no UI accessibility acceptance implied.

DEV-019 (#022): KI-007 remains open despite the replacement shortlist; the original cue has not been shown absent and the new pair is not accepted. KI-008 remains withdrawn/unconfirmed per #020; no further stereo troubleshooting.

DEV-018: FB-038 reports that the DFN3 45 dB candidate is the best so far but still gives away the retroflex word by a residual background cue. KI-007 remains open; proposed next step is replacement recording research and matched-pair audition, not another strength sweep. KI-008: FB-037 was withdrawn in #020; no project-side digital imbalance demonstrated by #019. Preserve channel guard; no further stereo troubleshooting solely for the withdrawn report.

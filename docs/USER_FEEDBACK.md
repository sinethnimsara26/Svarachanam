# User Feedback Log

**FB-053 (Goal #029):** user reported one saved popping flag in #028; exact token/time and export were not supplied. No profile inspected; unresolved. Responded to the request for new real words with 22 playable unscored familiarization recordings, not new controlled pairs. [Evidence](NASAL_029_DELIVERY.md).

**FB-052 (Goal #028):** user rejects elicited syllables in default word review and reports K-like pops in many dental drill recordings, without exact times. Lexical-only queue verified; old drill audio preserved, not repaired. Default restoration executed for retained Marathi; click ambiguity remains open. [Evidence](NASAL_028_DELIVERY.md).

**FB-051 (Goal #027; open):** User found both #026 pairs fairly good, but heard intermittent K-like popping in the second pair (not only at the end) and an O-like vowel after the final K in both Marathi words. No specific timing or local accept entry inferred. [Investigation](NASAL_027_DELIVERY.md) supports final vowel presence, not quality; the conservative trial did not establish a repair. Requested recording-led Devanagari and a larger review batch (REQ-024/025).

Maintain stable `FB-XXX` identifiers. Never mark a feedback item resolved without recording verification evidence in `docs/TEST_RESULTS.md`.

| ID | Date | Status | Feedback / Directive | Action Taken & Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **FB-001** | 2026-12-09 | Implemented & Verified | Adopt multi-agent workflow (Gemini Task Mode, ChatGPT, OpenAI Codex, Google Antigravity) with GitHub as permanent source of truth. | Created `AGENTS.md`, `CONTRIBUTING.md`, full `docs/` state structure, and `docs/GITHUB_INTEGRATION.md`. |
| **FB-002** | 2026-12-09 | Implemented & Verified | Keep reusable dev tools separate from project dependencies and provide reproducible Linux + Windows bootstrap scripts. | Installed reusable tools under `$HOME/.local/`; created `scripts/bootstrap.sh`, `scripts/bootstrap.ps1`, `scripts/check-environment.py`, `uv.lock`, `package-lock.json`. |
| **FB-003** | 2026-12-09 | Implemented & Verified | Establish a credential-free Git bundle fallback and document free-tier audio storage before Phase 01 dataset acquisition. | Verified Git bundle round-trip and documented Windows PowerShell import/push steps and storage tiers. |

| **FB-004** | 2026-12-09 | Accepted | Rename PhonoLab to Svarachanam, develop publicly, and proceed step by step. Minimize repeated manual handoffs; consider the previous Windows runner workflow when useful. | Public repository created and initial history published; current project identifiers renamed. Gemini write path and Windows runner status remain pending. |
| **FB-005** | 2026-12-10 | Accepted | Prioritize Codex while its allowance is available. Minimize tokens, repeated investigation, dependency installation, file churn, and reporting. | Recorded as ADR-008 and applied to the bounded Phase 01A pilot. |
| **FB-006** | 2026-12-10 | In progress | Make the production backend Rust-first; maintain a Rust purity audit. | Pack validation and eligibility verified in Rust, CLI and WASM. Browser loader and audio DSP migration remain open. See REQ-011, ADR-009, ADR-012 and RUST_PURITY.md. |
| **FB-007** | 2026-12-10 | Accepted | Make UI low-vision and TV-focused, following established language-reader design principles. | Standard defined; UI implementation and distance usability not yet verified. See REQ-012, ADR-010. |
| **FB-008** | 2026-12-10 | Accepted | Maintain strict per-turn complaint, development, source, reasoning, testing and handoff records; minimize credit usage. | Contract and registers defined; future compliance to be verified. See REQ-013, ADR-011. |
| **FB-009** | 2026-12-10 | Implemented awaiting review | Establish the first Rust workspace for validated packs and evidence-based stimulus eligibility while preserving the Phase 01A player and dataset. | DEV-003 records native and WASM checks, existing regressions and review dependency. See ADR-012. |
| **FB-010** | 2026-12-10 | Implemented awaiting review | Deliver a directly runnable Windows prototype with low-vision/TV layout, Rust WASM, library, comparison and unscored blind listening. | DEV-004 and ADR-013. Packaged browser workflows verified. Human auditory and physical TV acceptance remain open. |
| **FB-011** | 2026-12-10 | Implemented awaiting user verification | The light v0.1 prototype caused visual discomfort. A fresh launch should use Dark and large text, with optional Light and extra-dark Night. Text, icons, focus and controls should be easier to see at a distance. | DEV-005 and ADR-014. Reproduce from a fresh extracted ZIP and review comfort and readability on the intended display. |
| **FB-012** | 2026-12-10 | Implemented | Review the latest prototype directly in Brave and reuse a stable localhost address in future batches. | DEV-006. Preview launched from the review checkout at port 8765. |
| **FB-013** | 2026-12-10 | Implemented awaiting user verification | Goal #013: competing appearance presets distract from practice. Use one comfortable dark interface with browser zoom. | DEV-007, ADR-016. Legacy preferences are ignored. |
| **FB-014** | 2026-12-10 | Implemented awaiting user verification | Goal #013: typography and controls were disproportionately large. Balance readable text with navigation and playback visible on typical desktop screens. | DEV-007, ADR-016. |
| **FB-015** | 2026-12-10 | Implemented awaiting user verification | Goal #013: the visual hierarchy and surface treatments needed refinement. | DEV-007. Compact header, activity tabs and softly layered charcoal panels. |
| **FB-016** | 2026-12-10 | Implemented awaiting user verification | Goal #013: replace the rejected bar-chart-like icon. | DEV-007, SRC-009. Original listening mark used for the header and favicon. |
| **FB-017** | 2026-12-10 | Implemented awaiting user verification | Goal #013: remove Tamil-specific product branding and show the name स्वरचनम् alongside Svarachanam. | DEV-007, ADR-016. Language-specific names are retained inside packs. |
| **FB-018** | 2026-12-10 | Implemented awaiting user verification | Goal #013: make activity, playback and review controls icon-first with visible labels. | DEV-007, SRC-009. |
| **FB-019** | 2026-12-10 | Implemented | Goal #013: make reuse-first, license-aware engineering a permanent rule. | DEV-007, REQ-014 and ADR-015. |
| **FB-020** | 2026-12-10 | Open, awaiting listening review | In the N comparison, பணி was perceived louder than பனி. Aim for comparable presentation without altering speech cues. | KI-006, ADR-017. [Measured audit](AUDIO_LOUDNESS_AUDIT.md) found no digital routing fault. |
| **FB-021** | 2026-12-10 | Implemented awaiting review | Use स्वरचनम् as the sole visible brand name. | ADR-018. Browser title retains Svarachanam. |
| **FB-022** | 2026-12-10 | Implemented awaiting review | Goal #014 follow-up to FB-018. Make leading icons more prominent across primary, playback and answer controls. | DEV-008. |
| **FB-023** | 2026-12-10 | Implemented awaiting review | Goal #014 follow-up to FB-015. Refine layered glass-like surfaces and interaction feedback. | DEV-008. |
| **FB-024** | 2026-12-10 | Noted | Keep the direction, scale and structure of the balanced dark design. | Goal #014. Display comfort remains open. |

| **FB-025** | 2026-12-10 | Open | Earbud review: retroflex N still slightly louder, though less striking than initially (follow-up FB-020). | Independent edge audit; KI-006 remains open. |
| **FB-026** | 2026-12-10 | Open | Background sound at the start of retroflex N gives the recording away. Clean nuisance cues before expanding training. | KI-007; experimental cleanup and residues available. Maintainer audition pending. |
| **FB-027** | 2026-12-10 | Accepted | ChatGPT must perform repository-side research, implementation and documentation where feasible; reserve Codex for local execution and remaining work. | ADR-020; DEV-009. |
| **FB-028** | 2026-12-10 | Implemented awaiting verification | Every authored website icon must use true SVG geometry, including the brand and control indicators. Urgent. | REQ-016; brand, favicon and chevrons passed source checks and isolated browser checks. Hands-on appearance pending. |
| **FB-029** | 2026-12-10 | Implemented / review pending | UI still feels clunky and not icon-first; follow-up to FB-022/023. | DEV-024 shared icon/label hierarchy, focused batch UI and responsive browser checks; maintainer judgment pending. |
| **FB-030** | 2026-12-10 | Implemented / review pending | Animations feel poor and need improvement later. | DEV-024 restrained 150 ms transitions and reduced-motion guard; maintainer judgment pending. |

| **FB-031** | 2026-12-11 | Implemented | Goal #015 ended after launching the normal preview. Goal #016 requires executable cleanup trials, a testable listening lab and CLI/headless-only delivery. | REQ-019, ADR-021, DEV-010. |

| **FB-032** | 2026-12-11 | Retracted; see FB-033 | Goal #016 experimental cleanup removes most audible background cues; a small amount remains. The listener cannot reliably distinguish the compared sounds yet. | DEV-011; informal review, not a native phonetic judgment or per-token recorded A/B result. KI-006/007 remain open. |

| **FB-033** | 2026-12-11 | Open; corrects FB-032 | Maintainer retracts favorable cleanup conclusion: mistook randomized A/B versions of one word for two different N phonemes. On listening to the retroflex token, the original recognizable background cue clearly remains. No reliable conclusion about N discrimination or comparative cleanup acceptance can be drawn from FB-032. | DEV-012; KI-007 open; exact variant and time of noise not yet established. |
| **FB-034** | 2026-12-11 | Implemented awaiting user verification | QA interface is confusing: make the difference between cross-word phoneme comparison and same-word processing comparison unmistakable, with directly labeled controls and simple review flow. | Goal #017 separates different-word playback from same-word version review and adds timed retroflex localization. |

| **FB-035** | 2026-12-11 | Open; edge-only treatment rejected | With the corrected QA interface, maintainer compared current normalized and edge-only options; both sound identical to them and background cue persists. Requests stronger noise reduction. | DEV-014, KI-007; no accepted cleanup; Goal #018. |

| **FB-036** | 2026-12-11 | Open; partial improvement | DeepFilterNet 3 came closest to removing the reported background cue, but some remains audible. No candidate accepted for production. | DEV-016; KI-007 remains open. |
| **FB-037** | 2026-12-11 | Withdrawn; see #020 | Newer QA trials reportedly sound left/right imbalanced; earlier versions did not produce the same reported effect. Exact variant scope and affected side not established. Investigate file channels and playback routing before any compensation. | DEV-016; KI-008. |

| **FB-038** | 2026-12-11 | Open; strongest trial still has nuisance cue | Maintainer compared the two N words with DFN3 45 dB selected. Reports it is the best noise reduction so far, but faint background noise remains identifiable on the retroflex token relative to the ordinary token. | DEV-018; KI-007 remains open; no production acceptance. |
| **FB-039** | 2026-12-11 | Accepted for experiment | Pi replaces Codex as the local execution agent; use GPT-6.2 Sol low effort, authenticated Git/GitHub CLI, and the existing numbered prompt archive. Preserve credit-aware workload split. | Goal #021 launch observed by maintainer; see DEV-019 and PR #5 for the Goal #022 checkpoint. |
| **FB-040** | 2026-12-11 | Implemented awaiting listening review | Goal #022: stop further denoising and deliver cleaner-source matched recordings for audition, Tamil first. | DEV-019: two provisional licensed Tamil pairs available; no claim of cleaner playback or native acceptance. FB-038/KI-007 remain open; see [pilot](AUDIO_REPLACEMENT_PILOT.md). |

| **FB-041** | 2026-12-11 | Verified by maintainer in #024 | Launched `/qa/#replacement` stayed on “Loading local replacement recordings…” while old DFN3 controls appeared. | KI-009, DEV-020. Matching stale-module symptom reproduced in controlled Chrome cache; corrected upgrade verified programmatically and maintainer subsequently played the replacement recordings. |
| **FB-042** | 2026-12-11 | Implemented; awaiting maintainer verification | Long Audio QA lab was cluttered and hard to understand. Request one-screen, icon-first low-vision listening with Advanced separate. | REQ-021, DEV-020. Scripted viewport, focus and playback checks passed; visual comfort and TV use not user-verified. |

| **FB-043** | 2026-12-11 | Positive comparison; not acceptance | Replacement recordings lack the sharp voice-like cue heard in the old retroflex. | Goal #024; exact per-pair preference and native verification not established. |
| **FB-044** | 2026-12-11 | Implemented awaiting listening review | Some breathing or air remains at the start of both words. | Goal #024, KI-007; DFN3 30/45 dB reduces early-window energy, not a verified noise-only region. |
| **FB-045** | 2026-12-11 | Implemented awaiting listening review | The retroflex sounds louder. Screenshot showed கனி/கணி at Matched; impression not independently reproduced. | Goal #024 and KI-010; K-weighted matching metrics are not perceptual acceptance. |

| **FB-046** | 2026-12-11 | Positive audition; scoped | DFN3 45 dB removed audible initial air/breathing in the auditioned recordings. Screenshot: தினை / திணை. | Goal #025. Not all pairs, noise types, or loudness verified. |
| **FB-047** | 2026-12-11 | Open; partial review candidate | Both auditioned words have a K-like ending pop. Exact sample/time and cause unknown. | KI-011: source-supported late event on ordinary treated for review, retroflex preserved. |
| **FB-048** | 2026-12-11 | Conditional; not accepted | Removing the ending pop would make these recordings suitable for the maintainer's listening needs. | No repaired listening, native-label or scoring acceptance yet. |
| **FB-049** | 2026-12-11 | Pilot implemented | Request Rust-first batch qualification instead of personally checking every token, and direct GitHub agent exchange. | REQ-022/023: executable pilot and asynchronous outboxes; calibration and native sampling remain open. |

FB-025/026 remain open for actual listening. See [the QA procedure](AUDIO_EDGE_QA.md). FB-028 source and browser checks are recorded in TEST_RESULTS; hands-on appearance remains pending. FB-029/030 remain deferred.

FB-035 remains open. Goal #018 supplies moderate FFT, strong FFT and DeepFilterNet 3 for both N recordings and signed residues. Await listening review of the newer candidates; the rejected edge-only comparison is retained as a reference.

FB-036 remains open; FB-037 is withdrawn per #020. Goal #019 delivers actual 30 and 45 dB alternatives and a centered reference plus route comparison. The tested app graph showed no digital imbalance. Listener balance and the outcome of the acoustic comparison remain for review.

| **FB-050** | 2026-12-11 | Accepted direction; implementation pending | User will personally review first few dozen recordings until pipeline matures; minimize repeated rounds and deliver finished candidates together. Expand dental vs retroflex N, display extended Devanagari across languages, complete deferred UI polish. | REQ-024/025; Goal #026 preparation. |

### Goal #028 correction (2026-12-11)
- User rejects #027 default queue dominated by elicited syllables instead of real words (18/19 new pairs). Exclude them from word counts and review; preserve archived material. User reports K-like pops in many dental syllable recordings (exact hashes/times not supplied). Requests proven background/air cleanup and pop checks by default, not gain-only. REQ-026/027. Direct default-view filter added; local verification pending. No claim audio repair.

### Goal #029 (2026-12-11)
- User dissatisfied that #028 delivered only three retained word pairs and zero newly acquired audio. User flagged a popping issue in the local review interface (screenshot: 1/3 reviewed, 1 flagged; exact row, token, hash and time unknown). Do not guess or read personal browser profile. Use user-exported review JSON if provided; retain open defect. Priority is new genuine word examples in a single review, not another search-only or old-clip-only batch.

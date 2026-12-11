# Development log (append-only)

One compact entry per development turn. Do not rewrite prior entries. Suggested fields: date/turn ID, agent, branch/base, request/linked IDs, changed files and outcome, tests and blockers, all-register review, next exact action. Use stable DEV IDs. No private chain-of-thought or transcript copies.

## DEV-001 — 2026-12-10 — Engineering standards
- Agent: ChatGPT; base: ea84b74cc4ea4ef1febc268595ab38529a46827b; branch: policy/rust-first-accessible-development.
- Request: REQ-011, REQ-012, REQ-013 / FB-006, FB-007, FB-008; Rust-first production core, TV/low-vision interface and strict continuity records.
- Work: establish engineering contract, Rust ownership audit, UI standard, source register and development log; link rules from AGENTS and record requirements/decisions/feedback.
- Evidence: inspected existing GitHub documents and last checked main commit; documentation-only change, runtime tests not run. Phase 01A is running independently; this policy does not claim its implementation complete.
- Register review: new standards and relevant requirements, decisions, feedback, source index and log updated; existing dataset, attribution, environment, architecture, roadmap and issue records remain unchanged. CURRENT_STATE, CHANGELOG, TEST_RESULTS and HANDOFF are intentionally left to the in-flight Phase 01A branch to avoid competing edits; integrate policy and record this documentation checkpoint there after current batch review. This one-time transition exception is not a standing exemption from the new closeout contract.
- Next: review Phase 01A outcome, reconcile policy branch into the shared project, run relevant checks, plan incremental Rust implementation with parity tests.

## DEV-002 — 2026-12-10 — Phase 01A integration closeout

- Codex. Branch `integration/phase-01a-closeout`, main base `ea84b74cc4ea4ef1febc268595ab38529a46827b`. Preserved both Git parents, PR #2 `9dcbee99d57468b1e3ef7fb91e8ece48071d88ea` and PR #1 `83a5b35eee924f2120814aa69d0472798a636ba6`.
- Reconciled IDs because the two branches independently assigned ADR-008 and FB-005. Kept the credit-efficiency IDs from PR #2. Mapped PR #1's Rust, accessibility and evidence decisions to ADR-009, ADR-010 and ADR-011 and feedback to FB-006, FB-007 and FB-008. Updated the affected register links and only the identifier reference in DEV-001. Preserved entry content and REQ-011–013.
- All six mandatory closeout records updated. Adopted PR #1's AGENTS entrypoint, engineering contract, UI standard and user requirements as authored. Updated the decision, feedback and source registers, architecture status and roadmap. Checked the dataset, attribution, known issues, vision, environment, GitHub workflow and storage records with no further changes needed. Runtime, tests and audio match PR #2.
- Evidence is recorded in [Test Results](TEST_RESULTS.md). Six clips from one contributor, two complete pairs and two unmatched words. Native Tamil auditory review and full low-vision/TV acceptance remain pending. No dataset expansion, Rust implementation or UI changes in this batch.
- Next: record native Tamil auditory judgments for the six pilot clips before scored use.

## DEV-003 — 2026-12-10 — Phase 01R-A Rust core foundation

- Codex. Branch `phase-01r/rust-core-foundation`, base `43e7273fbd822b19c7d1fd45d1df671f149afa17` from open [PR #3](https://github.com/sinethnimsara26/Svarachanam/pull/3). Scope FB-009, REQ-011 and ADR-012.
- Added the Cargo workspace, lockfile, portable validator and eligibility policy, native CLI, WASM adapter and focused tests. Current schemas, player, audio pipeline, assets and attribution are unchanged. All six pilot clips remain eligible only for exploratory listening.
- Passed formatting, Clippy, 13 Rust tests, three schema validations, 21 existing regression tests, both direct CLI pack checks and a browser-targeted WASM smoke test on Node. See [Test Results](TEST_RESULTS.md).
- Updated all six mandatory closeout records plus architecture, decisions, roadmap, environment, sources and feedback. Checked dataset, attribution, known issues, UI standard, requirements, vision, storage, GitHub integration, AGENTS and engineering contract. No changes needed in those records.
- Next: review the dependency and Rust foundation, then verify offline playback parity when adopting the WASM validator in the current player.

## DEV-004 — 2026-12-10 — Reviewable prototype v0.1

- Codex. Branch `prototype/v0.1-review`, base `902762b216a50bed089b21893275098b6bb9065d` (PR #4, incorporating PR #3). Scope FB-010 and ADR-013.
- Browser now runs Rust WASM validation and eligibility. Shipped the accessible library, curated comparison and unscored blind listening plus a Windows ZIP. The acquisition manifest can reproduce the curated entries. The seven native tokens and all 14 WAV files retain their original bytes and provenance.
- Passed the locked build, format, Clippy, 16 Rust tests, three schema checks and 27 Python/Selenium tests with browser workflows on the extracted package. Fixed and verified exclusive loopback port binding on Windows. See [Test Results](TEST_RESULTS.md) for layout, audio and browser evidence.
- Updated all six mandatory records plus architecture, decisions, feedback, known issues, sources, attribution, dataset, roadmap, environment and UI evidence. Checked AGENTS, engineering contract, requirements, vision, GitHub workflow and storage policy. No changes needed in those records.
- Next: user hands-on review. Native Tamil verification, scientific scoring, DSP migration, multilingual expansion and PWA support remain open.

## DEV-005 — 2026-12-10 — Accessibility correction for review

- Branch `prototype/v0.1-review`, base `561acf3378e9d3eeda565604652e9dde2633c568`. FB-011 and ADR-014.
- Defaulted to Dark and large text, added persisted Night and muted Light, enlarged type and controls, and strengthened focus. Regenerated the Windows ZIP. Rust/WASM, manifests, recordings and launcher matched the original ZIP byte for byte.
- Updated the six closeout records, design standard, feedback, decision, issue and review guide. Checked AGENTS, contract, requirements, architecture, roadmap, environment, sources, attribution, dataset, vision, storage and GitHub workflow. No changes needed in those records.
- Next: use the revised ZIP to review brightness, distance readability and comfort. Keep FB-011 and KI-005 open.

## DEV-006 — 2026-12-10 — Local review preview

- Branch `prototype/v0.1-review`, base `16791f2f08421fb6e72b32027a4538206ae8175a`. FB-012. Hosted the existing prototype checkout as a detached Windows loopback process at port 8765 and opened it in Brave.
- Two targeted browser checks and three schema checks passed. Recorded the reusable workflow in [Development Environment](DEVELOPMENT_ENVIRONMENT.md). Left the listener running for refresh-based review.
- Updated the six mandatory records, environment and feedback. Checked the remaining policy, architecture, decision, issue, attribution, dataset and workflow registers. No runtime code, manifests, recordings or policies changed.

## DEV-007 — 2026-12-10 — Goal #013 visual redesign

- Branch `prototype/v0.1-review`, base `2a131efcf17982adaab38e08e6d346e3714bb646`. Read `prompts/PROMPT-013.md` at archive commit `000e757c460cb0be6833facb1f7bdfcf6c7c3444` via `git show` without switching branches.
- FB-013 through FB-019. Reused existing Svarachanam UI and playback structure, consulted the authorized Hindi reader as a design reference, and implemented original style and control icons. Generated one original app mark with Codex. See SRC-008 and SRC-009.
- One dark theme replaced FB-011's appearance presets under ADR-016. REQ-014 and ADR-015 record the permanent reuse-first rule. Existing Rust/WASM, phonetic data and recordings were preserved. The same localhost listener served the redesigned browser preview. No new ZIP was built.
- Updated the six mandatory records, policies, requirements, feedback, handoff, design standard, decisions, sources, issues, architecture, attribution and review guide. Checked dataset, roadmap, vision, environment, GitHub workflow and storage records. No changes needed there.
- Passed 27 regression tests, focused final layout check and all three schema checks. Reviewed desktop, mobile and TV screenshots. Next: pause development for the maintainer's hands-on review.

## DEV-008 — 2026-12-10 — Goal #014

- Used `git show` to read `prompts/PROMPT-014.md` at archive commit `bd4dbcd99aff8aa1160f6877320f7434f9a7c11b`. Worked on `prototype/v0.1-review` from `fe2ba77d9ad901dfb11c585998fc8694c7e03325`.
- Measured all 14 WAVs, checked live hashes and cache/player behavior, evaluated two gain-only simulations, and retained the audio. See the [audit](AUDIO_LOUDNESS_AUDIT.md), FB-020 and ADR-017.
- Kept the ear icon and refined the header, control icons and static glass-like surfaces. Updated the six closeout records and relevant feedback, requirements, UI standard, decisions, sources, issues and handoff. Checked attribution, dataset, roadmap, environment, storage, workflow and architecture. No changes needed in those records. Next: maintainer listens to the N pair in Compare.

## DEV-009 — 2026-12-10 — ChatGPT edge QA and true SVG
- Base 13a7183fe569ea090d3d3f66277605b6a0a0ee5c, review branch prototype/v0.1-review; FB-025–030, KI-007, REQ-016–018, ADR-019/020.
- Retrieved actual six normalized WAVs through GitHub, decoded PCM16 and calculated edge/frame RMS. Added read-only Python reproduction script and audit report; Python wrapper not executed. Research references and staged cleanup plan recorded. Audio unchanged.
- Replaced runtime PNG brand/favicon and CSS-drawn selector/disclosure glyphs with true SVG assets. Existing control sprite retained. Source substitution assertions passed; Windows/browser tests NOT RUN.
- Updated six mandatory records and feedback, issues, requirements, standards, contract, AGENTS, decisions, sources and brand attribution. Dataset, architecture, environment, roadmap, vision, workflow and storage unaffected by scoped changes. No new production dependency or DSP logic. Next Goal #015: local testing, boundary/noise annotation and candidate audition. No Codex credits consumed.

## DEV-010 — 2026-12-11 — Goal #016

- Fetched `origin/instructions/prompt-archive` and read `prompts/PROMPT-016.md` via `git show` at `720a6b0b0bbd5bd8928e408d68b96fa4cce8baf4`. Initial checkout was clean, on `prototype/v0.1-review` at `a87c303d4a9bc7eab7cdd1707cff05de177b1ba0`, the verified PR #5 head and required ancestor. The checkout's `web/` was already served by Python PID 21400 on `127.0.0.1:8765`. Existing WASM, uv environment, FFmpeg, Chrome/ChromeDriver and a prior edge audit were present. No QA route, candidate files or configured browser MCP were present.
- Goal #015 stopped at ordinary preview verification. Reused DEV-009 source and SVGs. Goal #016 ran the local audit and completed review-only trials, residue, diagnostics, listening controls and automated QA. Source/derivative checksums are in the [checkpoint inventory](edge-qa-016.json). No shipped audio, dataset eligibility or Rust/WASM changes.
- Updated all six mandatory records, tool setup, sources and attribution, REQ-019 / ADR-021 / FB-031, and existing open feedback/issues. Checked architecture, dataset, roadmap, vision, storage and GitHub integration. No further updates were required for those records. No desktop control used. Maintainer audition and deferred design feedback remain open.

## DEV-011 — 2026-12-11 — Maintainer listening review
- ChatGPT; base 7d38eb95bea423d0ad93bcd0753b878309421b56, prototype/v0.1-review, PR #5. Read actual Goal #016 QA report, state, handoff and feedback. FB-032 records initial favorable background-noise feedback and continued difficulty with N discrimination; not a full A/B result or native verification.
- Documentation-only checkpoint. No audio, code, generated files, Rust/WASM or eligibility changes. Reviewed KI-006/007; both remain open. Updated six mandatory records and feedback/issues; requirements, decisions, sources, dataset, attribution, architecture, environment, vision, roadmap, integration, storage and UI standards unaffected. No new assignment issued.
- Next: finish the small listening gate (reveal, audition residues, compare cleaned N tokens directly), then agree on a bounded preparation/learning milestone. Do not repeat #016 or assume subjective acceptance.

## DEV-012 — 2026-12-11 — Listening correction and QA usability
- ChatGPT; base 5b9f3f60607285d70abf8bbaa497b5228761b473, prototype/v0.1-review, PR #5. Read QA HTML, generator and report; established A/B is same-token and existing edge-only candidate preserves retroflex 100–996 ms. FB-033 retracts FB-032; FB-034 tracks confusing QA. Noise timing/version not established. Do not infer improved discrimination or accepted cleanup.
- Documentation only; six mandatory files and feedback/issues updated. No new runtime changes, processing, source, dataset, attribution, architecture, environment, roadmap, vision, storage, integration, requirements, decisions or UI standard changes. No automated tests run. Goal #017 will prioritize explicit cross-word and same-word review and residual cue localization; preserve earlier records and no promotion.

## DEV-013 — 2026-12-11 — Goal #017

- Read the pinned archive at `bd99224090ca3cbe05d17009ae9ed223ae1cf637` using `git show`, without switching branches. Fast-forwarded clean `prototype/v0.1-review` from `7d38eb9` to verified required base and PR #5 head `270ea65da992536cfacb0876c9c12ffe49cf50e0`. Reused PID 21400 serving the checkout's `web/`.
- Addressed FB-034 by separating direct distinct-word playback from labeled processing review. Retained FB-032 retraction and existing feedback records. Measured protected retroflex material and added timed audition and exact local marks. See [QA findings](AUDIO_EDGE_QA.md) and ADR-022. No justified new audio derivative. KI-007 remains open.
- Updated the six required records and relevant issues, feedback and decisions. Checked provenance/source, dataset, workflow, architecture, requirements, storage, roadmap, vision, environment and UI standards. Existing references, licenses and protected files remain applicable. No outside tool installation, personal desktop automation or training change.

## DEV-014 — 2026-12-11 — ChatGPT stronger cleanup preparation
- Base e7ce31695f1bedab760af22f7c145b828f535063; prototype/v0.1-review; PR #5. Read Goal #017 report, generator and QA playback code. FB-035 confirms edge-only audible failure; not a PCM identity claim. Source research: official FFmpeg afftdn and DeepFilterNet documentation, phonetic denoising research caution; SRC-018.
- Added review-only FFT trial generator and design report, two fixed-floor exploratory settings; no training asset changes. Synthetic Linux execution of fft_trial passed two filter runs and four invalid-input cases; full project/Windows/browser NOT RUN. No production DSP ownership changes. Next #018: run actual generator, stronger offline model trial where feasible, integrate clear labels and verify live playback.
- Six mandatory records, feedback/issues, source register updated; dataset, attribution of shipped assets, requirements, decisions, architecture, roadmap, environment, vision, storage, workflow and UI standard unchanged. No Codex credits used. Broad UI/motion work remains deferred.

## DEV-015 — 2026-12-11 — Goal #018

- Fetched and read pinned archive `94245795456a56d2af245736d1b84b55be66e4be` via `git show`. Fast-forwarded clean review branch to DEV-014 `f4561cb6745f332e27b483c71f4ea3f6a14bc92d` without switching branches. Reused the checkout's loopback PID 21400 and existing edge assets.
- Executed both existing FFT settings on tam-001/002 and ran one pinned Windows DeepFilterNet 3 offline trial per token. Delivered real aligned WAVs, signed residues and QA integration. Recorded actual model, tool provenance, settings, acoustic evidence, limitations and review procedure. No audible efficacy claim.
- Updated the six required records and feedback, issues, decisions, source and attribution. Checked unchanged dataset, requirements, storage, roadmap, environment, vision, workflow and UI rules. No production DSP, Rust/WASM, eligibility, desktop control or dataset expansion.

## DEV-016 — 2026-12-11 — ChatGPT listening feedback and next-step planning
- Base d9efa4e5169b9c3b0895f02ee34bfb1d356b92c9; review branch prototype/v0.1-review, PR #5. Reviewed actual Goal #018 report, checkpoint inventory, generator and QA/main playback source. Report identifies six mono 44.1 kHz candidates, DFN3 18 dB attenuation limit, no post-filter; direct QA gain-to-destination graph. Source inspection does not verify actual Windows output.
- FB-036/037: partial DFN3 improvement with residual cue, perceived channel imbalance in newer trials. KI-007 remains open; KI-008 added. Propose objective channel/routing checks before bounded DFN3 strength sweep; no per-ear compensation or OS settings change. User wants planning first. No prompt #019 issued.
- Documentation only; six mandatory records and feedback/issues updated. No source, model, audio, runtime, Rust/WASM or eligibility modifications. Existing requirements, source/attribution, architecture, dataset, decisions, environment, roadmap, UI standards and workflow remain applicable. No new tests run or local device access.

## DEV-017 — 2026-12-11 — Goal #019

- Fetched archive and read `prompts/PROMPT-019.md` at `26e3dbfba8c3de9e53fb91a9df3dd812470f6eaf` with `git show`. No branch switch. Fast-forwarded clean review branch from `d9efa4e` to DEV-016 `118556347ec7ddbc9e338ce8c71a5f1990ebc67d`. Reused PID 21400 serving the checkout's `web/`.
- Completed Stage A digital file/HTTP, live graph and offline stereo tests before Stage B. No differential output in the tested graph. Added centered diagnostic routes and a known-mono decode guard, with no device or normal routing changes. Stage B added only 30 and 45 dB DFN3 output and separately named residues, preserving prior trial files.
- Updated all six mandatory records, REQ-020, ADR-024 and feedback/issues, sources and attribution. Checked UI standard, data eligibility, architecture, storage and roadmap. Existing production constraints still apply. No desktop interaction, fresh install, dataset expansion or production audio changes.

## DEV-018 — 2026-12-11 — ChatGPT final strength listening feedback and Pi handoff
- Base d860f4c38679010d324901e82a3148bf14622524, prototype/v0.1-review, PR #5. Read Goal #019 report; 45 dB retroflex early-window RMS reduction 41.76 dB relative to baseline, not an identified noise-only window. User reports best cleanup yet, still distinguishable background cue (FB-038). No native/phonetic acceptance.
- Recorded prior #020 withdrawal of FB-037 and no demonstrated digital fault; preserve #019 diagnostics and guard, no device troubleshooting. Pi replacement experiment confirmed by user, authenticated Git and gh/read/push dry run reported, #021 preview observed (FB-039). Actual Pi remote update not yet tested.
- Reviewed public source leads: Funetics Jaffna Tamil matched words (reuse permission unverified), UCLA Malayalam word list (audio reuse rights unverified), OpenSLR 65/63 native sentence corpora explicitly CC BY-SA 4.0; search indexes first, no large downloads or acquisition this turn. Proposed matched native replacement pilot; not authorized for execution. Six mandatory records and feedback/issues/dataset/source registers updated; no audio, runtime, Rust/WASM, eligibility or tests changed. Existing requirements, architecture, storage and UI rules retained.

## DEV-019 — 2026-12-11 — Goal #022 cleaner-source pilot
- Scope: archive `74220b47d8f3a7e17c1510956437abc2da5a384d`, base `e4cf25a3b6dab9338b63379244e599ac0a9c962d`, publish on `prototype/v0.1-review` / [PR #5](https://github.com/sinethnimsara26/Svarachanam/pull/5). FB-038/040, KI-007, REQ-002/006/018/019/020. No new denoising, training promotion, device changes or package install.
- Bounded Commons/Wiktionary and OpenSLR search plus link-only reviews: two Tamil pairs, one credited creator, four CC BY-SA 3.0 originals (121,056 bytes), no fallback audio acquired. Added optional local QA comparison and pinned acquisition/measurement manifests; all output audio ignored. Unknown dialect, native status, same-session evidence, perceptual quality and efficacy. FB-037 remains withdrawn (#020).
- Three schema checks, 20 relevant tests and focused digital mirror passed; see [test evidence](TEST_RESULTS.md). Six mandatory records and issue, feedback, source, attribution and dataset registers updated. Checked AGENTS, contract, requirements, decisions, architecture, roadmap, vision, UI, environment, GitHub and storage rules: no changes to these. No change to shipped assets, Rust/WASM or eligibility. Next: maintainer audition only.

## DEV-020 — 2026-12-11 — Goal #023 loading and listening view
- Archive `851b74d6c5a83deec7b4fdf0294c0e8d07c739d5`, review base `ed0dcd632ab63782f6875075957f3797526e1ca0`; publish to `prototype/v0.1-review`, PR #5. FB-041/042, KI-009, REQ-021, ADR-025. Reproduced mixed-revision symptom with warmed #019 JS and #022 HTML; exact Brave cache unknown.
- Separate focused review and Advanced routes; versioned dependencies, revalidated QA HTML, bounded no-store loading, meaningful retry/diagnostics, reused graph and prior reviews. No audio processing or dataset changes, not an acceptance result. Keep KI-007/FB-038 open.
- Tests and screenshot paths in TEST_RESULTS. Six mandatory records plus feedback/issues/requirements/UI/ADR updated; checked AGENTS/contract, source/attribution/dataset, architecture, roadmap/vision, development/GitHub environment and storage; no unrelated updates.

## DEV-021 — 2026-12-11 — Goal #024 replacement cleanup
- Archive `f039804892763685888906e04a984ffd02291c66`, base `d527feea2cdb867ea163452d08361d1d0c4ed0c0`, review PR #5. Logged FB-041 user-observed playback and FB-043–045. Reused pinned DFN3 twice per token, with fixed-baseline K-weighted matching; eight review candidates/residues, no original, legacy trial or training changes. Retained compact UI and separate Advanced; prior notes stay hash-bound.
- Scope, actual metering and targeted headless results in [cleanup report](AUDIO_REPLACEMENT_CLEANUP.md) and TEST_RESULTS. Six mandatory records and feedback/issues/source/attribution/dataset updated; AGENTS, contract, decisions, requirements, architecture, vision, roadmap, storage, environment, GitHub and UI standards checked unchanged. Stop for maintainer listening; no further trials or promotion.

## DEV-022 — 2026-12-11 — Goal #025
- Archive `ce4e7a405715d360fcc638bb7022c32be23aa25f`, base `daf79ace2cdb867ea163452d08361d1d0c4ed0c0`, PR #5. FB-046–049, KI-011, REQ-022/023, ADR-026/027. Bounded sample-exact tail intervention for ordinary தினை; retroflex ambiguous and unchanged, fruit pair untouched. 45 dB default; preserves earlier candidates, notes and packs.
- Native Rust WAV pilot with explicit bounded repair, audited adapter and real batch report. No new DFN inference. [Evidence and tests](TEST_RESULTS.md); calibrate before bulk decisions, no auto-promotion. Read CG-0001; reply PI-0001 on sender-owned outbox, nonblocking.
- Updated six mandatory records plus AGENTS, GitHub workflow, architecture, requirements/decisions, feedback/issues, source/attribution and dataset. Contract, UI standard, vision, roadmap, storage and environment checked with no further changes. Stop for maintainer review.

## DEV-023 — 2026-12-11 — ChatGPT direct preparation
Reviewed #025, PI-0001, UI and engineering requirements. Researched Unicode and nasal contrasts, identified candidate source families, generated four independent SciPy numeric fixtures, implemented dependency-free Rust fixed-mask K weighting for pre-resampled 48 kHz mono, and stored notation seed and batch requirements. No cargo available here; new Rust library is not integrated/tested locally, true peak/resampling pending. No new audio or UI runtime changes. Pi to finish #026. Notion search no matching project page; GitHub and conversation used.

## DEV-024 — Goal #026
- Pinned prompt and prep, decisions, tools, checks and limitations: [delivery](NASAL_026_DELIVERY.md). Four new originals, conservative gain, shared notation and local batch review; no scoring changes. CG-0002 read; separate nonblocking Pi reply. Stop for consolidated audition.

## DEV-025 — Goal #027
- Pinned prompt, acquisition funnel, acoustic observation, unchanged Marathi preferred audio, 19 new review pairs, and reproduction commands: [delivery](NASAL_027_DELIVERY.md). Four-axis gate retained, no scored promotion. CG-0002 and PI-0002 read; independent follow-up PI-0003.

## DEV-026/027 — Goal #028
- ChatGPT prep `58686662` moved the drills out of the word queue and recorded the durable policy. Pi added Rust lexical admission and executed the bounded restoration on two retained Marathi pairs; one candidate held to preserve voicing, both earlier archives preserved. New lexical source target unmet; see [delivery](NASAL_028_DELIVERY.md). Independent mailbox PI-0004.

## DEV-028/029 — Goal #029
- Recovered direct resolver and familiarization preparation at `e1b58af9`, ran exact resolution/acquisition, restored and published 22 new Marathi words. See [delivery](NASAL_029_DELIVERY.md) and PI-0005. No exact-pair promotion or old-audio rerun.

## ChatGPT #028 preparation — 2026-12-11
Audited #027 report, manifest, funnel and queue. Patched default word-view filter and historical archive route, adjusted regression test, pinned cleanup policy and lexical requirements. No generated audio or DSP changes. Browser/pytest not run here. Notion project search returned no match; GitHub used.

## #029 preparation — 2026-12-11
ChatGPT audited #028 zero-acquisition result and native restoration evidence. Inspected Marathi Wiktionary audio category and 18 individual linked audio file titles, curated 20 additional indexed headwords, excluded two ambiguous film-title recordings. Added targeted cached resolver, explicit familiarization kind/test and display distinction. No live Commons API from container (DNS failed); no audio downloads/processing. Rust/browser tests not run. Notion project search returned no match.

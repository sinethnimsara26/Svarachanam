# Prompt #9 — Svarachanam — Goal: Phase 01R-A — Rust Core Foundation

Historical archive — condensed reconstruction of original long prompt. Completed in PR #4; do not rerun.

Repository: https://github.com/sinethnimsara26/Svarachanam
Starting integrated checkpoint: 43e7273fbd822b19c7d1fd45d1df671f149afa17
Branch: phase-01r/rust-core-foundation

## Objective and preflight
Establish functional Rust-first production core for pack loading, domain validation and stimulus eligibility. Preserve Phase 01A app and all audio. Fetch once; verify main includes checkpoint or base on verified unmerged PR #3, document dependency, no direct merge. Preserve local work, read AGENTS and engineering contract, Rust purity, UI standard, requirements and decisions. Finite Goal. Minimize credits, reuse existing tooling, inspect relevant files only, no dataset downloads, unnecessary installs, UI rewrite, full Python pipeline migration, native GUI, mandatory server, heavy frontend framework or auto-next-phase.

## Workspace
Cargo workspace with crates/svarachanam-core (portable domain logic, no browser/GUI/platform filesystem/audio executable/async-runtime dependencies), crates/svarachanam-cli (thin native filesystem/CLI layer), crates/svarachanam-wasm (thin browser bindings to same core). No duplicate algorithms. Small justified dependencies, serde/serde_json as appropriate, Cargo.lock, supported toolchain documented. No speculative crates.

## Real domain functionality
Inspect actual existing schemas/manifests. Rust types for pack/index, IDs, languages, categories, recordings, orthography/transliteration, focus/context, speaker, verification status, audio metadata/paths, attribution/license/checksums and processing reports. Keep optional/extensible metadata; structural vs semantic checks distinct. Validate duplicates by scope, required info, finite/valid audio metadata/duration/sample rate, safe relative paths/traversal, references where applicable, eligibility. Structured errors, no panics or silent acceptance. Keep AJV/Python as independent reference.

## Eligibility
Reusable policy for exploratory listening, scored ID, matched-pair discrimination, speaker-independent evaluation. All six current pilot labels expected from transcription, pending human auditory review: exploratory only. Unmatched not complete pairs; one contributor not speaker-independent. Fail closed when evidence missing, no fabricated review or large speculative schema redesign, explain exclusions.

## CLI and WASM
CLI validate existing manifests, report IDs/counts/distinct documented speakers/contributors, eligibility counts/reasons, nonzero on invalid input, JSON for automation. Test both packs, no language hardcoding.
WASM exposes same validation/eligibility. Verify wasm32-unknown-unknown target and minimal established binding tooling; reproducible build and runtime smoke if supported. No UI adoption yet. Document actual blocker and reproduction if not possible; do not spend entire goal retrying tools.

## Tests
Rust tests both packs, malformed JSON, missing fields, duplicate IDs, bad audio metadata, unsafe paths, pending verification, scored rejection, insufficient speakers, backwards compatibility. Run cargo fmt --all -- --check; cargo clippy --workspace --all-targets -- -D warnings; cargo test --workspace; npm run validate:schemas; uv run --frozen pytest --tb=short; WASM build/smoke if supported. Audio/attribution unchanged. Record actual pass/fail/blocked/not run.

## Closeout
Six mandatory files CURRENT_STATE, DEVELOPMENT_LOG, CHANGELOG, TEST_RESULTS, HANDOFF, RUST_PURITY. Update relevant ARCHITECTURE, DECISIONS, ROADMAP, DEVELOPMENT_ENVIRONMENT, SOURCE_REGISTER; audit other registers; allocate unused IDs. Record ownership and debt. Do not claim DSP migration, human review or TV acceptance completed. Commit/push branch and open/update PR against main, identify dependency if unmerged, verify remote, no merge/rewrite/delete.

## Success and stop
Working workspace, Rust semantic validation/eligibility, CLI both packs, unverified excluded from scored, WASM boundary with actual verification status, tests or explicit genuine blockers, existing app/audio preserved, docs and review checkpoint. At most two targeted recovery attempts if external blocker; preserve coherent checkpoint, report, STOP. No next assignment polling or audio DSP, acquisition, quiz, redesign. Concise report branch/SHA/PR, Rust functionality, actual tests, CLI/WASM, blockers, recommended next Goal.

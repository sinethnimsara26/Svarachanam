# Svarachanam research handoff for Gemini Work Mode

## Purpose

Continue the final phonetic research audit for the Svarachanam multilingual perception trainer. Its objectives were to reconcile earlier Gemini, GPT and Codex results, investigate twelve closeout questions, expand the lexical inventory with Malayalam emphasis, find existing lawful recordings through both dictionary-first and audio-first searches, document gaps, and produce a reproducible research baseline. This branch transfers the completed checkpoint and its pending work. It does not resume the paused research goal.

## Verified checkpoint

The closeout package contains 302 candidate records, including all recovered and corrected predecessor records and 33 new lexical sets. Nineteen additions meet the documentary V1 threshold for native validation. Malayalam nasal V1 candidates increased from 10 to 20. The audio inventory contains 100 distinct decoded originals and 54 pairwise comparison edges. The search queue has 211 unmapped corpus leads. The first six were screened and recorded in `evidence/CORPUS_FOLLOWUP_SCREEN.md`, leaving 205 unscreened leads. This is a partial research closeout. Production and scored-use approvals remain zero.

The prior closeout’s 328 source IDs map to 264 original canonical entries. Five sense/variety splits were retained as separate records. The old 28/9 count describes credit type. The actual old audio matrix had 27 nasal and 10 secondary edges, including AM-028, a Kannada lateral pair. Across the expanded set there are 39 nasal and 15 secondary edges. Recording dates and contributor credit do not verify actual speaker identity or a shared recording session.

## Files

Everything in `research/final-phonetic-audit-closeout/` is the current package. Begin with:

- `FINAL_CLOSEOUT_REPORT.md` for results and tables.
- `CLOSEOUT_DOCKET.md` for investigations C01–C12 and individual inherited audio-edge review.
- `CHECKPOINT.md` for the concise resumable task state.
- `CANDIDATE_REGISTRY.csv` and `.json` for the corrected, canonical candidate inventory.
- `ORIGINAL_ID_CROSSWALK.csv` for GPT/Gemini source rows and migration to canonical IDs.
- `CLAIM_EVIDENCE.csv`, `SOURCE_REGISTRY.csv`, `BASELINE.json` and `indexes/` for evidence, sources, checksums and coverage snapshots.
- `DISCOVERY_LOG.csv`, `CORPUS_FOLLOWUP_QUEUE.csv`, `evidence/CORPUS_FOLLOWUP_SCREEN.md`, and `MALAYALAM_SEARCH_COVERAGE.csv` for search yields and the remaining queue.
- `AUDIO_FILE_REGISTRY.csv`, `AUDIO_PAIR_MATRIX.csv`, `AUDIO_GROUPS.csv`, `AUDIO_SEARCH_OUTCOMES.csv`, `AUDIO_QC.csv` and `RECORDING_GAP_MATRIX.csv` for file-level source, rights, credit, technical and gap records. Join audio and QC by `asset_id`. Edges are unordered pairs. Groups represent complete sets.
- `volunteer/` for draft native validation forms, item maps, pending recording lists and consent/attribution guidance. No approval or consent is asserted.
- `index.html` for the offline listening and evidence dashboard.
- `scripts/` and `tests/` for the documented pipeline and checks. `SHA256SUMS.txt` covers packaged files other than itself.

The schemas and status definitions are in `DATA_DICTIONARY.md`. CSV object/list cells are JSON-encoded. Candidate IDs preserve predecessor IDs where possible. A suffix marks a split record.

## Completed work

The original Gemini/GPT evidence archive and earlier Codex package were recovered and hash-checked locally. The predecessor checksum inventory passed 130 checks. The original input manifest passed 15 checks. The former 8-test suite passed after its absolute input path was redirected to the extracted predecessor. The corrected registry, source mapping, media identities, dashboard, volunteer sheets, coverage tables and closeout reports were generated. Four strengthened local test suites passed. Chrome tested the dashboard, keyboard focus, filtering, blind reveal, playback and CSV response export. A separate local package ZIP passed clean extraction and checksum verification.

The Commons pagination search indexed 65,672 Malayalam category file pages and 50,807 parsed Malayalam forms, along with Kannada, Tamil and Marathi language categories. OpenSLR text indexes include Malayalam, Kannada, Marathi and Tamil transcript-only evidence. The language dictionary snapshots and exact acquisition coverage are recorded under `indexes/`. No bulk raw speech corpora are bundled.

## Resume without repeating completed work

Start with the 205 rows in `CORPUS_FOLLOWUP_QUEUE.csv`. Prioritize Malayalam rows with both independent signals where available, then shared exact filename credits plus dictionary locators. Confirm each spelling, sense and variety from the cited entry before proposing a record. Search indexed source pages or title metadata for unresolved candidates instead of re-running all language-category pagination. Add decisions and new evidence to the canonical registry through the existing pipeline and preserve the origin and evidence for each record. Do not count an unmapped written group as a defensible minimal pair based on character substitution alone.

Use the existing local files as the reproducibility cache. From the workspace root, run scripts with the bundled Python path in the previous checkpoint, UTF-8 mode, and Python's `-B` flag. The cached build order is:

```text
registry.py
transcripts.py
media.py
link.py
volunteer.py
report.py
coverage.py
dashboard.py
triage.py
package.py
```

These scripts expect the original workspace layout with `work/` inputs and the closeout directory under `outputs/`. In this Git handoff those inputs are not copied wholesale. Keep the recorded local checkpoint or obtain the original input archives separately before trying to rerun acquisition steps. Do not repeat the large Commons pagination pass or the completed OpenSLR indexes unless their source snapshots have changed. The Tamil Kaikki bulk snapshot did not complete. Wikimedia media downloads encountered HTTP 429 rate limiting. The exact search log records scope and failures.

## Outstanding work and evidence limits

- Native speakers must confirm natural standalone use, intended senses, dialect and register for candidate words, especially rare, derived, bound, compound-conditioned and homographic forms. District labels require local evidence.
- A trained listener must judge whether the recordings realize the intended phonemic contrast and whether vowel, onset, coda, length, release, coarticulation or context changes confound each proposed comparison. Dictionary or broad IPA evidence cannot establish the tokens’ actual pronunciation.
- Commons author, uploader and explicit speaker fields are preserved separately. They do not independently establish the human voice, consent chain or recording session. Match-session and actual identity evidence remains unverified.
- The recordings and their gain-adjusted PCM review derivatives have individual source pages, SHA-1 and SHA-256 checks, licenses and attribution in the file registry. Retain those attributions and license terms with any redistribution. Verify a file’s precise license and adaptation terms before moving it outside this package. No restricted dictionary dumps, credentials, correspondence, contact details or source acquisition logs containing personal network information are included in this branch.
- No asset is approved for scored production. Technical metrics identify files for listening review but cannot judge naturalness or perceptual equality.

Do not contact volunteers unless separately authorized. Existing outreach was reported as already sent. The validation sheets are drafts, not approval.


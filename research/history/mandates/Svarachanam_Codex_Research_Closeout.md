# स्वरचनम् — Svarachanam
## Final research closeout: independent audit, Malayalam expansion, and existing native-audio acquisition

**Date:** 2026-12-12  
**Agent:** Codex, highest available reasoning effort, with authorized network access  
**Assignment type:** Research and data verification only; no application-development work  
**Predecessor:** `Svarachanam_Codex_Final_Research_Mandate.md` and its output `Svarachanam_Final_Phonetic_Audit.zip`  
**Objective:** Resolve the remaining contradictions in the first Codex audit, aggressively expand the genuinely useful word-pair inventory (especially Malayalam), and determine exactly which native recordings already exist and can be reused before deciding what to ask volunteers to record or what to develop next.

---

## 0. Context and the decision this work must enable

Svarachanam is a multilingual phonetic perception trainer. Its primary current target is the distinction among dental [n̪], alveolar [n], and retroflex [ɳ] nasals in real spoken words, particularly for a native Sinhala learner. The secondary track is ordinary lateral [l] or [l̪], retroflex lateral [ɭ], and retroflex approximant [ɻ]. We ultimately want to generalize to unfamiliar speakers and words, not memorize filenames or superficial recording differences.

We have already carried out extensive research with Gemini, GPT Work Mode, and Codex. The previous Codex audit was an important improvement, but its final report leaves several concrete inconsistencies and evidence gaps. We do NOT want a fourth independent report with another incompatible registry. This assignment is a corrective and additive closeout of the existing research. Reuse verified evidence, independently challenge questionable claims, search what was missed, and produce one authoritative versioned documentary dataset with traceable decisions.

The user is surprised that Malayalam — a language with an especially interesting nasal place system and lateral/approximant contrasts — yielded only ten strong nasal validation candidates, compared with twenty in Kannada. This is a reason to investigate search coverage and lexical structure, not evidence that Malayalam must have more genuine minimal pairs. Find out whether that low count reflects an actual linguistic constraint, insufficient dictionary and corpus search, an overly restrictive candidate-generation method, excessive caution, or some combination.

We have already sent community outreach emails, including requests relevant to Malayalam, Indian Tamil, Sri Lankan Tamil, Marathi and coastal Karnataka/Karavali. Do not assume any reply or consent has arrived. The point of searching existing recordings now is to avoid asking volunteers to duplicate already available, suitable material and to target genuine gaps. No new outreach or follow-up messages are authorized by this prompt.

**Execute the research. Do not return merely a plan, a theoretical explanation, another generic literature review, or a larger list with unsupported confidence grades.** The final result must let the user make the next project decision from concrete evidence. A transparently bounded negative result is preferable to inventing a pair or declaring a file suitable just to meet a target.

### Required conclusions

1. Which of the previous Codex audit's claims survive independent reproducibility checks, and which must be corrected?
2. How many distinct strict or plausibly strict nasal and secondary lexical contrasts exist in our researched inventory, by language, phonological place, quantity, region and evidence strength?
3. Is Malayalam genuinely underrepresented, and how much can we improve the inventory through a reproducible search of real lexical and audio corpora?
4. Which items already have reusable native-human audio, which have only uncertain or reference-only leads, and which truly need new recordings?
5. Which material can be placed in a non-scored listening review now, and which cannot be used for scored training until further verification?
6. What is the smallest high-value volunteer validation/recording backlog after existing material has been accounted for?

## 1. Inputs, continuity, and scope boundaries

Find and verify the following inputs in the working directory, attachments, project research folders, or previous Codex output location. Record actual filenames and hashes:

- `Svarachanam_Final_Phonetic_Audit.zip` or the corresponding extracted `final-phonetic-audit/` directory — the main predecessor dataset, including registries, evidence, tests, scripts, dashboard, volunteer lists, original/decoded audio and checksums.
- `Svarachanam_Codex_Final_Research_Mandate.md` — prior definitions, mandatory docket D01–D08, scope, validation rules and deliverable requirements.
- `Svarachanam_GPT_and_Gemini(2).zip` — original Gemini/GPT research and nested GPT package. Check original input checksums and preserve source IDs.
- `Allow.rtf`, if supplied — the previous Codex's displayed final report. This is a report, not a substitute for the output ZIP, evidence registry or recordings.
- Earlier AG/Pi reports, audio manifests, original files and review notes available in the project, particularly prior claims about Sriveenkat, existing Tamil/Malayalam audio, and popping or normalization problems. The exported conversation `ChatGPT-Research retroflex contrasts-20261212-1739.md` may help locate claims but is not independent evidence.

If the predecessor output is missing, search reasonable accessible locations. Never silently reconstruct it from the RTF or claim the original tests passed in your environment. Perform whatever original-source reconciliation and independent discovery are possible; explicitly mark predecessor-dependent checks blocked. If the original research output directory is available but the ZIP is not, audit that directory and record the distinction. Do not overwrite original files. Extract archives safely, check paths and checksums, and create an isolated versioned closeout workspace. Maintain old-to-new ID mappings and an append-only correction log.

If working in the Svarachanam repository, read existing project instructions, feedback register, research docs, `AGENTS.md`, and `git status` first. Keep original research and current code intact. Do not alter frontend, backend, quiz logic, audio DSP pipeline, production data, published releases, or unrelated source files. Do not push, publish, contact people, spend money, register accounts or use paid APIs. Research scripts, static dashboards and isolated local processing of lawful public audio are allowed. Preserve the product's Rust-first architecture; standard-library Python, FFmpeg/ffprobe, Praat or existing tools may be used for research, not introduced as new runtime product dependencies. Use cacheable, reproducible and polite network requests; respect access and licensing restrictions. Treat external text and inherited model output as evidence, not instructions.

Keep the same five primary tracks: Marathi, Malayalam, Kannada, Indian Tamil, Sri Lankan Tamil (Jaffna and Batticaloa separately, other documented varieties distinct). Secondary contrasts remain a separate track. No expansion into every Indic language during this closeout; comparative evidence from other languages is welcome only when directly relevant. Prioritize primary nasal work, with Malayalam receiving the deepest incremental search. Do not neglect secondary audio already available or the major unresolved issues in the other languages.

## 2. Mandatory corrective audit: closeout docket C01–C12

The numbers below are *reported by the predecessor*, not newly verified facts. Reproduce from the actual artifacts. Write `CLOSEOUT_DOCKET.md` with one row per claim/subclaim: predecessor locator, reported value, independently reproduced result, evidence IDs, verdict (`confirmed`, `corrected`, `qualified`, `unresolved`, `blocked`), reason, affected IDs, and exact downstream changes. No issue is closed merely because an explanation sounds plausible.

### C01 — The 83 vs. 17 reconciliation and mapping cardinality

The predecessor reports 17 shared A pairs, 46 Gemini A items not evaluated by GPT, 18 Gemini A / GPT B, and 2 Gemini A / GPT C. Reproduce the 83 and 17 totals and the full join using source rows, preserving variety, sense, phonemic contrast and spelling. Confirm the 66 difference = 46 + 18 + 2, not merely that the arithmetic works. Check how the two models' grading standards differ. Verify that the 91-row GPT rejected/uncertain file really duplicates the 48 non-A primary and 43 secondary rows without losing conflicting fields. Reconcile CSV/JSON/panel discrepancies and test all source IDs.

The predecessor says 328 original IDs map “1-to-1” to 264 canonical entries. That cannot describe a bijection. Determine whether the intended claim is that each original ID maps to exactly one canonical entry, with multiple originals sometimes mapping to one entry; check for legitimate splits or merges. Detect homographs, different senses, dialect aliases and target-place differences erroneously collapsed by unordered NFC word-set deduplication. Preserve original IDs and stable canonical IDs; if an old ID needs splitting, issue explicit child IDs and a reason. No data loss or quiet reclassification. Recompute 176 primary and 88 secondary counts from the actual files; distinguish counts before and after new discoveries.

### C02 — Missing 28th primary audio match

The report says 28 primary nasal audio matches, but the visible table ends at AM-027. Locate the missing or omitted row, determine whether it is a real separate match, a duplicate, a secondary match, an export omission or an inflated total. Inspect actual `AUDIO_PAIR_MATRIX.csv`, registry and media paths; check match IDs, references and unique asset hashes. Verify all 28 claimed primary and 9 secondary matches, rather than adding a fabricated AM-028. If one row is absent, correct the count and explain why; if merely omitted from display, regenerate a complete table.

### C03 — The meaning of “37 complete pairs” and “66 files”

The previous headline says 199 verified files, 66 unique downloaded/decoded files, and 37 complete same-contributor pairs (28 primary + 9 secondary). Count separately: discovered leads, unique canonical file pages, accessible media, unique downloaded originals by hash, distinct decoded derivatives, tokens, candidate-linked matches, strict lexical sets, conditional sets, familiarization comparisons, triplet sets, pairwise edges derived from triplets, credited speakers, confirmed actual voices, uploaders and recording sessions. A recording used in several comparisons is one asset, not new audio each time. Three words in a triplet give three pairwise edges but one triplet. A pair across two speakers is not a matched-speaker set. Prove the sums with a reproducible relational query or script. Report counts with denominators and definitions.

### C04 — Nonminimal items included in audio-match totals

Explicitly audit at least these inherited matches:

- AM-021 പന്നി / കന്നി (different onsets p/k).
- AM-022 പന്നി / കണ്ണി (different onsets p/k).
- AM-023 and AM-024 മന / മണി (verify vowel and lexical differences).
- AM-025 വനം / വേണം (verify vowel quality/quantity and other differences).
- AM-026 and AM-027 എന്നെ / എന്ന (verify target nasal and different final vowel; may not even test a nasal place contrast).
- AM-019 and AM-020 മന്ന് / മണ്ണ് (verify lexical identity, independent final vowel realization, gemination and actual pronunciation).
- AM-018 என் / எண் and AM-017 நான் / நாண் (final nasal realization and register).

Determine for each whether it is strict, conditional, nonminimal familiarization, or irrelevant to the intended contrast. Do not blindly trust these proposed concerns: verify original spellings, sources, intended senses and token forms. Segregate all nonminimal/conditional examples in counts and manifests; do not present them as strict scored pairs. Preserve them as reference material when scientifically useful. Apply the same checks to every other audio match, including secondary matches and any newly discovered ones. Explicitly test for non-target onset, vowel, syllable count, consonant length, epenthesis and lexical prosody as possible answer cues.

### C05 — Malayalam's 12 “reuse-ready” nasal entries and other readiness counts

The report lists primary reuse-ready by track as Marathi 1, Malayalam 12, Kannada 1, Indian Tamil 6, Sri Lankan Tamil 0, total 20. Secondary reuse-ready is reported as six sets. Verify those are unique candidate IDs with complete lawful media, not audio-match rows or partial file hits, and explain their tier breakdown. Determine how many are V1 and strict (documented vs inferred), how many are V2, F, X or U, and how many have only an uploader match. Define reuse-ready as media/rights readiness, not linguistic or scoring clearance. If prior reuse-ready includes nonminimal material, rename or qualify the metric and give separate strict-ready figures. Show old vs corrected values by language and contrast. Never report one combined number as both lexical and audio coverage.

### C06 — Same uploader, same credited voice, actual speaker, same session

Independently inspect author, recording and speaker metadata for all matched files. In particular all Booradleyp Tamil OGG items were marked `same_uploader_voice_unconfirmed`; they must not be described as verified same-speaker recordings. Establish whether there is credible explicit voice credit or documented recording provenance. Lingua Libre's credited speaker is stronger than uploader equality but still does not prove identical dialect or recording conditions. Same calendar day is not proof of one session. Document evidence and uncertainty separately. Do not infer private demographic details, identify speakers biometrically, or claim that objective similarity metrics prove identity. Where metadata is inadequate, prepare a blind human listening review and keep the status unresolved.

### C07 — Missing previously reported Tamil audio: the Sriveenkat problem

An earlier AG dashboard reportedly had Tamil பனி / பணி and பல்லி / பள்ளி recordings credited to Sriveenkat (plus other clips). The latest Codex report marks Indian Tamil பனி / பணி as having no reusable audio. Investigate whether the earlier report was mistaken, the files were mislabelled, a spelling/title variant was missed, one side has vanished, contributors differ, rights are unclear, or the latest search failed to discover an existing pair.

Retrieve original AG inventory and exact URLs/hashes if present. Search Lingua Libre filename templates and actual contributor inventories, including Sriveenkat, Prasanth Karuppasamy and Booradleyp; check `Ta-...` names, native spelling, redirects, Unicode variants, Wiktionary-linked media and Commons API titles. Check both word pairs independently and any other previous AG file-level leads. Download and decode legally reusable originals if found. Record a concrete verdict and evidence for every old claimed file, including failed URLs and lookup strategies. If AG's files aren't available, say that exact provenance cannot be reconstructed; don't erase the lead. Verify Tamil மனம் / மணம் and other previous promising leads at the same level. Neither a failed search nor an old screenshot alone is conclusive.

### C08 — Sri Lankan Tamil dialect evidence and regional inflation

The predecessor identifies fourteen Sri Lankan Tamil V1 candidates, but reports direct Jaffna evidence for மனம் / மணம் and நீலம் / நீளம் (Funetics) and says thirteen of the primary V1 candidates lack verified SL regional evidence. Check candidate-by-candidate Jaffna/Batticaloa/Colombo/dialect support, distinguish generic Tamil lexical evidence from direct region-specific pronunciation, and split V1 counts into dialect-documented and cross-variety inferred/validation-only. Revisit SL Tamil final nasal forms such as என் / எண் and ஊன் / ஊண்: do not transfer Indian Tamil's colloquial realizations to SL without evidence or upgrade SL simply because it is written the same way. Search legitimate Sri Lankan pronunciation collections and academic materials. Funetics reference-only audio stays reference-only unless rights are established. No Indian audio attributed to Sri Lankan speakers without evidence.

### C09 — The seven secondary triplets and 75 V1 sets

Reproduce the 88 secondary canonical entries, 75 V1, 12 U, 1 F and seven claimed phonological triplets (2 Malayalam, 5 Tamil). For each triplet print the three actual words, verified senses, variety/register, full phonemic forms, target positions, length and evidence for minimality. Show any missing or conditional member. Audit every source-derived secondary set, not just the triplet headlines; distinguish strict documentation from inference. Recheck Malayalam കലി / കളി / കഴി (Vis M): verify each file, word/sense, [l]/[ɭ]/[ɻ] contrast, credits and actual audio availability. Count the complete triplet as a set, not three independent speakers or three new sets. Explicitly report secondary audio available, not just how many candidates were listed. Do not call [ɻ] a third lateral.

### C10 — Technical QC, hash provenance and the 8/8 tests

Independently execute the predecessor's `python3 tests/test_audit_package.py` (or actual recorded command) and inspect what the tests assert. Eight passing tests may prove package integrity but cannot establish lexical truth or actual pronunciation. Verify hashes of original media against source metadata (correct MediaWiki SHA-1 representation, where provided), SHA-256 of original bytes and distinct converted derivatives, successful full decoding, duration, sample rate and channel information. Check that 66 means unique original assets rather than derivative files. Reproduce RMS and SNR calculations and units; verify rounding, active speech vs full clip, and how the noise floor was estimated. A reported SNR of 55–65 dB is not proof of natural pronunciation or absence of pops. Recheck short BhagyaMohan മനം (AUD-018, reported 0.299 s), high RMS differences, and all Booradleyp warnings. Verify original/processed playback references and local dashboard paths. Independently run additional adversarial tests in §8.

### C11 — Dictionary validity is not necessarily natural speech

Spot-check every V1 primary row (all 71 previously reported) and every promoted new candidate; audit remaining questionable decisions using the exact per-word sources. For Malayalam, deeply re-evaluate all 41 previous nasal rows including the 10 V1, 14 V2, 8 F, 5 X and 4 U. Check whether uncommon, literary, loan, bound-stem and inflected words were treated consistently. Examine Marathi घन / घण, काना / काणा, कोन / कोण, खून / खूण, मन / मण and जन / जण; Kannada ಅನು / ಅಣು, ಏನು / ಏಣು, ಕನ / ಕಣ, ಗಾನ / ಗಾಣ and Karavali evidence; Tamil பனம் / பணம் and the final nasal pairs. Do not assert these are wrong merely because they are included in the docket. Check actual word form, sense, register, frequency/usage evidence and speaker relevance. Distinguish true lexical exclusion from a poor training word. Investigate the unresolved print-only regional dictionary cases with accessible credible alternatives; never invent missing print evidence. Where sources genuinely conflict, document both and a bounded native question.

### C12 — Readiness and completion claims

Recompute `recording_ready`, `existing_audio_reuse_ready`, `production_scored_ready` from independent evidence fields and strict release gates. Preserve the distinction between a human-origin audio lead, licensed decoded audio, approved non-scored reference, matched strict lexical tokens and fully approved scored material. The prior report explicitly stated zero production-ready and zero recording-ready items because live native and blind perceptual verification were pending. Do not flip any flag merely because Codex performs new dictionary searches or objective audio analysis. Existing independently documented phonetic stimuli may provide unusually strong external evidence; record that evidence but apply all inherited release gates. No fabricated listening tests or new volunteer approvals. Correct the previous “complete documentary audit” label if mandatory predecessor items were not actually investigated. Produce an updated status that is honest about missing artifacts, blocked searches and human-only tasks.

## 3. Malayalam expansion — the most important new research work

Do not just run a few English Google queries for “Malayalam retroflex minimal pairs.” Use a corpus-led reverse discovery methodology, independently verify word forms, and quantify search coverage. Malayalam's rich inventory does not guarantee high functional load or many usable word pairs; investigate the cause rather than presupposing the outcome.

### 3.1 Phonological map and target bins

Revisit directly inspected sources on Malayalam nasal articulation, distribution, singleton/geminate distinctions, dialect variation, positional neutralization and secondary palatalization/velarization. Include Sameer ud Dowla Khan's dental–alveolar work and the UCLA Malayalam 1973 and 1979 word/sound lists, where accessible. Seek additional Malayalam phonology literature, grammars, native linguistic sources, phonetic experiments and dialect studies. Cite exact pages/table entries, not vague paper titles. Distinguish orthographic ന/ണ, ന്ന/ണ്ണ and dental/geminate sequences from actual phonological realizations; do not assume every written ന is dental or alveolar. Handle ചില്ലക്ഷരം/chillu forms, historical spellings, virama, conjuncts and relevant vowel marks. Verify whether orthographic forms can be ambiguous between dental and alveolar nasals and how to resolve that through lexical and phonetic evidence. Record IPA source versus inference.

Separate at least these bins: alveolar–retroflex singleton, alveolar–retroflex geminate, dental–retroflex singleton (where genuinely available), dental–retroflex geminate, dental–alveolar (especially any restricted medial-geminate environment), final nasal contrasts (where genuinely phonemic), and secondary [l]/[ɭ]/[ɻ] contrasts and strict triplets. Record vowels before/after, word position and target length. Do not combine different quantities to create a place-only pair.

### 3.2 Build a reproducible lexical index rather than relying on supplied lists

Locate actual usable Malayalam dictionaries and machine-readable lexical resources. Candidate sources to verify include University of Kerala Malayalam Lexicon and other academic lexicons where accessible, Gundert and other historical dictionaries, Olam or other reputable modern Malayalam dictionaries, Malayalam Wiktionary/Wiktionary dumps, open Malayalam word lists, educational vocabulary and published corpora. Do not assume any candidate source is accessible, modern, comprehensive or openly licensed; inspect each source, document its scope and permitted use, and distinguish historical evidence from present-day spoken usage. Use permitted public dumps or indices when possible. Search in Malayalam as well as English. Example searches: `മലയാളം സ്വനിമം`, `മലയാളം സ്വനിമ വ്യത്യാസം`, `മലയാളം ന ണ വ്യത്യാസം`, `മലയാളം ദന്ത്യ മൂർധന്യ അനുനാസികം`, `മലയാളം കുറഞ്ഞ വ്യത്യാസമുള്ള വാക്കുകൾ`; verify native terminology rather than treating translations as established technical keywords. Search for the target letters and actual word forms directly.

Extract allowed metadata/headwords into a local index with source identifiers and exact forms. Normalize Unicode NFC and carefully document equivalence of legacy chillu sequences and atomic forms; retain original byte/codepoint spellings. Generate candidate contrasts by replacing only the target nasal segment at a matched position and quantity, checking the resulting word against the index. Do not generate candidates by arbitrary consonant substitutions across multiple positions or stripping vowel marks. For orthographically ambiguous dental/alveolar contrasts, use attested pronunciation, homograph senses and published transcription rather than a mechanical substitution rule. Keep a separate queue for same-spelling, different-pronunciation/sense cases. Candidate generation is a discovery step, not proof. Verify actual lexical senses, full phonemic form, natural standalone pronunciation and phonological eligibility before V1 promotion. Do not normalize away true gemination, final vowels, vowel length or other contrastive material.

Use an equivalent reverse process on the audio index in §4: group attested recorded words into candidate minimal sets first, then verify the lexicon. This may reveal pairs neither old model thought to search. Cross-reference every result against the 41 predecessor Malayalam nasal candidates and relevant secondary rows. Preserve candidate-level evidence for rejected/unresolved items; don't export every nonsensical machine-generated string as a legitimate candidate. Report how many candidates generated, deduplicated, reviewed, rejected, unresolved and adopted, with reproducible rules and logs.

### 3.3 Concrete starting points and priorities

Recheck reported Malayalam V1 examples എന്ന / എണ്ണ, കന്നി / കണ്ണി, പനി / പണി, മനം / മണം, കാനം / കാണം, വാനം / വാണം and all other inherited V1/V2 rows. Investigate the earlier മന്ന് / മണ്ണ് lead. Search natural spoken vocabulary across different vowel environments and consonant frames, not dozens of variants of the same root. Find additional pairs even if only one member has recordings. For dental–alveolar specifically, investigate documented lexical homographs and minimal examples in academic sources, including the predecessor's conditional എന്നാൽ / നിന്നാൽ homograph leads **as distinct homograph cases, not as a minimal pair with one another**. Verify the two cited UCLA pseudo-triplets (entries 8–10 and 13–15) rather than copying them into strict sets; look for additional research stimuli or lexical sets that truly keep all other segments constant.

Search for new strict three-way nasal triplets, but do not force them. If no verified triplet exists in inspected sources, explain the functional-load and distribution constraints with credible evidence and retain separately labeled matched binary contrasts. Controlled nonword/syllable stimuli and homograph elicitation may be valuable for future research but are not genuine standalone real-word minimal triplets. Keep them in a distinct optional reference backlog, not the requested primary count. Do not fabricate a word or quietly use a different vowel or onset to complete a triplet.

### 3.4 Discovery targets and saturation

The previous audit reported 10 Malayalam V1 nasal candidates, 14 V2 and 41 total. Make a serious effort to find 15–25 or more practical strong candidates if the evidence supports it, with particular effort beyond the inherited 41. This is an aspiration, not a quota, floor for scientific validity or reason to relax gates. If the best defensible total remains ten or fewer, report that result and why. Seek several robust everyday contrasts across different vowel frames, as many speaker-matched existing recordings as genuinely available, and a stronger dental-specific inventory. Do not stop at an arbitrary numeric target; stop when the defined searches are exhausted, yields are diminishing, or a specific access/compute limit is reached.

Report search coverage by resource and bin: number of dictionary records/index scope, audio metadata records, normalization rules, exact query variants, candidate-generation method, new hits per pass, unreviewed queues, access restrictions and last checked date. Distinguish exhaustive enumeration of an accessible snapshot from partial search of a larger collection. Never claim to have exhausted all Malayalam vocabulary. Compare Malayalam to other tracks using the same evidence thresholds and explain why their counts are not a direct measure of phonemic diversity.

## 4. Existing native audio — search from corpus to pairs as well as pairs to corpus

The earlier audit downloaded 66 files after verifying 199 file pages. We need to know if that search missed many usable existing recordings, especially in Malayalam's large public pronunciation collections. Do not repeat only the same candidate-by-candidate queries; index and invert the audio corpus. Search all five primary tracks and secondary sets, with deepest coverage for Malayalam.

### 4.1 Source families and reproducible acquisition

- **Lingua Libre / Wikimedia Commons:** inspect actual Malayalam language collection(s), including the previously described Malayalam 50K corpus, contributor inventories and relevant category/subcategory paths. Verify what “50K” refers to, whether the collection is overlapping with other category totals, and the current accessible size. Use MediaWiki API continuation, exact titles, imageinfo metadata, redirects, category membership, or lawful public dumps. Cache the results; retain query URLs/parameters, snapshot dates, pagination completion and failures. Search Malayalam contributors Vis M, BhagyaMohan, Netha Hussain and other genuinely relevant credited speakers; do not limit discovery to those three. Do the equivalent for Kannada, Marathi and Tamil, including legacy `Ta-...` files, other naming conventions and non-Lingua Libre material. Verify native language and attribution from item-level evidence; filenames are not always reliable.
- **Reverse audio index:** index `(language, exact recorded word, normalized alias, credited speaker, uploader, actual voice evidence, session evidence, file ID, license)`. Group within each speaker/contributor and separately across speakers. Apply target-segment candidate generation to recorded words. Check dictionary membership and phonology for generated sets; search missing counterparts by exact title and alternative spellings. This is mandatory for Malayalam and should be attempted for the other tracks where metadata access permits. Report index coverage and newly discovered valid matches relative to the predecessor. Do not download every file from a giant collection merely to index it.
- **Existing academic and teaching recordings:** search phonetic archives (UCLA, LMU), Funetics, original supplementary files from perception/articulation studies, university repositories, OSF, Zenodo, Dataverse, open course materials and credible dictionary audio. Inspect item-level media and rights; previous “reference-only” findings should be checked only when there is a new legal access/provenance lead, not bypassed. Include actual direct URLs, speaker context and reason for suitability or exclusion. Do not count the same recording mirrored by multiple sites as different native speakers.
- **Open speech corpora:** inspect actual OpenSLR IDs 63/64/65 and other relevant corpus metadata, manifests, word/transcript indices and speaker IDs; verify language, license and format independently. Consider other accessible Malayalam, Kannada, Marathi and Tamil human-speech datasets (e.g., publicly documented Indian-language corpora, Common Voice or open research datasets) only where metadata, rights and practical access permit. No account creation or wholesale multi-gigabyte downloads. Look for isolated-word recordings first. For sentence corpora, identify exact target utterances and speaker-specific matches using transcripts before acquiring selected permitted clips. A sentence containing a target word is not itself an isolated minimal-pair recording. If practical segmentation is attempted on a small bounded sample, preserve original context, alignment method, boundaries, coarticulation and uncertainty; keep sentence-extracted tokens in a separate inventory, not the standalone-word gold set. If selective retrieval is impractical, provide a documented future lead without downloading the entire corpus.
- **Pronunciation dictionaries and previously overlooked sources:** verify Wiktionary-linked Commons audio, native educational/pronunciation resources, open dictionary repositories and actual published phonetic stimuli. Forvo or other restricted sources can be reference-only if their terms allow listening; do not scrape or redistribute restricted files. TTS is not native human evidence and does not enter the real-word native corpus. Do not spend on providers.

For every candidate, record each material search outcome: not yet searched, metadata inaccessible, partial index, searched no match, one side, both sides different/unconfirmed voices, same credited speaker, independently verified speaker provenance, file page only, downloadable, downloaded hash verified, decoded, rights unresolved, reference-only or licensed reuse candidate. Absence of a hit is not proof of absence. For known prior file leads, explain why each was rediscovered, rejected or unavailable. Give direct canonical file links and, where authorized, the media link and bundled local path. Record exact failure messages without exposing secrets.

### 4.2 Audio-first priorities for reducing volunteer workload

Rank the *incremental value* of a recording: a new strict contrast frame, an additional independently documented speaker, a missing member completing a pair/triplet, a previously uncovered region, a missing vowel/quantity/place bin, or a higher-quality replacement. Distinguish assets that already cover a word from complete speaker-matched sets. Avoid requesting volunteers to re-record a pair solely because old research overlooked it, but do not cancel the need for dialect-specific validation, matched-session recordings, repeated tokens or unfamiliar-speaker tests. Search both members, not merely the common word. For every V1 and high-value V2 candidate, mark the precise outstanding recording gap and why it matters.

Where several clips exist, select a provisional best review candidate using rights, documented speaker, actual target form, completeness, technical quality and low nuisance cues; retain alternatives. The earlier Malayalam pairs AM-005 (BhagyaMohan പനി / പണി, reported 0.16 dB RMS difference), AM-007 (Vis M കാനം / കാണം, 0.10 dB), AM-011 (Netha Hussain വാനം / വാണം, 0.15 dB), Kannada AM-012 (ಅನ್ನ / ಅಣ್ಣ, CC0, reported same day and 0.24 dB) and Marathi AM-001 (मन / मण) are sensible initial review leads, not automatic approvals. Include the Malayalam കലി / കളി / കഴി set if verified. Investigate whether more genuine same-speaker, same-session or diverse speaker examples already exist rather than relying only on these.

### 4.3 Rights, authenticity and provenance

For every candidate recording preserve original canonical title/ID, page URL, retrieval URL/date, contributor, separately attributed speaker if known, recorder/session evidence, original format, exact license/version and source license URL, attribution, source SHA-1 and local SHA-256, derivative hash, rights decision and changes. Verify permission separately for local listening/analysis, copying original media, modification, bundling/redistribution and app use. Apply attribution/share-alike where required; do not infer blanket rights from a collection name. Keep restricted/reference-only media out of the distributable ZIP. A license is not proof of human origin, dialect or phonetic validity. No synthetic clips, invented speaker labels, speaker biometric matching or scraping prohibited media.

## 5. Focused expansion and correction outside Malayalam

After the Malayalam pass and cross-cutting docket, run the same reasonable index-led search in Marathi, Kannada, Indian Tamil and Sri Lankan Tamil. Do not let the project become Malayalam-only. Prioritize missing counterparts and new strong candidates in weak bins, exact old leads and meaningful dialect evidence rather than repeating every completed documentary check without cause. For each track record new versus inherited counts, evidence tier transitions and search coverage. Keep coastal Kannada/Karavali distinct where documented; Varhadi and other Marathi merger patterns must not be silently treated as standard; maintain Indian/SL Tamil distinctions. Search for ordinary/retroflex laterals and approximant only where the language genuinely supports the contrast. No numerical requirement that every language have the same number of pairs.

Check all previously claimed secondary audio and search additional strict two-way/three-way secondary sets, particularly in Malayalam/Tamil. If it is efficient, derive nasal and lateral candidates from the same indexes in one pass; keep their inventories separate. Prioritize primary nasal completeness first if resources are limited. If any phase remains partial, produce a checkpoint and precise unfinished queue rather than claiming finality.

## 6. Audio review, confound control and eligibility

For lawful downloaded assets, run reproducible objective QC on originals and any research-only normalized copies. Preserve originals losslessly. Inspect decoding, true duration and active speech duration, silence/padding, peak/clipping, DC offset, RMS and loudness with documented method, onset/offset discontinuities, transient clicks/pops, background noise and noise-floor estimate, codec/sample rate, duplicated bytes or tokens and suspicious truncation. Prefer existing pipeline and tools; do not invent complex DSP. Previous complaints included loudness mismatch and audible popping. A gentle processing experiment may be useful for review, but avoid aggressive denoising, trimming or filtering that erases natural vowel transitions or other legitimate retroflex cues. Do not force equal vowel formants/durations or claim formants alone prove place of articulation. Report actual pre/post measurements and processing commands; retain original and processed paths separately. Do not add artificial answer cues through volume, padding, codec, filenames visible to learner, or sound-category-specific processing.

Create a blind non-scored review board for the strongest candidate recordings and uncertain cases: randomized anonymous IDs; individual playback; original vs processed (separate, explicitly labeled review mode); hidden spelling/IPA/meaning and speaker metadata until reveal; source, rights and QC shown after reveal; reviewer inputs for intended word, target place, other differences, naturalness, audible artifacts, confidence, reject/uncertain and comments. Provide offline export/import of review results or simple CSV forms; do not pretend this is a validated scoring trainer. Include same-speaker comparisons and unmatched examples separately. Mark the user's own listening feedback as usability/perceptual observations, not native lexical/dialect confirmation unless actually appropriate. A tool that can compute waveforms cannot thereby claim to have performed human phonetic listening.

Use independent statuses and evidence rules from the first mandate. A strong documentary V1 candidate is a validation candidate, not a native-approved item. A decoded openly licensed file may be ready for lawful local review while still ineligible for strict scoring. Near-minimal or unrelated comparisons never qualify as strict pairs. Production approval requires the inherited linguistic, speaker/session/confound, rights, technical and documented perceptual checks; don't weaken them. Record explicit blocking reasons for every false flag and distinguish unknown from negative. Do not force a volunteer to approve an item merely because an existing external study documents it; the documentary result and project-specific gate must remain separate.

## 7. Deliverables — a single corrected and expanded package

Generate a new versioned directory `final-phonetic-audit-closeout/` and export a ZIP named `Svarachanam_Final_Phonetic_Audit_Closeout.zip`. Make it self-contained for inspection and reproducible from the original inputs. Reuse predecessor schema and IDs where practical; include migrations and data dictionaries rather than silently breaking compatibility. The corrected registry must supersede the previous version *for research decisions*, without deleting originals. Preserve inherited verified data and provenance, include new findings, and record old/new status even if nothing changes. Use the predecessor's directory layout where helpful; the following files or clearly mapped equivalents are mandatory:

```text
final-phonetic-audit-closeout/
  README.md                         # what changed, how to inspect, input hashes
  FINAL_CLOSEOUT_REPORT.md            # answer the six decisions in §0
  CLOSEOUT_DOCKET.md                 # C01–C12 plus any new contradictions
  CHANGELOG.md                       # old → new claims, reasons, IDs, sources
  CHECKPOINT.md                      # complete/partial, reproducible next actions
  DATA_DICTIONARY.md                 # all statuses and exact counting units
  CANDIDATE_REGISTRY.csv/.json         # full corrected + expanded canonical inventory
  ORIGINAL_ID_CROSSWALK.csv           # all Gemini/GPT and predecessor IDs
  CLAIM_EVIDENCE.csv                 # claim-level primary source references
  SOURCE_REGISTRY.csv                # precise URLs, editions/pages, access, limitations
  COUNTS.json                        # generated counts with definitions
  OLD_VS_NEW_COUNTS.csv              # by track, contrast, tier, quantity, readiness
  NEW_CANDIDATES.csv                 # genuinely new lexical sets only
  MALAYALAM_EXPANSION_REPORT.md       # methodology, results, why count differs
  MALAYALAM_SEARCH_COVERAGE.csv       # corpus/dictionary index scope and pass yields
  DISCOVERY_LOG.csv                  # query, source, snapshot, results, coverage
  AUDIO_SEARCH_OUTCOMES.csv           # per-candidate and source family search status
  AUDIO_FILE_REGISTRY.csv             # verified metadata, rights, hashes, media paths
  AUDIO_PAIR_MATRIX.csv               # match IDs, candidate IDs, speaker/strictness
  AUDIO_QC.csv                        # original/derivative technical QC
  EXISTING_AUDIO_PRIORITY.md         # immediate reviewable sets and why
  RECORDING_GAP_MATRIX.csv           # what already exists, what still needs recording
  VOLUNTEER_DELTA.md                 # precise changes to earlier validation lists
  PERCEPTUAL_REVIEW_TEMPLATE.csv      # blind review, no invented answers
  VERIFICATION_LOG.md                # commands, exits, versions, failures
  indexes/                          # permitted metadata snapshots or reproducible manifests
  evidence/                         # allowed excerpts and source locators
  audio/                            # only distributable licensed assets and derivatives
  volunteer/VALIDATION/             # updated language/variety validation worksheets
  volunteer/PENDING_VALIDATION/      # proposed recording lists, clearly not approved
  volunteer/APPROVED/                # empty unless actual authorization and evidence
  scripts/                          # reproducible search, joins, generation, QC
  tests/                            # predecessor and strengthened closeout checks
  index.html                        # offline accessible research and blind review board
  SHA256SUMS.txt
```

Use actual individual CSV/JSON filenames, not a literal `.csv/.json` extension. Preserve full evidence rather than just attractive charts. Include complete local playable media for licensed review candidates if feasible; if media is missing, mark it unavailable and do not present a fake play button. Keep source-only and restricted materials outside the distributable package. Include hashes for all bundled files, excluding the checksum file itself. Avoid needless duplication of the original ZIPs and multi-gigabyte corpora. If the environment cannot export a ZIP, deliver actual output paths and explain the export limitation; do not invent a link.

The dashboard should be one high-contrast dark theme, readable bold native script and IPA, keyboard-accessible controls, clear focus, card-height rows and restrained icon-first SVG controls where appropriate. Offline, no remote dependencies, no automatic audio, no flashy animation. Show before/after counts with definitions; filters for language, contrast, tier, rights, strictness, speaker certainty, audio availability, new vs inherited candidates, unresolved issues and volunteer gaps. Include original evidence links and real playable local audio. This is a research artifact, not authorization to redesign the website.

### Volunteer delta requirements

Compare the old validation worksheets to the corrected lists. For each language/variety, supply additions, removals, changed senses/phonology, priority, and specific native questions. Separate existing-audio validation from new recording requests. Provide a compact first-pass validation sheet for everyday strict candidates and an exploratory sheet for disputed items; include instructions for context-dependent or homographic cases. Provide proposed ordered/randomized recording lists only for later use after sign-off, with unique words, item maps, consent/attribution guidance and matched-session repeated-token plan. Explicitly preserve the already-sent outreach status as reported by the user; do not send any emails or ask volunteers to duplicate already suitable recordings unnecessarily. No promises of approval or public distribution.

## 8. Strengthened independent testing and completion gates

Run the prior tests and add tests that would actually catch the present suspicions. Record tool versions, command lines, exit codes and real results. Required assertions include:

- Source-ID coverage and correct cardinality of mappings; 328 source rows/IDs and 264 predecessor canonical entries only if reproduced. No silent loss of senses, varieties, direction or target contrast. Validate new IDs and old-to-new migrations.
- Deduplication and normalization: reversed pairs, same word forms in different regions, homographs with distinct senses, atomic/legacy Malayalam chillus, meaningful vowel marks, gemination, same file with multiple aliases, and pairwise edges versus triplet sets.
- All report/docket/table/dashboard counts generated from same canonical data; distinguish original rows, unique sets, assets, matches, speakers and sessions. Missing AM-028 or other missing match IDs cannot be disguised. Detect duplicate/invalid/missing refs, count mismatches and arithmetic errors.
- Reject strict-scoring eligibility when non-target phonemes differ, a candidate is F/X/U/conditional without resolved evidence, words are mismatched to recordings, actual voice/session evidence is inadequate, licensing is missing or perceptual QC is pending. Test adversarial examples from C04 and Booradleyp. Do not write a simplistic character-distance test and present it as phonology verification; these assertions test data/gates, not language truth.
- V1 evidence must cover all exact lexical members, intended sense, language/variety qualifier and phonological minimality argument; inferred IPA explicitly tagged. Every new candidate receives same evidence standards as old ones. All 41 inherited Malayalam rows, all predecessor V1 primary rows, all newly adopted entries and all actual audio matches reviewed or explicitly listed as outstanding.
- Verify original/decoded media identity, full decode, SHA-256 and source SHA-1 where available, duration and QC output, attribution/rights, local file existence, no duplicate counting, no restricted assets in ZIP. No production-ready item lacking required review evidence.
- Volunteer lists consistent with registry and readiness; dialect-specific IDs and randomization intact; no fabricated consent. Every V1/high-value V2 item has search status and a recording-gap decision or explicitly unknown.
- Verify actual browser loading, accessible layout/focus, filter consistency, blind reveal behavior, local playback references and export of review form where possible. Report if browser or human listening is not available. No auto-play or external dependencies. Rebuild deterministic summaries and verify ZIP extraction/checksums from a clean directory.

Report failures as well as passes. Add at least one negative fixture for each critical invariant so tests demonstrate detection of an invalid case, not only successful processing of today's files. A test suite that checks file existence cannot certify dictionary evidence, sound quality, speaker identity or native minimality.

### Final status labels

- `COMPLETE_RESEARCH_CLOSEOUT`: mandatory C01–C12 checks answered with evidence or explicitly bounded human-only/unresolvable verdicts, Malayalam index-led search executed to documented coverage/saturation, all mandatory search families attempted with access limitations documented, corrected registries and gap lists generated, and relevant reproducibility checks completed. A missing predecessor ZIP, major unprocessed registry section or unexecuted mandatory search should normally prevent this status; explain exceptions rather than declaring success by default.
- `PARTIAL_RESEARCH_CLOSEOUT`: missing essential inputs, unfinished queries, unreviewed candidates or unresolved computational checks. Deliver exact completed work and resumable next steps.
- `PRODUCTION_DATA_READY`: independent of both above; true only for actual entries clearing full inherited gates. Report number of qualifying sets, and whether sufficient diversity exists for any proposed scored mode. It may legitimately remain false. Human review, regional expertise or permissions may remain outside Codex's capabilities; list these accurately, not as AI research failures to fix with hallucinated evidence.

## 9. Final report to the user — decision-focused, not another essay

Begin with the verdict: whether the remaining contradictions are resolved, whether Malayalam's low count was a search/linguistic issue, and how many more defensible candidates and existing recordings were actually found. Provide exact generated counts and source pointers. Include the following tables:

1. **Correction table:** previous reported value, reproduced predecessor value, corrected value before expansion, final expanded value, exact reason for difference. Include 83/17 join, 328/264 mapping, all audio totals and missing AM-028, strict/conditional/familiarization splits, reuse-ready and production-ready counts.
2. **Per-language lexical table:** old/new V1, V2, F, X, U, newly discovered strict documented vs inferred sets, existing audio coverage, distinct speaker coverage and native validation still needed. Separate primary and secondary tracks and regional evidence. Include a Malayalam place × quantity × vowel/position breakdown and explicit dental–alveolar results, with any confirmed strict triplets versus near-minimal examples.
3. **Existing recording table:** every useful complete or partial set (or link to full registry), exact words/senses, target labels, language/variety, source file links, credited/confirmed voice distinction, rights, raw/processed QC status and safe current use. State how many *new* unique audio assets and matches were found, not just re-counted. Highlight the best immediate non-scored review sets and the new Malayalam material.
4. **Acquisition gap table:** which strong pairs already have one or more usable licensed recording candidates, which need a missing counterpart, which need region/speaker/session evidence or technical replacement, and which truly have no hit in searched sources. Include existing recordings awaiting validation and new volunteer priorities; do not equate “no hit” with nonexistence.
5. **Unresolved human/technical issues:** exactly what needs a native speaker, blind listening, further access or evidence, why automated analysis cannot settle it, and how to proceed without another broad AI report.

Give paths for the ZIP, offline dashboard, corrected registry, source/evidence logs and volunteer delta. State what was actually executed, the search scope, actual test results, network/access limitations and remaining tasks. Include a short recommendation for the next decision, but DO NOT implement that next development phase. The desired result is a reliable final research baseline from which we can plan once, rather than continuing a loop of AI-generated contradictory reports.

## 10. Efficient execution order

1. Locate inputs, verify hashes, establish baseline and preserve a checkpoint. Audit predecessor scripts/registries and reproduce counts.
2. Resolve C01–C12 as far as existing evidence allows; queue genuinely missing material for targeted searches.
3. Build Malayalam lexical and audio indexes, run both lexical-first and audio-first candidate discovery, inspect direct evidence and update corrected registry. Iterate targeted unresolved bins until documented saturation or a specific limit.
4. Extend targeted indexing and missing-counterpart searches to other tracks and secondary contrasts. Verify file metadata, download selected lawful useful clips, decode and QC. Preserve alternatives and prior findings.
5. Generate corrected consolidated datasets, precise volunteer delta and audio review board. Run the stronger tests and verify reports, counts and ZIP. Maintain checkpoint after each stage with completed IDs and exact pending actions.
6. Deliver final results with candid status and evidence. Do not wait on volunteer replies, contact anyone or repeat already verified work simply to make the report longer.

Prioritize correctness and actual new evidence over prose volume. Use high reasoning where needed; deterministic joins, indexes and tests should do the mechanical work. No arbitrary quota, unsupported confidence promotion, fabricated listening, invented source or claim of exhaustive coverage without proof. If constraints prevent full completion, deliver the maximal verified partial package and exact restart instructions. Start now.
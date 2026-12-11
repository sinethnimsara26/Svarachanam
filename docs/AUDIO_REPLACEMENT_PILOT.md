# Goal #022 · Tamil replacement-source review

Open [local Audio QA](http://127.0.0.1:8765/qa/#replacement). Start with **தினை / திணை**, both at **Gain-matched mono** and a fixed comfortable listening volume. Note recognizable background cues, speech naturalness and relative loudness; repeat at original level if useful. Try **கனி / கணி** second (timing differs more). The previous **பனி / பணி** DFN3-45 comparison is below, as a separate reference, not a matched comparison across speakers or words. Save notes locally for the exact pair, shared version and two SHA-256 hashes.

## Sources and decisions

Two Tamil pairs, four isolated tokens, one credited creator/likely speaker, Booradleyp. Wikimedia Commons lists own work and **CC BY-SA 3.0** on each file. Wiktionary linked the Commons recordings and documents the lexical forms; the shared intervocalic nasal is alveolar ன் /n/ versus retroflex ண் /ɳ/, not dental ந். The initial /t̪/ in the millet pair is not the target. Pronunciation, dialect, native-speaker status, session and microphone are not independently verified. Same attribution and upload proximity support pairing but do not establish conditions. No candidate is accepted as cleaner or promoted.

| Pair | Ordinary | Retroflex | Matching evidence |
|---|---|---|---|
| Millet / class | [தினை](https://commons.wikimedia.org/?curid=17924592) /t̪inai̯/, foxtail millet | [திணை](https://commons.wikimedia.org/?curid=17924572) /t̪iɳai̯/, class or poetic landscape | Same creator/project/date; uploads 48 seconds apart; same vowel and length context |
| Fruit / calculate | [கனி](https://commons.wikimedia.org/?curid=16750025) /kani/, fruit | [கணி](https://commons.wikimedia.org/?curid=16746682) /kaɳi/, calculate/count | Same creator/date; uploads about 2 h 47 min apart; duration confound, lower priority |

- **Commons/Lingua Libre and Wiktionary:** Tamil category search found only the existing Sriveenkat பனி/பணி; no complete alternate in the inspected quoted search for மனம்/மணம், பனம்/பணம், கனம்/கணம் and தனி/தணி (the தணி request hit HTTP 429). The batched Wiktionary media query exposed the four accepted Commons source leads. It also exposed Malayalam കന്നി/കണ്ണി (Vis M) and പനി/പണി (Vis M and BhagyaMohan), with Commons per-file CC BY-SA 4.0 and contributor metadata. These are unacquired fallback leads: different recording dates within each pair, native phonetic and condition checks still required. No Malayalam audio was copied into Tamil QA.
- **OpenSLR [65](https://www.openslr.org/65/) / [63](https://www.openslr.org/63/):** official pages describe native speakers, CC BY-SA 4.0 and Google copyright. Searched all 8,417 transcript rows across four indexes for exact target words and alternate pairs. Tamil பனி appears once (`taf_01484_01464008937`); no பணி row shares that visible ID prefix. Malayalam കന്നി/കണ്ണി occurs in both sets; male filenames `mlm_03048_00321277160` and `mlm_03048_00840629445` share a prefix but have different sentence contexts and the catalog does not establish what that prefix attests about speaker/session. Female lists have no common prefix for those words. The Tamil female ZIP supports one-byte range requests, but no extraction pursued: unmatched or undocumented conditions, sentence boundaries/coarticulation and isolated Tamil options already found. No corpus WAVs downloaded. HF official mirror metadata lists CC BY-SA 4.0; no mirror shards fetched.
- **External references only:** [Funetics Jaffna Tamil](https://www.funetics.com/topic/j3) lists playable மனம்/மணம்; no reuse grant established. [UCLA Tamil](https://archive.phonetics.ucla.edu/Language/TAM/tam.html) lists archive audio/varieties; [UCLA Malayalam](https://archive.phonetics.ucla.edu/Language/MAL/mal_word-list_1973_01.html) entries 9–10 and [LMU](https://www.phonetik.uni-muenchen.de/studium/skripten/languagedemos/Demos/malayalam.html) document alveolar and retroflex Malayalam geminate comparators, not interchangeable with the separate dental example. No audio reuse grant confirmed. Cambridge JIPA remains link-only per #022. No copying, embedding or unlicensed playback in QA.

## Measurements and reproducibility

Four Ogg originals (121,056 bytes), date retrieved 2026-12-11. Approximately 4.50 MB combined new audio and transcript/range traffic, excluding small public metadata pages; no large downloads or new tooling. Under 1 MiB of new generated candidate audio plus retained sources on disk. [Pinned source metadata](replacement-022-sources.json) and [measurement/hash inventory](replacement-022-measurements.json) record exact names, URLs, CC license, source SHA-1 and raw/derived SHA-256, waveform peak bins and STFT summary. FFmpeg decoded each entire source. Source stereo is highly correlated (>0.98), not identical; original playback averages L/R for comparison while source bytes are preserved. Gain copies average L/R, then use the existing constant speech-active RMS normalizer (−20 dBFS target, −1 dBFS peak ceiling, PCM16). No filtering, denoising, trimming or timing change. The Ogg master is lossy; no lossless pre-encoding source or true-peak measurement established.

| Word | Duration | Raw peak / active RMS (dBFS) | Gain copy peak / active RMS | Gain copy first / last 80 ms RMS (dBFS) |
|---|---:|---:|---:|---:|
| தினை | 1.40 s | −3.1 / −15.4 | −7.8 / −20.0 | −50.7 / −50.8 |
| திணை | 1.80 s | −0.3 / −12.5 | −8.0 / −20.0 | −55.2 / −54.7 |
| கனி | 1.70 s | −4.4 / −17.7 | −6.7 / −20.0 | −53.1 / −51.8 |
| கணி | 3.30 s | −1.5 / −12.0 | −9.6 / −20.0 | −48.6 / −55.1 |

No decoded clipped samples. Waveform envelope bins show a larger duration/padding mismatch for கனி/கணி. The STFT fraction below 150 Hz ranges from about 1.1% to 3.2%, highest for திணை; it cannot identify whether the energy is speech, room noise or another cue. Old DFN3-45 files are shorter (0.87/1.04 s) and objectively lower in fixed edge RMS (−114.6/−77.8 and −98.0/−82.5 dBFS, respectively), but this does not prove the absence of the maintainer's specific cue or that the replacements are worse. Speech-free intervals, SNR, transcription and audibility are not verified. No personal listening claim.

```powershell
uv run --frozen python scripts/generate_replacement_qa.py
```

Uses installed curl, FFmpeg and the existing Python analysis environment. Originals and copies go under ignored `web/qa/generated/replacement/`; the QA UI only fetches local validated paths and checks playback bytes. To acquire a stronger pair later if needed: one consenting native speaker, same quiet room/mic/distance, alternating randomized words, 3–5 unchanged takes per word, explicit open redistribution consent and native phonetic verification. Stop here for review.

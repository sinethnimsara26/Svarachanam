# Goal #014 — Short-token loudness audit

2026-12-10. Baseline `fe2ba77d9ad901dfb11c585998fc8694c7e03325`, reviewed at [the localhost comparison](http://127.0.0.1:8765/). The report concerns **பணி sounding louder than பனி**. That is a perceptual observation. No diagnosis of the listening chain or human loudness is possible from file measurements alone.

## Live playback and asset identity

- The existing Python Svarachanam listener on `127.0.0.1:8765` served the checkout's `web/` bytes. No server restart was needed. Across all 14 WAVs, no-cache HTTP SHA-256 matched disk. All pilot original and derivative SHA-256 values matched their manifest. The verification sample has a manifest source SHA-1 only. Its source SHA-1 matched, and its two SHA-256 fingerprints were measured separately and checked against Git.
- Chrome's observed `playing` events selected `tam-001-normalized.wav` and `tam-002-normalized.wav` in Compare, with durations 0.870476 s and 1.035918 s, element volume 0.8, rate 1 and element unmuted. Library correctly used the original only when requested. WASM-led Blind used a normalized N-pair asset at the same settings. The test browser's output was muted; no physical audition took place.
- Before edits, CDP cache-disabled requests returned HTTP 200 without disk-cache or service-worker flags. A subsequent cache-enabled run used the same URLs and parameters; Chrome reported cached 206 responses for both files. The server sends `Last-Modified` and no ETag or explicit Cache-Control on WAVs. No wrong asset, stale-source discrepancy or gain difference was reproduced. Browser/OS/device enhancements and equalization on the user's output path remain unmeasured and unchanged.
- Code inspection found no equalizer, automatic gain or second normalization in the app. The browser check observed zero Web Audio context constructions while exercising these modes. The regression suite also checks original replay and stopping prior playback when changing recordings or mode.

## Measurements

Reproduce from the repository root with the already-installed NumPy, SciPy, SoundFile and FFmpeg on PATH:

```powershell
uv run --frozen python scripts/audit_loudness.py --output docs/audio-loudness-audit-014.json --live-url http://127.0.0.1:8765/
```

Omit `--live-url` to measure offline. The [machine-readable audit](audio-loudness-audit-014.json) includes file paths, exact hashes, tool versions, gain-fit residuals, 20 ms envelopes, gate thresholds, inactive energy, p50/p80/p90 frame statistics, band-energy fractions and projected candidate differences. All files are 44.1 kHz, mono, PCM16 and decoded in SoundFile and FFmpeg. Source and derivative frame counts match for every token. No file hit the PCM rails. The fitted linear gain reproduces each derivative within about half a PCM16 quantization step. None of the six pilot processing reports showed a peak ceiling constraint; the separate verification sample intentionally uses the older peak-only target.

| Token | Version | Duration s | Active ms | Peak dBFS | True peak dBTP | Full RMS dBFS | Active RMS dBFS | Active K dB re FS | K p80 dB re FS | Integrated LUFS |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| பனி | Original | .870 | 380 | -0.24 | -0.2 | -19.35 | -15.76 | -14.84 | -12.14 | -17.3 |
| பனி | Current | .870 | 380 | -4.49 | -4.5 | -23.59 | -20.00 | -19.08 | -16.38 | -21.6 |
| பணி | Original | 1.036 | 400 | -6.09 | -6.0 | -26.17 | -22.05 | -21.33 | -20.05 | -23.8 |
| பணி | Current | 1.036 | 400 | -4.04 | -4.0 | -24.13 | -20.00 | -19.28 | -18.01 | -21.8 |
| மணம் | Original | 1.036 | 680 | -8.91 | -8.9 | -25.85 | -24.02 | -23.17 | -19.72 | -23.4 |
| மணம் | Current | 1.036 | 680 | -4.88 | -4.9 | -21.83 | -20.00 | -19.14 | -15.70 | -19.4 |
| பல்லி | Original | 1.129 | 540 | -8.72 | -8.7 | -27.72 | -24.52 | -24.24 | -25.70 | -26.1 |
| பல்லி | Current | 1.129 | 540 | -4.20 | -4.2 | -23.20 | -20.00 | -19.72 | -21.18 | -21.6 |
| பள்ளி | Original | .989 | 500 | -0.69 | -0.7 | -17.88 | -14.92 | -14.63 | -13.98 | -16.5 |
| பள்ளி | Current | .989 | 500 | -5.77 | -5.8 | -22.96 | -20.00 | -19.72 | -19.06 | -21.6 |
| நீலம் | Original | 1.222 | 580 | -3.37 | -3.4 | -21.79 | -18.56 | -17.90 | -17.11 | -20.0 |
| நீலம் | Current | 1.222 | 580 | -4.81 | -4.8 | -23.23 | -20.00 | -19.34 | -18.54 | -21.4 |
| அரசு | Original | 1.407 | 800 | -2.46 | -2.4 | -18.18 | -15.73 | -15.04 | -12.37 | -16.3 |
| அரசு | Current | 1.407 | 800 | -1.00 | -1.0 | -16.72 | -14.27 | -13.58 | -10.91 | -14.8 |

The independent activity mask uses nonoverlapping 20 ms frames including the last partial frame, relative amplitude gate −25 dB and original floor −70 dBFS. The floor for the derivative is shifted by applied gain to reproduce the original activity mask. Frame levels are kept in time order. Leading and trailing sub-gate spans are estimates of low-level material and may include quiet speech. The method does not implement ITU-T P.56. For weighted stats, SciPy resamples only the measurement signal to 48 kHz and applies the two BS.1770-5 filters before mapping the same time edges. Active K is filtered mean-square dB relative to full scale. K p80 is the 80th percentile of active weighted frame levels. Neither is LUFS. The audit withholds the custom weighted comparison below 100 ms of activity. [ITU-R BS.1770-5](https://www.itu.int/rec/R-REC-BS.1770-5-202311-I/en) · [ITU-T P.56](https://www.itu.int/rec/T-REC-P.56/en)

FFmpeg `ebur128=peak=true` supplies oversampled true peak and conventional file integrated loudness. The audit excludes integrated readings without a usable 400 ms gated block. All measured files were long enough for the meter, but the short clips and relative position of padded 400 ms blocks limit interpretation. The 3 s short-term measure is unavailable for this entire set. No dual-mono correction was requested. None of these measurements claims the programme standard is perceptually validated for Tamil word pairs. [EBU Tech 3341](https://tech.ebu.ch/docs/tech/tech3341.pdf) · [FFmpeg filter documentation](https://ffmpeg.org/ffmpeg-filters.html#ebur128-1)

## Findings and decision

**N, second minus first.** Raw full RMS was −6.83 dB; current full RMS is −0.54 dB. Active RMS moved from −6.29 dB to effectively 0.00 dB. Current active K is −0.20 dB and integrated is −0.2 LU, while sample peak is +0.45 dB and true peak is about +0.5 dB. The second file is 165 ms longer, with 20 ms more gated activity. Estimated leading/trailing sub-gate spans are 240/250 ms for பனி and 320/316 ms for பணி. The second token has more relative energy in both 0–500 Hz (25.2% vs 14.2%) and 2–8 kHz (4.5% vs 1.6%) over gated frames. Time and spectral differences can change what stands out. They do not identify a cause in the user's listening chain, and no vowel-only level is claimed because no interval boundaries were auditorily verified.

**L and the other clips.** The second L clip measures +0.24 dB full RMS, effectively 0 dB active RMS and active K, but +2.12 dB weighted p80. Matching averages does not guarantee matching distributions. The unmatched மணம் has the largest pilot integrated value at −19.4 LUFS and 680 ms gated activity. The separate peak-normalized அரசு is a clear loudness outlier at −14.8 LUFS / −14.27 dBFS active and is excluded from pilot candidate targets. The dataset and training eligibility are unchanged.

Two analytic alternatives estimated constant gains from the original WAVs with a common target limited by +6 dB maximum boost and −1.5 dB sample/true-peak margin. The target is the median current pilot level or the lowest feasible peak/boost bound, whichever is lower. Trials used static gain predictions only. No normalized candidates were rendered, deployed or committed.

| Method | N-pair active RMS gap | N-pair active K gap | N-pair weighted p80 gap | L-pair active K gap |
| :--- | ---: | ---: | ---: | ---: |
| Current files | 0.00 dB | -0.20 dB | -1.63 dB | +0.01 dB |
| Match active K mean, predicted | +0.20 dB | 0.00 dB | -1.43 dB | 0.00 dB |
| Match weighted p80, predicted | +1.63 dB | +1.43 dB | 0.00 dB | -2.11 dB |

Matching weighted mean changes the N gap by only 0.20 dB and the largest pilot gain by about 0.41 dB. Matching p80 improves its own metric while creating larger mean mismatches, and it would make the already perceived-louder N token louder by the other metrics relative to its partner. Both simulations have predicted headroom, but neither justifies replacing the current audio. These data support high confidence in observed file integrity and app behavior under test, and low confidence in any specific perceptual cause. Prior studies control stimulus level but do not establish a universally correct loudness metric for these words. [Word loudness experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC3003730/) · [Phonetic training experiment](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0204888)

## Hands-on review

1. Open [local preview](http://127.0.0.1:8765/), choose **Compare**, and leave the contrast on **/n/ and /ɳ/**. Use one comfortable system volume and the same device throughout. Leave any enhancements as they are and note them if known.
2. Play **Ordinary N (பனி)** and wait for the clip to finish, then play **Retroflex N (பணி)**. Repeat in reverse order. If possible, ask someone else to select the order while you look away. Each comparison button uses the current normalized WAV.
3. Report which word sounds louder, or **equal / unsure**, and whether the judgment persists when the order reverses. Note if the difference sounds mainly like peak, duration or timbre. Repeat with the L pair as a comparison if helpful.

There is no baseline-versus-candidate A/B page because both alternatives remain numeric simulations. This review uses the actual shipped N pair with loudness acceptance pending. Native Tamil label verification remains a separate prerequisite for scoring.

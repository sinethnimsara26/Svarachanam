# Goal #018 — stronger denoising trials

Goal #019 adds the final [18/30/45 dB comparison and digital channel checks](AUDIO_CHANNELS_AND_STRENGTHS.md). The original #018 results below remain a historical checkpoint.

## Listen on localhost

[Open Audio QA](http://127.0.0.1:8765/qa/). The two-word selector starts on **FFT moderate**, with **FFT strong** and **DeepFilterNet 3** as alternatives. Both words use the selected treatment. The same-word section provides each recording and its signed residue at playback gain 0.8. The segment tool uses the aligned full-length candidates. Feedback is associated with word, treatment and exact WAV hash. Older revisions remain available in their original browser records.

## Actual Windows run

Reused DEV-014's FFT implementation at `f4561cb`. Ran the full generator on the two existing hash-verified Tamil recordings. Produced six mono 44.1 kHz PCM16 candidates and six signed Float32 residues. The FFmpeg fixed-floor settings are exploratory. The measured alignment correction was 1,102 samples for both FFT strengths. DeepFilterNet 3 used the official Windows v0.5.6 CPU binary, 250 ms padding, SciPy 44.1↔48 kHz polyphase resampling, `--compensate-delay --atten-lim-db 18`, and no post-filter. Measured residual alignment lag was zero after CLI compensation. Output lengths equal their corresponding baselines. No clipping, gain correction or residue attenuation was needed. The strict review ceiling is −1.5 dBTP.

| Word | Method | Early RMS change | Active RMS | Active K-weighted RMS | True peak |
| --- | --- | ---: | ---: | ---: | ---: |
| பனி | Shipped baseline | — | −20.00 dBFS | −19.08 dB re FS | −4.5 dBTP |
| பனி | FFT moderate | −1.20 dB | −20.00 | −19.09 | −4.5 |
| பனி | FFT strong | −2.62 dB | −20.00 | −19.09 | −4.5 |
| பனி | DeepFilterNet 3 | −18.69 dB | −20.21 | −19.29 | −4.7 |
| பணி | Shipped baseline | — | −20.00 dBFS | −19.28 dB re FS | −4.0 dBTP |
| பணி | FFT moderate | −1.55 dB | −20.00 | −19.29 | −4.0 |
| பணி | FFT strong | −3.79 dB | −20.00 | −19.29 | −4.0 |
| பணி | DeepFilterNet 3 | −18.52 dB | −20.23 | −19.55 | −4.4 |

Early refers to 100 ms through 30 ms before the baseline's first approximate voiced estimate, ending at 230 ms for ordinary N and 302 ms for retroflex N. This window can contain quiet speech or breath. The generated report compares the aligned waveform, RMS/peak and 20 ms Hann spectral envelopes in the early, voiced-transition and final 100 ms windows. The transition window includes the initial vowel and potential consonant/vowel changes; it is not a phonetic segmentation. For retroflex N, the median absolute matched-frame F2 difference was 6.6, 34.0 and 52.9 Hz for moderate, strong and DeepFilterNet respectively. The corresponding voiced-transition residual RMS was −64.79, −59.10 and −42.65 dBFS. Residue also has voiced-region energy, especially for DeepFilterNet; these settings can alter speech. No human audition, noise identification or phonetic preservation was established. The maintainer's rejection of edge-only cleanup stands and FB-035 / KI-007 remain open.

## Reproduce the offline model trial

The [official v0.5.6 Windows release](https://github.com/Rikorose/DeepFilterNet/releases/tag/v0.5.6) supplies `deep-filter-0.5.6-x86_64-pc-windows-msvc.exe` (26,912,256 bytes). GitHub release metadata provided no published digest; the retrieved artifact's recorded SHA-256 is `75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915`. The pinned source declares MIT OR Apache-2.0 and includes its default DFN3 model in the binary. No separate model packages, installers or network processing were used. The binary and weights are not redistributed here.

```powershell
uv run --frozen python scripts/generate_denoise_trials.py --deepfilter PATH-TO-VERIFIED-CLI
```

Omit the flag for the four FFT trials alone. The ignored `web/qa/generated/denoise_review.json` records full metrics, sample indices, Praat tracks, source and derivative hashes and attribution. [Checkpoint inventory](denoise-018-checkpoints.json)

The maintainer's clarified review of both current-normalized and edge-only options found them audibly identical, with no improvement of the distracting retroflex background cue. This is a failure of the existing edge-only treatment to solve the reported problem, not proof of identical PCM. No exact noise-only region or event identity is yet established.

## DEV-014 preparation (historical)

`uv run --frozen python scripts/generate_denoise_trials.py`

After existing edge QA generation, the new helper writes two genuinely different full-recording FFT candidates for each of the two N words, with residuals and a separate `web/qa/generated/denoise_review.json`. It uses FFmpeg afftdn moderate (nr=12, nf=-55) and strong (nr=24, nf=-48), generic white-noise assumptions and fixed floor. These parameters are exploratory engineering choices, not a measured stationary noise profile or a predicted exact attenuation of the nuisance cue. Inputs are hash-verified; no originals or shipped derivatives are overwritten. Pad, estimate filter delay by bounded correlation, crop aligned output to exact original length, apply attenuation only if needed for sample headroom, record parameters, gains, hashes, metrics and Praat tracks. Signed residue is saved as float and any attenuation recorded. The alignment check is a coarse guard, not proof of phonetic preservation. A true-peak and full speech comparison still need local verification.

Synthetic execution in ChatGPT's Linux environment: both filters ran on a one-second 44.1 kHz tone with an amplitude envelope and seeded additive noise; each returned finite, changed samples of identical length, measured lag 1102 samples, correlation >0.999, unity gain. First-100-ms RMS dropped 8.32 dB and 16.98 dB respectively. Four invalid-input cases (silence, nonfinite, stereo, out-of-range) rejected. This is a synthetic smoke test of fft_trial, NOT measurements or listening of the Tamil clips. The published generator has an additional explicit final source-check exception replacing the local assertion. Full generator/Windows/browser tests not yet run. Container network DNS prevented direct raw GitHub WAV download.

## Further method

Try a bounded stronger speech-enhancement comparison (official DeepFilterNet offline CLI, or equivalent verified local implementation). Verify version and code/model licenses, supported Windows binary or lightweight fallback, offline execution, 48 kHz input requirements, deterministic delay compensation and sample-rate conversions. No cloud upload. No large dependency/model installation spree. Reference: https://github.com/Rikorose/DeepFilterNet and https://github.com/Rikorose/DeepFilterNet/releases. FFmpeg options: https://ffmpeg.org/ffmpeg-filters.html#afftdn. Research caution: https://pubmed.ncbi.nlm.nih.gov/42721005/ — enhancement may alter acoustic phonetic measurements. A model result is a trial, not approved training audio.

If denoising cannot eliminate the cue without objectionable speech changes, replace the problematic source with another verified appropriately licensed native pair rather than endlessly processing it. Goal #018 delivers playable alternatives, not a dataset expansion. Both words must be processed using the same settings per pair variant. Preserve original/normalized and existing edge-only candidate, unscored eligibility, SVG rule and CLI/headless workflow.

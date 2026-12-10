# Goal #019 audio balance and final strength review

[Open Audio QA](http://127.0.0.1:8765/qa/).

1. Open **Left/right audio check**. At a comfortable fixed volume, play the centered tone through the normal and explicit dual-mono routes. Compare the same selected recording through both routes. Save your balance result against the last route.
2. In **Compare cleanup versions of ONE word**, play **பணி** at the 18, 30 and 45 dB limits. Check the background cue and whether speech still sounds natural. Residue controls play the signed difference at the same gain. The signal in a residue can include speech.
3. In **Compare TWO different words**, select one version and play both cards. The default is the previous 18 dB version. No candidate is accepted for production.

## Stage A · Digital balance

Stage A was completed before generating either new strength. Actual original, normalized, edge, FFT and DFN3-18 recordings and residues were checked using HTTP SHA-256 and FFprobe. The headless browser decoded these single-channel 44.1 kHz WAV files to one channel at its 48 kHz context rate. The live graph was instrumented at buffer-source start and the decoded buffer, offsets, gain and speaker channel settings were mirrored in an independent two-channel OfflineAudioContext. The live destination advertised two channels, explicit mode and speaker interpretation. The normal route uses one gain node at 0.8 plus the existing segment ramps; there is no panner or second gain stage.

Whole-file and faded segment renders had nonzero matching left/right RMS and peaks, maximum absolute sample difference **0.0**, correlation **+1.0** and matching polarity. The equal control passed. The left-only control returned zero RMS on the right. The unequal-gain control returned half the left RMS on the right and failed equality despite correlation +1.0. The normal and explicit dual-mono routes produced matching rendered metrics for the same 440 Hz reference and selected speech. The tone peak is bounded at 0.07 before common gain, with 30 ms envelope ramps. The unmodified learning player was separately observed advancing with HTMLAudioElement volume 0.8, playback rate 1 and mono source WAV. No hardware endpoint or system output was measured.

Final verification covered 30 files and 36 rendered cases, including eight new strength and residue files. Across cases, per-channel linear RMS ranged from 0.000416 to 0.143250 and the highest sample peak was 0.777347. The [numeric channel inventory](channel-019-checkpoints.json) records the per-file evidence. No project-side imbalance was demonstrated in these paths. If the reported balance persists, compare the same reference in a different player or another set of earbuds at a comfortable volume. Windows balance and spatial audio settings can be inspected manually. The app does not change device configuration or compensate individual ears. See [W3C speaker upmix](https://www.w3.org/TR/webaudio-1.0/#up-mix) and [test evidence](TEST_RESULTS.md#goal-019--2026-12-11).

## Stage B · Bounded comparison

Reused the pinned [DeepFilterNet v0.5.6 Windows CLI](https://github.com/Rikorose/DeepFilterNet/releases/tag/v0.5.6) and embedded DFN3. Ran only 30 and 45 dB limits against the same shipped mono source. Kept 250 ms padding, polyphase 44.1↔48 kHz, CLI `--compensate-delay` and disabled post-filter. Both strengths measured zero residual alignment samples after compensation. The four new PCM16 WAVs are distinct, mono, nonclipping and exactly as long as their respective baselines. No level matching or residue attenuation was needed. Earlier files and their identities were preserved.

| Word | Version | Early RMS change (dB) | Active RMS (dBFS) | Active K (dB re FS) | True peak (dBTP) | Voiced residue RMS (dBFS) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| பனி | Current normalized | 0.00 | −20.00 | −19.08 | −4.5 | — |
| பனி | DFN3 18 dB | −18.69 | −20.21 | −19.29 | −4.7 | −50.23 |
| பனி | DFN3 30 dB | −29.14 | −20.23 | −19.32 | −4.7 | −49.30 |
| பனி | DFN3 45 dB | −32.85 | −20.24 | −19.32 | −4.7 | −49.07 |
| பணி | Current normalized | 0.00 | −20.00 | −19.28 | −4.0 | — |
| பணி | DFN3 18 dB | −18.52 | −20.23 | −19.55 | −4.4 | −42.65 |
| பணி | DFN3 30 dB | −31.06 | −20.28 | −19.61 | −4.4 | −41.75 |
| பணி | DFN3 45 dB | −41.76 | −20.29 | −19.62 | −4.4 | −41.52 |

Early is the same exploratory window used in #018, not an identified noise-only region. For **பணி**, 30/45 dB reduced early RMS by another 12.54/23.24 dB versus DFN3-18. They changed 42,066/42,325 aligned PCM samples versus DFN3-18. Matched-frame median F2 difference versus DFN3-18 was 8.5/11.0 Hz. Versus baseline it was 42.0/46.7 Hz. Voiced-transition residual energy increased by about 0.90/1.13 dB versus the 18 dB treatment's residual against baseline. Tail residual RMS was −53.86/−53.67 dBFS, compared with −54.61 dBFS at 18 dB. These are signals to listen for altered speech, not measures of how recognizable the noise or pronunciation is. No human or native auditory judgment was performed.

```powershell
uv run --frozen python scripts/generate_deepfilter_strengths.py --deepfilter PATH-TO-PINNED-V056-CLI
```

Requires the valid #018 `denoise_review.json` and existing DFN3-18 assets. It writes a separate manifest and new review files under `web/qa/generated/`. The full generated report contains windowed spectral envelopes, F0/formant tracks and comparisons against both normalized and DFN3-18 references. [SHA-256 and attribution inventory](deepfilter-019-checkpoints.json). All recordings and derivatives retain Sriveenkat / Lingua Libre / Wikimedia Commons credit and CC BY-SA 4.0.

If neither new treatment improves the cue while keeping pronunciation acceptable, the next bounded decision is to replace the noisy source with an appropriately licensed native recording. No promotion or further tuning is part of this checkpoint.

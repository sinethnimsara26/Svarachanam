# Edge noise audit — DEV-009

Baseline `13a7183fe569ea090d3d3f66277605b6a0a0ee5c`. Maintainer reports slightly louder retroflex N with earbuds, and a recognizable background cue at its start. Goal #014's equal active RMS and near-equal K-weighted energy do not rule out recording-specific cues.

ChatGPT retrieved and decoded all six normalized mono PCM16 WAVs through GitHub (not merely the manifest), calculated fixed-window RMS and 20 ms frame activity. Gate: max(-70 dBFS, maximum frame RMS minus 25 dB). Values rounded. Reproduce with the new read-only script: `uv run --frozen python scripts/audit_edge_noise.py` (Python reproduction not yet run).

| Token | First gated frame ms | First 100 ms dBFS | First 200 ms dBFS | Last 100 ms dBFS |
| --- | ---: | ---: | ---: | ---: |
| பனி | 240 | -53.18 | -55.12 | -61.46 |
| பணி | 320 | -52.78 | -52.85 | -53.47 |
| மணம் | 60 | -37.94 | -31.36 | -61.21 |
| பல்லி | 320 | -62.54 | -60.17 | -60.76 |
| பள்ளி | 240 | -65.91 | -64.14 | -59.18 |
| நீலம் | 260 | -52.42 | -55.06 | -65.86 |

N: second has 80 ms more leading sub-gate material, 2.27 dB higher first-200-ms energy and 7.99 dB higher last-100-ms energy. First 100 ms only differs by 0.40 dB. L also has 80 ms difference in first gated frame. These are potential nuisance cues, not verified noise-only intervals. Quiet consonant onset/release, breath and nasal energy may fall below the gate; the first 100 ms of மணம் already contains gated activity. No actual auditory verification or speech boundary annotation was performed.

## Toolkit and decision

- Praat GUI/TextGrid plus existing Parselmouth/SciPy: https://praat.org/manual/Intro_7__Annotation.html — inspect waveform, wide/narrow spectrogram, intensity, F0 and formant trajectories; annotate protected speech boundaries by listening. Install official GUI if absent.
- Audacity: https://manual.audacityteam.org/man/noise_reduction.html — optional official GUI for noise profiling and residue audition; desired speech in a noise profile may be removed. Do not use undocumented destructive edits.
- Existing FFmpeg afftdn and Praat spectral subtraction: https://ffmpeg.org/ffmpeg-filters.html and https://praat.org/manual/Sound__Remove_noise___.html — conservative stationary noise candidates only after identifying a legitimate profile.
- Optional Silero VAD: https://github.com/snakers4/silero-vad — independent approximate speech activity suggestion, not an exact phonetic cutter. Use small ONNX route if justified; no heavy Torch installation by default.
- Optional RNNoise and DeepFilterNet: https://github.com/xiph/rnnoise and https://github.com/Rikorose/DeepFilterNet — advanced offline enhancement candidates only if simpler cleanup fails. Check pinned versions, model licenses, resampling, latency and speech preservation. No blind neural enhancement of all training clips.
- Research: https://pubmed.ncbi.nlm.nih.gov/42721005/ reports that denoising may affect phonetic measurements. Existing references are leads, not proof any enhancer preserves Tamil retroflexes.

First annotate conservative boundaries and audition removed residue, standardize confirmed non-speech padding with short fades, preserve actual speech duration and natural dynamics. Compare baseline, edge-cleaned and if justified mild profile-denoised candidates; remeasure level after cleanup. Inspect protected speech waveform/formants/durations and listen for damage. Do not cut at an energy gate, suppress nasals, add category-specific noise or manufacture uniform speech duration. Preserve byte-identical originals and licensing. Uncertain clips must remain unscored or be excluded; replacing poor recordings is preferable to aggressive processing. No training audio changed or Windows tool installed in this checkpoint.

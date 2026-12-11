# Goal #024 · Replacement recordings: DFN3 and loudness

[Open Audio Review](http://127.0.0.1:8765/qa/#replacement). Start with **கனி / கணி**, compare **Matched** with **Cleaned — DFN3 45 dB (matched)** at a fixed comfortable volume, then try 30 dB if speech sounds less natural. Repeat for **தினை / திணை**. Note beginning air/breath, speech naturalness and perceived balance. The user reported no sharp voice-like cue comparable to the old retroflex recording, but audible initial air and a louder-sounding retroflex. Not native review or final acceptance. Keep old experiments in Advanced.

## Method and integrity

Four Booradleyp Commons sources, **CC BY-SA 3.0**. Byte-checked stereo Oggs and existing L/R-average gain-only mono WAVs remain untouched. Each setting starts independently from the pinned gain-only PCM. The verified v0.5.6 Windows DeepFilterNet binary (`75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915`, [upstream license](https://github.com/Rikorose/DeepFilterNet/blob/v0.5.6/LICENSE)) ran embedded DFN3 with 30 or 45 dB attenuation cap, no post-filter, 250 ms padding, polyphase conversion to 48 kHz and back to measured input rate, and `--compensate-delay`. All eight returned zero residual sample delay and correlation ≥0.999 rounded. The outputs retain full timing: no trimming, AGC, limiter, EQ or pitch processing. All actual inputs were 44.1 kHz; non-44.1 helper paths were tested with a stub CLI.

After DFN, one constant gain per token matches active K-weighted energy at −22 dB re FS; pair target can only go lower for headroom or to avoid boost. The existing 20 ms mask derived solely from the aligned gain-only baseline (−25 dB relative to maximum frame, floor −70 dBFS) is reused at each stage for a token. Excluded frames can still contain speech. This mask measures levels; it never gates playback or removes samples. Normalization uses K-weighted mean-square over that mask, not integrated LUFS. FFmpeg checked decoded true peak, and the loudest output was −10.0 dBTP (ceiling −1.5 dBTP). Browser playback retains common gain 0.8. No subjective equality claim: Matched already had effectively equal active RMS, while the fruit-pair K metric put **the ordinary token higher** by 0.75 dB, opposite the reported impression.

| Pair | Matched K gap | DFN3 30 K gap | DFN3 45 K gap | 45 dB after active RMS gap |
|---|---:|---:|---:|---:|
| தினை / திணை | 0.18 dB | <0.01 dB | <0.01 dB | 0.20 dB |
| கனி / கணி | 0.75 dB | <0.01 dB | <0.01 dB | 0.74 dB |

| Token | Duration | Original peak / true peak | 45 dB sample / true peak | First 80 ms change: 30 / 45 vs Matched |
|---|---:|---:|---:|---:|
| தினை | 1.40 s | −3.1 / −3.0 | −11.3 / −11.3 | −26.4 / −29.3 dB |
| திணை | 1.80 s | −0.3 / −0.3 | −11.8 / −11.8 | −13.9 / −14.3 dB |
| கனி | 1.70 s | −4.4 / −4.3 | −10.2 / −10.0 | −29.4 / −34.4 dB |
| கணி | 3.30 s | −1.5 / −1.4 | −12.5 / −12.4 | −30.6 / −39.3 dB |

Peaks shown in dBFS/dBTP respectively; both new settings have the same rounded peaks in this table. At 45 dB before the final gain, the first-window change was −27.3, −11.2, −34.1, and −38.3 dB. These are fixed windows, not verified breath/noise regions. Median absolute shared-track differences were 0 Hz F0 and at most 5.7 Hz F2; gating, frame matching and median values cannot rule out local consonant changes. Speech-active band fractions, full-clip RMS, edges, applied gain and hashes are in the [checkpoint inventory](replacement-024-checkpoints.json); full 20 ms envelopes are in generated `cleanup.json`. No threshold flagged major change, so the default is 45 dB; it remains provisional. Eight signed raw differences (Matched minus aligned DFN before final level gain) are preserved for technical inspection, at unity here (RMS −57.8 to −52.6 dBFS, ceiling −6 dBTP). Residue can contain speech.

```powershell
uv run --frozen python scripts/generate_replacement_cleanup.py --deepfilter PATH-TO-PINNED-V056-CLI
```

Run after the #022 pinned originals and gain copies are installed. The script verifies them before and after, stages all eight candidates and eight residues, then publishes a separate atomic `cleanup.json` in ignored `web/qa/generated/replacement/`. No audio binaries, production pack or eligibility changes. Human review is next.

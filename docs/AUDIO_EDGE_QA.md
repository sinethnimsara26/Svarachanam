# Tamil N audio QA lab

Goal #018 adds playable FFT and DeepFilterNet alternatives. Use the updated [denoising review instructions](AUDIO_DENOISE_TRIALS.md) for the current selector and new residue files.

Open the [local listening lab](http://127.0.0.1:8765/qa/) or follow **Audio QA** from the [prototype](http://127.0.0.1:8765/). Both routes use the persistent loopback server. The QA files are generated locally and serve no scored stimuli.

## Reproduce

From the review checkout with the locked Python environment and FFmpeg on PATH:

```powershell
uv run --frozen python scripts/audit_edge_noise.py
uv run --frozen python scripts/generate_edge_qa.py
uv run --frozen python scripts/audit_nasal_noise.py
```

The generator verifies the six original and normalized WAV pairs against the pilot manifest before it writes anything. It regenerates `web/qa/generated/`, which Git ignores. The UTF-8 report stores source and derivative SHA-256, sample indices, attribution, acoustic proxies, Praat voiced estimates and FFmpeg meters. The [checkpoint checksums](edge-qa-016.json) support local regeneration checks. Each token has independent waveform, energy and 8 ms / 40 ms STFT data on the source time axis. Praat F0 and formants are exploratory in short or weakly voiced segments. The energy gate gives possible edge intervals with low confidence. These can include breath, stop closure, speech or decay.

## Trials

| Word | Protected 44.1 kHz sample interval, end exclusive | First/last Praat voiced estimate | Active RMS | Active K-weighted RMS | True peak | Removed start / end RMS |
| --- | --- | --- | --- | --- | --- | --- |
| பனி / tam-001 | 3,528–36,624 (80–830 ms) | 260 / 630 ms | −20.00 dBFS | −19.08 dB re FS | −4.5 dBTP | −54.16 / −65.09 dBFS |
| பணி / tam-002 | 4,410–43,920 (100–996 ms) | 333 / 713 ms | −20.00 dBFS | −19.28 dB re FS | −4.0 dBTP | −52.96 / −57.64 dBFS |

The waveform, wideband/narrowband STFT and independent Praat voiced traces put strong speech activity well within these windows. The wideband frames with a bin stronger than −45 dB span approximately 249–693 ms and 324–723 ms respectively. The original late decay and generous quiet margins remain protected. Both trials zero the outer edges and use 441-sample half-cosine ramps entirely outside the protected interval. They preserve duration and alignment, apply unity global gain, retain protected PCM byte-for-byte and have zero clipped samples. Active RMS and true peak matched their own baselines at the precision shown. The residue WAVs contain exact signed pre/post differences at the same playback gain. The trials have different edge backgrounds, especially the final 100 ms (about 8 dB RMS apart). An energy-gated or unvoiced region alone cannot establish a stationary noise profile. Candidate B and model-based denoising were deferred because the available evidence did not establish such a profile.

## Review workflow

1. Under **Compare TWO different words**, play ordinary N பனி /n/ and retroflex N பணி /ɳ/. The shared selector starts at the experimental edge-only version and switches both cards together. The labels remain provisional.
2. Under **Compare cleanup versions of ONE word**, select a word, play the named baseline, edge-only and original recordings, and audition Removed start/end. Save feedback against the particular version you heard. The previous A/B records retain their original storage key and are not reinterpreted.
3. Under **Locate the background sound in பணி**, play the 100–175 ms and 175–275 ms regions first. Select another preset or enter start/end times in milliseconds. Replay repeats the last segment; Stop interrupts it. **Mark suspected sound** saves the exact word ID, version, SHA-256 and times locally and shows a copyable summary. Each playback uses gain 0.8; short equal ramps of up to 2 ms at segment boundaries avoid artificial clicks. There is no boost to the quiet material.

Acoustic diagnostics are expandable below the listening controls. The QA player decodes local WAVs and schedules audition windows in Web Audio. The selector labels and play status identify every version. The user can mark segments in the current normalized recording, the edge-only candidate or the original reference. Saved version ratings and segment marks remain in this browser.

## Goal #017 investigation

FB-032 was retracted after the two processing versions of one word were mistaken for a phoneme comparison. The user still hears the recognizable background cue in the retroflex recording. Neither the version nor the exact time of the reported cue is known.

The audit compared the actual baseline and edge-only PCM and both early STFTs at 44.1 kHz. For tam-002 the only differing sample spans are 0–4,389 and 43,954–45,684 (end exclusive). Samples 4,410–43,920 (100–996 ms) are identical. The ordinary record changed only at its own edges; different word timings were preserved. Five-millisecond RMS peaks near 140 ms at −49.6 dBFS in the retroflex recording. The 100–160 ms interval is weighted below 500 Hz (61% of power below 500 Hz), while 160–220 ms and 220–270 ms have 49% and 46% above 2 kHz. The ordinary reference is quieter in 100–160 ms (−57.55 versus −52.24 dBFS) and chiefly low-frequency there. The retroflex wideband bins show strong onset around 324 ms and Praat first estimated voicing at about 333 ms. This timing does not establish where speech starts.

The 100–175 ms fluctuation and 175–275 ms mixed-band material are candidates for audition, with low confidence about their source. They may include background, breath, or quiet closure/release material. The 300–320 ms interval rises again before strong onset. The 780–990 ms retroflex tail also has mixed energy; it warrants audition if the cue is heard there. A stationary noise-only profile or a separable non-speech event could not be confirmed, so no second cleanup was exported. The editable audition range is the diagnostic alternative. If the cue proves inseparable from speech, an appropriately licensed fresh native recording would provide a better basis for a future trial.

Automated playback verified decoding and routing. No physical or native listening judgment was performed. KI-007 and FB-033 remain open. Production recordings and Goal #016 candidate hashes are unchanged.

Source audio is by Sriveenkat via Lingua Libre / Wikimedia Commons, CC BY-SA 4.0. The report retains the exact per-file source and license links. Candidate and residue WAVs are Goal #016 modifications of the shipped normalized audio and carry the same license. [Pilot attribution](SOURCE_ATTRIBUTION.md)

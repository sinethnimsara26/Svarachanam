# Goal #016 audio QA lab

Open the [local listening lab](http://127.0.0.1:8765/qa/) or follow **Audio QA** from the [prototype](http://127.0.0.1:8765/). Both routes use the persistent loopback server. The QA files are generated locally and serve no scored stimuli.

## Reproduce

From the review checkout with the locked Python environment and FFmpeg on PATH:

```powershell
uv run --frozen python scripts/audit_edge_noise.py
uv run --frozen python scripts/generate_edge_qa.py
```

The generator verifies the six original and normalized WAV pairs against the pilot manifest before it writes anything. It regenerates `web/qa/generated/`, which Git ignores. The UTF-8 report stores source and derivative SHA-256, sample indices, attribution, acoustic proxies, Praat voiced estimates and FFmpeg meters. The [checkpoint checksums](edge-qa-016.json) support local regeneration checks. Each token has independent waveform, energy and 8 ms / 40 ms STFT data on the source time axis. Praat F0 and formants are exploratory in short or weakly voiced segments. The energy gate gives possible edge intervals with low confidence. These can include breath, stop closure, speech or decay.

## Trials

| Word | Protected 44.1 kHz sample interval, end exclusive | First/last Praat voiced estimate | Active RMS | Active K-weighted RMS | True peak | Removed start / end RMS |
| --- | --- | --- | --- | --- | --- | --- |
| பனி / tam-001 | 3,528–36,624 (80–830 ms) | 260 / 630 ms | −20.00 dBFS | −19.08 dB re FS | −4.5 dBTP | −54.16 / −65.09 dBFS |
| பணி / tam-002 | 4,410–43,920 (100–996 ms) | 333 / 713 ms | −20.00 dBFS | −19.28 dB re FS | −4.0 dBTP | −52.96 / −57.64 dBFS |

The waveform, wideband/narrowband STFT and independent Praat voiced traces put strong speech activity well within these windows. The wideband frames with a bin stronger than −45 dB span approximately 249–693 ms and 324–723 ms respectively. The original late decay and generous quiet margins remain protected. Both trials zero the outer edges and use 441-sample half-cosine ramps entirely outside the protected interval. They preserve duration and alignment, apply unity global gain, retain protected PCM byte-for-byte and have zero clipped samples. Active RMS and true peak matched their own baselines at the precision shown. The residue WAVs contain exact signed pre/post differences at the same playback gain. The trials have different edge backgrounds, especially the final 100 ms (about 8 dB RMS apart). An energy-gated or unvoiced region alone cannot establish a stationary noise profile. Candidate B and model-based denoising were deferred because the available evidence did not establish such a profile.

For each word, play A and B in either order at a fixed volume. Give feedback on noise, loudness, naturalness and clipping, then save and reveal. Use Original reference and Removed start/end to check what changed. Listen to the edge material at the comparison gain. Feedback stays in this browser's local storage. The plots cover all six clips. No manual listening or native phonetic judgment is recorded in this checkpoint. Maintainer audition remains required before any promotion.

Source audio is by Sriveenkat via Lingua Libre / Wikimedia Commons, CC BY-SA 4.0. The report retains the exact per-file source and license links. Candidate and residue WAVs are Goal #016 modifications of the shipped normalized audio and carry the same license. [Pilot attribution](SOURCE_ATTRIBUTION.md)

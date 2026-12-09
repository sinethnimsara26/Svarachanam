# Dataset Status

**Status:** Phase 00B verification sample only. Full Phase 01 dataset acquisition has **not** begun yet.

## Currently Bundled Verification Sample

| Pack ID | Language | Word | Source | License | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `tam-in-sample` | Tamil (`tam`) | `அரசு` (*arasu*) | Wikimedia Commons / Lingua Libre (`File:LL-Q5885 (tam)-Sriveenkat-அரசு.wav`) | CC BY-SA 4.0 | Verified (SHA-1 match, normalized `-1.00 dBFS`, Praat F0 `220.2 Hz`, decodable in FFmpeg & Chromium) |

## Planned Phase 01 Sources (Metadata Connectivity Verified, Not Yet Downloaded)
- **Lingua Libre / Wikimedia Commons:** Openly licensed single-word Tamil (`LL-Q5885`) and Malayalam (`LL-Q36236`) recordings (CC BY-SA 4.0 / CC0) for clean isolated minimal pairs.
- **OpenSLR SLR65 (Tamil) & SLR63 (Malayalam):** Crowdsourced multi-speaker speech corpora (connectivity to `https://www.openslr.org/65/` verified HTTP `200`). Will be acquired via reproducible scripts outside Git history per `docs/AUDIO_STORAGE_STRATEGY.md`.

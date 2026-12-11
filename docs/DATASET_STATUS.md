# Dataset Status

DEV-029: 35 new verified originals, 22 distinct words served (11 expected dental, 11 expected retroflex) in 11 unscored familiarization rows. Zero new minimal pairs or scored entries; 13 acquired originals not served. [Delivery](NASAL_029_DELIVERY.md).

DEV-027 serves three retained word pairs, no new originals/takes or scored data. The archived elicited material is excluded from the default queue and lexical targets. See [delivery](NASAL_028_DELIVERY.md).

DEV-025: 40 distinct new originals acquired, 38 review-only (18 elicited syllable pairs and one lexical candidate), two held. Neither new group is native-verified or scored. Both prior nasal pairs and Tamil stimuli retained. [Funnel and evidence](NASAL_027_DELIVERY.md).

DEV-024: four distinct new review-only originals, two provisional pairs (Kannada and exploratory Marathi), zero added training/scored stimuli. No independent native or same-session verification. [Dataset evidence](NASAL_026_DELIVERY.md).

Phase 01A bundles six Lingua Libre recordings from Sriveenkat (`Q909934`) in [the Tamil listening pilot](../web/data/packs/tam-in-pilot.json). Wikimedia Commons metadata confirms the Tamil transcriptions, contributor, and CC BY-SA 4.0 license. The original downloads total 554,360 bytes. Originals and normalized copies together total 1,110,964 bytes.

| Contrast | Recordings | Coverage |
| :--- | :--- | :--- |
| Intervocalic nasal | பனி / பணி | Complete pair |
| Medial geminate lateral | பல்லி / பள்ளி | Complete pair |
| Intervocalic nasal | மணம் | மனம் unavailable in the targeted search |
| Intervocalic lateral | நீலம் | நீளம் unavailable in the targeted search |

All phonetic labels are expected from transcription. A native Tamil auditory review is pending for every recording. The pack is for unscored listening. The targeted Lingua Libre search yielded no complete fallback pair and no second contributor for the included words.

Prototype v0.1 uses the two curated pairs in comparison and blind listening. All six recordings remain in the library. The [contrast inventory](../datasets/tam-pilot-contrasts.json) defines recording links and approximate Sinhala guides. There are no new recordings or changes to attribution, checksums or verification status.

## Reproduce the pilot

From the repository root after bootstrap:

```powershell
uv run --frozen python scripts/acquire_tamil_pilot.py datasets/tam-pilot-inventory.json
npm run validate:schemas
uv run --frozen pytest
```

The script verifies Commons transcriptions and metadata, checks the pinned SHA-1 against the live file and local bytes, and reuses verified originals under `datasets/raw/commons/`. It stops on unavailable or changed sources. Use `--web-root PATH` to regenerate into a separate directory. The generated manifest contains source attribution, original and normalized SHA-256 checksums, processing reports and, when supplied alongside the inventory, curated contrasts. See [environment setup](DEVELOPMENT_ENVIRONMENT.md#prototype-build-and-verification) for the WASM build required by browser tests.

The default estimator computes RMS in nonoverlapping 20 ms frames, including the final partial frame. Frames enter the active estimate if they meet both the `-70 dBFS` absolute floor and the `-25 dB` relative gate below the loudest frame RMS. It measures pooled RMS across the qualifying samples and channels. The gate is an energy estimate for short isolated recordings. A single gain aims for `-20 dBFS` active RMS and respects the `-1 dBFS` sample-peak ceiling. Output metering shifts the absolute gate by the applied gain. All original samples stay in sequence, with the source sample rate and channels retained. Output uses deterministic PCM16 quantization and the report flags any gain limited by the ceiling.

Run `uv run --frozen python scripts/process_audio.py --help` for normalization settings. The older `--target-dbfs` option selects peak-only compatibility mode.

## Currently Bundled Verification Sample

| Pack ID | Language | Word | Source | License | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `tam-in-sample` | Tamil (`tam`) | `அரசு` (*arasu*) | Wikimedia Commons / Lingua Libre (`File:LL-Q5885 (tam)-Sriveenkat-அரசு.wav`) | CC BY-SA 4.0 | Verified (SHA-1 match, normalized `-1.00 dBFS`, Praat F0 `220.2 Hz`, decodable in FFmpeg & Chromium) |

## Sources for future acquisition
- **Lingua Libre / Wikimedia Commons:** Openly licensed single-word Tamil (`LL-Q5885`) and Malayalam (`LL-Q36236`) recordings (CC BY-SA 4.0 / CC0) for clean isolated minimal pairs.
- **OpenSLR SLR65 (Tamil) & SLR63 (Malayalam):** Crowdsourced multi-speaker speech corpora (connectivity to `https://www.openslr.org/65/` verified HTTP `200`). Will be acquired via reproducible scripts outside Git history per `docs/AUDIO_STORAGE_STRATEGY.md`.

## DEV-022 qualification pilot
The same four Tamil source tokens remain provisional. One ignored late-tail derivative plus signed residue and an explicitly unchanged counterpart are available for audition. Pilot batch: 0 technical pass, 15 review, 1 reject; rows are variants/adapters, not distinct recordings. No production/scoring or source expansion.

## DEV-021 replacement auditions
Same four source tokens and credited speaker; no new source acquisition or dataset label/split changes. Eight cleaned audition derivatives and eight residues are ignored, CC BY-SA 3.0, review-only. Matched, Original, prior training assets and scoring eligibility unchanged.

## DEV-019 replacement shortlist
Two Tamil N pairs (4 lexical tokens, 1 credited creator, session/dialect/native status unconfirmed), CC BY-SA 3.0, FFmpeg-decodable, checksum-verified and review-only. No Malayalam clips acquired, production inventory/splits or scored eligibility change. See [candidate evidence](AUDIO_REPLACEMENT_PILOT.md).

## DEV-018 acquisition direction (proposed)
Existing N pair remains useful for development/QA but strongest denoising still reportedly leaves identifiable recording-specific noise. No candidate approved for scored training. Investigate fresh same-session matched pairs and multiple takes before further processing. No acquisition or dataset changes yet.

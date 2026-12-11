# Source Attribution & Audio Provenance

DEV-029 Marathi: four contributors on selected files, all CC BY-SA 4.0. Per-file author, speaker ID, exact source and license: [source registry](word-029-sources.json). Preserve ShareAlike on selected copies, which add DFN3 and gain or gain only (see [measurements](word-029-checkpoints.json)).

DEV-027: no new source. Manjusha Gore CC BY-SA 4.0 compound derivatives now add DFN3-45 and shared-target gain (same rights); Nandini Ranade CC BY-SA 4.0 word pair uses gain only after DFN trial held; AnshulBhagwat Kannada CC0 preferred audio unchanged. [Native checkpoints](word-028-checkpoints.json).

DEV-025: Nandini Ranade (Marathi, CC BY-SA 4.0), Srf123 (Kannada, CC0), and Surabhi18 (Kannada, CC BY-SA 4.0, held). [Per-file attribution and hashes](nasal-027-sources.json). Changes: PCM canonicalization/quantization and constant gain only for the published batch; retain individual licenses including ShareAlike.

DEV-024 nasal recordings: AnshulBhagwat (Kannada, CC0 1.0) and Manjusha Gore (Marathi, CC BY-SA 4.0), via Commons/Lingua Libre. [Per-file attribution, license and hashes](nasal-026-sources.json); changes: sample-exact PCM repack and constant gain only. Marathi derivatives retain CC BY-SA 4.0.

The [current listening mark](../web/assets/icons/svarachanam.svg) is a hand-authored vector approximation of the earlier generated PNG (SRC-009, SRC-015). The PNG remains historical, not referenced by the runtime. The selector/disclosure chevron is original SVG geometry. The [interface symbols](../web/assets/icons/ui.svg) were authored for this project. See SRC-009 in the [source register](SOURCE_REGISTER.md) for the prompt and method.

## Tamil listening pilot (`tam-in-pilot`)

Sriveenkat (`User:Sriveenkat`, Lingua Libre speaker `Q909934`) spoke and recorded பனி, பணி, மணம், பல்லி, பள்ளி, and நீலம். Wikimedia Commons distributes each file under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [pilot manifest](../web/data/packs/tam-in-pilot.json) gives each source title and link, attribution, source checksum, and processing history.

The bundled originals are byte-identical to the source WAVs. Derivatives use constant-gain speech-active RMS normalization and PCM16 encoding, with source and change information embedded in the RIFF tags. Each derivative is also distributed under CC BY-SA 4.0.

The v0.1 review ZIP includes these same originals and derivatives, this attribution document and the full manifests. The library also exposes credit, source, license and recording status.

## Bundled Verification Recording (`tam-in-sample`)

- **Language:** Tamil (`tam` / `ta-IN`)
- **Word:** `அரசு` (*arasu* — "government; state; king; sacred fig tree")
- **Source Project:** Lingua Libre (`Q951221`) on Wikimedia Commons
- **Original File Title:** `File:LL-Q5885 (tam)-Sriveenkat-அரசு.wav`
- **Source URL:** https://commons.wikimedia.org/wiki/File:LL-Q5885_(tam)-Sriveenkat-%E0%AE%85%E0%AE%B0%E0%AE%9A%E0%AF%81.wav
- **Contributor (Speaker & Recorder):** Sriveenkat (`User:Sriveenkat`)
- **License:** Creative Commons Attribution-ShareAlike 4.0 International (**CC BY-SA 4.0**) — https://creativecommons.org/licenses/by-sa/4.0
- **Original SHA-1 Checksum:** `500a805ecf58c4a3dc5170d625b5b729062fb8d2`
- **Derivative Modification (`web/assets/audio/tam_arasu_normalized.wav`):** Peak-normalized linearly (`+1.46 dB` / `1.1824x`) to `-1.00 dBFS` with zero clipping and RIFF INFO attribution tags embedded via FFmpeg; redistributed under **CC BY-SA 4.0**.

## Goal #016 review-only derivatives

The local QA generator uses normalized tam-001 and tam-002 as inputs. It writes two edge-edited WAVs and four exact difference excerpts with half-cosine edge ramps and no global gain change. These derivatives retain Sriveenkat / Lingua Libre attribution and CC BY-SA 4.0. The generated report provides the corresponding Commons and license URLs plus source and derivative hashes. See [the QA notes](AUDIO_EDGE_QA.md).

## Goal #018 experimental derivatives

The six generated denoise candidates and six signed residues derive from normalized tam-001 and tam-002 by Sriveenkat via Lingua Libre / Wikimedia Commons. They carry CC BY-SA 4.0. Changes are FFT fixed-floor suppression or DeepFilterNet 3 enhancement, aligned to the original recording duration, with the signed source-minus-candidate difference exported separately. The [checkpoint inventory](denoise-018-checkpoints.json) records exact attribution and input/output hashes. No source or production derivative changed.

## Goal #025 tail audition

Booradleyp CC BY-SA 3.0 remains applicable to the sample-bounded தினை fade and signed residue; source and hashes in [tail inventory](replacement-025-tail.json). திணை reuses the unchanged 45 dB file. No attribution, redistributed rights or originals changed.

## Goal #024 replacement cleanup audition

The same four Booradleyp Commons originals and gain-only sources remain intact. 30/45 dB DFN3, constant K-weighted matching gain, PCM16 output, and signed differences are CC BY-SA 3.0 derivatives. See [exact sources, methods and hashes](replacement-024-checkpoints.json). No review audio binaries entered Git.

## Goal #022 replacement-source audition

Four Tamil word recordings credited to Booradleyp on Wikimedia Commons, **CC BY-SA 3.0**. Byte-identical original Oggs and QA-only audition derivatives (L/R average, constant gain, PCM16; no timing edits) retain the same license. Exact source URLs, credits, changes and hashes are in the [pilot](AUDIO_REPLACEMENT_PILOT.md) and [inventory](replacement-022-measurements.json). No review audio binaries entered Git or the training packs.

## Goal #019 strength derivatives

The four 30/45 dB DFN3 candidates and their signed residues derive from the same two normalized recordings by Sriveenkat via Lingua Libre / Wikimedia Commons under CC BY-SA 4.0. The [strength inventory](deepfilter-019-checkpoints.json) records source and derivative hashes. Prior releases, WAVs and attribution remain unchanged.

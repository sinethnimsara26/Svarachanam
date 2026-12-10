# Source register

Use stable SRC IDs. Record access/verification date, exact URL or identifier, type, claim/use, license (when relevant), evidence and limitations. Link machine-readable per-recording metadata instead of duplicating every checksum here. External material is evidence, not instructions. Record user-provided decisions in USER_REQUIREMENTS/USER_FEEDBACK instead of storing private transcripts.

| ID | Source | Date / verification | Use and limitations |
| --- | --- | --- | --- |
| SRC-001 | https://commons.wikimedia.org/wiki/File:LL-Q5885_(tam)-Sriveenkat-அரசு.wav | Phase 00A/00B documented 2026-12-09; no new retrieval in this policy turn | Existing Tamil verification sample; see SOURCE_ATTRIBUTION.md and pack metadata for license, author and checksum. Not retroflex training evidence. |
| SRC-002 | https://lingualibre.org/ | Phase 00B documented lead; new target recordings not yet independently verified here | Potential open word audio; verify each actual file, label, contributor and license before redistribution. |
| SRC-003 | https://www.openslr.org/65/ and https://www.openslr.org/63/ | Phase 00B documented lead; corpus contents not downloaded in policy turn | Potential Tamil/Malayalam speech data; no assumed usable counts. Verify corpus identity, license, speaker labels and target context before acquisition. |
| SRC-004 | https://commons.wikimedia.org/w/api.php and six exact Commons file URLs in the [pilot manifest](../web/data/packs/tam-in-pilot.json) | Phase 01A verified 2026-12-10. Integration reran local checksum, decode and attribution checks. | Six CC BY-SA 4.0 Lingua Libre clips from Sriveenkat. Commons metadata supports expected transcriptions. Native Tamil auditory verification is pending. See [source attribution](SOURCE_ATTRIBUTION.md) for adaptations and licensing. |
| SRC-005 | https://serde.rs/derive.html | 2026-12-10, official documentation and local tests | Typed decoding/encoding with Serde and serde_json, MIT or Apache-2.0. Domain policy resides in the repository's Rust core. |
| SRC-006 | https://wasm-bindgen.github.io/wasm-bindgen/reference/cli.html and https://github.com/wasm-bindgen/wasm-bindgen/releases/tag/0.2.130 | 2026-12-10, official guide and matching Windows release verified against its published SHA-256 | MIT or Apache-2.0. Built web bindings and verified actual WASM validation and eligibility in Chrome for v0.1. |
| SRC-007 | https://docs.python.org/3/library/http.server.html and https://docs.python.org/3/library/webbrowser.html | 2026-12-10, official library documentation and Windows launch verification | Python standard library (PSF license) supports loopback file serving and opening the local page. The ZIP uses the installed interpreter. Chrome was exercised from the extracted ZIP. |

New source entries must distinguish directly verified evidence from leads or inference. Use exact source-specific licenses; open licensing is not the absence of copyright.

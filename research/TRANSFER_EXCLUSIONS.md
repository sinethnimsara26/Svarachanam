# Local materials excluded from this public handoff

The package directory was copied in full. Audio consists of 100 unique source recordings and their 100 documented 16 kHz mono PCM review derivatives. Per-file Commons links, licenses, source hashes, attribution and adaptation notes are in `final-phonetic-audit-closeout/AUDIO_FILE_REGISTRY.csv`. Original package checksums are retained in `SHA256SUMS.txt`.

The following acquisition and archive materials were deliberately left in the local workspace and should be transferred privately if needed. They are not required to inspect this handoff.

| Local material | Reason excluded |
| --- | --- |
| `work/input/` and `work/nested/` | Original GPT/Gemini archives may contain private conversation material. |
| `work/previous/final-phonetic-audit/` | Redundant predecessor package and media. The corrected crosswalk and preserved predecessor audio are already represented in the closeout package. |
| `work/commons/`, `work/info/`, `work/media/`, `work/slr/`, `work/project/`, `work/qc/` | Raw API metadata, cached acquisition pages, duplicate source media, local project inputs and diagnostic logs. Some logs contain network or personal data. Curated metadata and permitted media are in the package. |
| `work/*.jsonl`, `work/*.tar.gz`, `work/alar.yml` | Large raw dictionary downloads or extracts. They may have separate redistribution terms. Hashes and source pointers are recorded in package indexes. |
| Local closeout ZIP | Redundant archive. The Git tree contains the unpacked package and its manifest. |
| Original mandate and closeout documents | Located outside the authorized workspace and not copied into this public repository. Their objectives and status are summarized in GEMINI_HANDOFF.md. |

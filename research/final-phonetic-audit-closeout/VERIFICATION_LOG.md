# Verification log

- Predecessor checksum inventory passed 130/130. Original input checksums passed 15/15. The predecessor unittest script failed at its hardcoded root. Imported with OUT_DIR set to work/previous/final-phonetic-audit, it passed 8/8 with unclosed-file warnings.
- Run tests/test_closeout.py with UTF-8 Python. Four suites passed. The first test initially counted 64 Malayalam records across both tracks against the 41 nasal expectation. The corrected test scopes to primary nasals. Default Windows Python alias failed. Bundled Python executed the tests.
- scripts/media.py used FFmpeg N-127142-g12b7b9891b-20261003. It decoded 100 original streams with 100 unique byte and PCM hashes.
- NODE_PATH pointing to the local Playwright module and node tests/browser.cjs exited 0 on Chrome 158.0.8127.108. All 200 local audio references loaded. Playback, filters, four blind pools, reveal reset, response CSV export, keyboard focus and both tested widths passed.
- scripts/package.py checks source cardinalities, AM-028, release flags, allowlisted licenses, 200 media hashes and clean ZIP extraction. A full second rebuild from fresh external snapshots and independent human listening remain outstanding.


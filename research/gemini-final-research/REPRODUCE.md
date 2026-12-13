# Reproduction & Verification Guide (Linux & Windows)

## Two Workflow Modes & Dependencies

### Mode 1: Standalone Inspection & Verification (Zero Network, Standard Library Only)
Runs from any clean directory on Windows, macOS, or Linux using Python 3.10+ standard library only:
```sh
python3 tests/test_gemini_research.py
python3 scripts/verify_checksums.py
```

### Mode 2: Baseline-Dependent & Live Acquisition Pipeline
Requires `SVARACHANAM_BASE_DIR` pointing to the pinned baseline (`../final-phonetic-audit-closeout` in a Git checkout), `ffmpeg`/`ffprobe` on `PATH`, `git`, and Python packages `numpy`, `requests`, `beautifulsoup4`, and `lxml`:
```sh
python3 scripts/01_verify_baseline.py
python3 scripts/05_build_registries.py
python3 scripts/06_build_docs_and_dashboard.py
python3 scripts/07_package_and_verify_zips.py
```
4. **Launch Offline Blind-Review Board Locally:**
   ```sh
   python3 -m http.server 8000
   # Open http://localhost:8000/index.html
   ```

## Non-Reproducible Historical Steps
Rebuilding the original 328→264 predecessor tables from raw model exports requires private Windows archives excluded in `research/TRANSFER_EXCLUSIONS.md`. All continuation, delta merge, QC, and test workflows run cleanly from Git alone.

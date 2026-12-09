# Development Environment Specification & Verification

## 1. Required vs. Optional Tools

### Required Tools (Checked by `scripts/check-environment.py`)
| Tool | Minimum Version | Verified in Sandbox | Purpose |
| :--- | :--- | :--- | :--- |
| **Git** | `>= 2.30` | `2.39.5` (system) | Version control & portable Git bundle export/import |
| **Python** | `>= 3.11` | `3.11.2` (system) | Audio/linguistic pipelines, schema checks, and Pytest |
| **uv** | Latest | `0.13.13` (user-local) | Fast, lockfile-pinned `.venv` isolation (works even without `python3-venv`) |
| **Node.js (LTS)** | `>= 20.0` | `v22.24.0` (user-local) | Supported LTS runtime for JS tooling |
| **npm** | `>= 10.0` | `10.9.9` (user-local) | Locked JS dependency management (`package-lock.json`) |
| **FFmpeg / FFprobe** | `>= 5.0` | `5.1.9-0+deb12u1` (system) | Audio inspection, transcoding, metadata tagging, decode verification |

### Optional Tools
| Tool | Verified in Sandbox | Notes |
| :--- | :--- | :--- |
| **GitHub CLI (`gh`)** | `2.106.1` (user-local) | Installed from official `cli/cli` releases; unauthenticated in sandbox |
| **Git LFS (`git-lfs`)** | `3.8.1` (user-local) | Installed from official `git-lfs/git-lfs` releases; not enabled by default (`ADR-006`) |
| **Chromium + ChromeDriver** | `156.0.8078.114` (system) | Used by `tests/test_browser_e2e.py` via Selenium `4.54.0` |
| **SoX** | Not installed | Requires system package manager (`apt`/`choco`); FFmpeg + SoundFile + SciPy + Parselmouth cover all project needs |
| **Playwright** | Not installed | Intentionally skipped in sandbox (`ADR-004`) to avoid redundant ~300 MB Chromium binary download |

## 2. Locked Project Dependencies

- **Python (`pyproject.toml` + `uv.lock`, installed into `.venv/`):**
  - Core: `numpy 2.4.6`, `scipy 1.17.1`, `soundfile 0.14.0`, `praat-parselmouth 0.4.7`, `pydub 0.25.1`, `jsonschema 4.26.0`
  - Dev/Test: `pytest 9.2.0`, `selenium 4.54.0`
- **JavaScript (`package.json` + `package-lock.json`, installed into `node_modules/`):**
  - Dev: `ajv ^8.17.1`, `ajv-cli ^5.0.0`

## 3. Sandbox Workspace Layout & Persistence Findings

- **Tested in-session:** Files from Phase 00A (`phonolab-capability-probe/`, downloaded audio, installed packages, and output ZIP) persisted across turns within the same Gemini conversation. Both the conversation workspace and `$HOME` reside on the same 20 GiB `/dev/vdb` volume (~20 GiB free, 7.8 GiB RAM, 2 vCPUs).
- **Reusable tools vs. project dependencies:** Reusable binaries (`uv`, `gh`, `node`, `npm`, `npx`, `git-lfs`) are installed under `$HOME/.local/` (`$HOME/.local/bin` and `$HOME/.local/opt`), separate from project-local dependencies in `svarachanam/.venv/` and `svarachanam/node_modules/`.
- **Cross-session persistence:** Persistence across *separate* conversations cannot be verified from within one session and should be treated as **not guaranteed** (conversation-scoped). Always commit to Git and export a bundle/push to GitHub at the end of each milestone.

## 4. Reproducible Bootstrap

- **Linux / macOS:** `bash scripts/bootstrap.sh` (in the Gemini sandbox, run `unset BASH_ENV && bash scripts/bootstrap.sh` due to `KI-003`).
- **Windows (PowerShell):** `.\scripts\bootstrap.ps1` (unprivileged; requires Git, Python 3.11+, `uv`, Node.js 20+ LTS, and FFmpeg on `PATH`).
- **Idempotency:** Verified by running `scripts/bootstrap.sh` twice consecutively; both runs exited `0` without reinstalling cached packages.

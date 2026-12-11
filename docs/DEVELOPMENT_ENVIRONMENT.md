# Development Environment Specification & Verification

## Persistent Windows review preview

Use [http://127.0.0.1:8765/](http://127.0.0.1:8765/) for hands-on review. The background server serves the checkout's `web/` directory directly. Keep the same checkout and URL in subsequent batches so the reviewer can refresh Brave and retain display preferences. Rebuild the web bindings with `scripts/build-prototype.ps1` when the generated files are absent or Rust/WASM changes. Reload the page to pick up HTML, CSS, JS and data edits.

Check `Get-NetTCPConnection -LocalPort 8765 -State Listen` and verify that the running server responds with the expected page and WASM. Reuse the existing Svarachanam listener. If another application uses the port, identify it before taking action. When no listener exists, run this from the review checkout:

```powershell
$python = (py -3 -c 'import sys; print(sys.executable)').Trim()
$script = (Resolve-Path scripts/serve-prototype.py).Path
$log = Join-Path ([IO.Path]::GetTempPath()) 'svarachanam-preview'
$options = @{
    FilePath = $python
    ArgumentList = @('-u', ('"{0}"' -f $script), '--port', '8765', '--no-browser')
    WorkingDirectory = (Get-Location).Path
    WindowStyle = 'Hidden'
    RedirectStandardOutput = "$log.stdout.log"
    RedirectStandardError = "$log.stderr.log"
    PassThru = $true
}
$preview = Start-Process @options
$preview.Id | Set-Content "$log.pid"
```

The background process is independent of the launcher window and Codex turn. Restart it if Windows stops it, the checkout moves, or the server script changes. Open the verified address in Brave. For browser regressions against the live listener, set `SVARACHANAM_REVIEW_URL` to the same URL.

## Prototype build and verification

Review requires an existing Python 3.9+ installation and a WASM-capable desktop browser. Build tools stay on the development machine. From the repository root in PowerShell, with the locked workspace and matching wasm-bindgen 0.2.130 CLI available:

```powershell
.\scripts\build-prototype.ps1 -OutputZip dist/Svarachanam-v0.1-prototype.zip
uv run --frozen python scripts/check-prototype.py dist/Svarachanam-v0.1-prototype.zip
```

Pass `-WasmBindgen PATH` if the executable is outside PATH. The first command uses `cargo build --locked --release -p svarachanam-wasm --target wasm32-unknown-unknown` and generates web bindings under the ignored `web/wasm/` directory. Omit `-OutputZip` to build only the browser assets. The second command starts the Windows launcher from a clean extraction and runs pytest with browser navigation directed to that server. Chrome/Chromium and a compatible ChromeDriver are needed for the browser suite. Set `SVARACHANAM_SCREENSHOTS` to an existing folder to capture screenshots.

To generate the browser files without PowerShell, run the locked WASM Cargo build with `--target-dir target`, then run `wasm-bindgen --target web --no-typescript --out-dir web/wasm target/wasm32-unknown-unknown/release/svarachanam_wasm.wasm`. Start the local server with `python3 scripts/serve-prototype.py`. The default browser opens at `http://127.0.0.1:8765/`.

## Rust workspace (Phase 01R-A)

Cargo.toml declares Rust 1.85 as the workspace minimum. The native and WASM checks ran on Rust 1.99.0 on Windows x86-64 MSVC. Use an installed stable Rust toolchain with its native linker, rustfmt and Clippy. The existing Python/Node bootstrap and browser player have no Rust dependency.

```text
cargo fmt --all -- --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test --workspace
cargo run --locked -p svarachanam-cli -- pack web/data/packs/tam-in-sample.json web
cargo run --locked -p svarachanam-cli -- pack web/data/packs/tam-in-pilot.json web
cargo run --locked -p svarachanam-cli -- index web/data/pack-index.json web
```

The final `web` argument on `pack` enables local audio-file checks. `index` requires that root for manifest and audio reference checks. The CLI returns JSON on stdout and a nonzero status for invalid input.

For the optional WASM check, install the `wasm32-unknown-unknown` target if missing and use the official wasm-bindgen CLI release matching Cargo.lock (0.2.130 at this checkpoint). The smoke test uses Node 24. The commands below select the repository's ignored `target/` directory even when a custom Cargo target directory is configured.

```text
cargo build --locked -p svarachanam-wasm --target wasm32-unknown-unknown --release --target-dir target
wasm-bindgen --target web --out-dir target/svarachanam-web target/wasm32-unknown-unknown/release/svarachanam_wasm.wasm
node crates/svarachanam-wasm/tests/smoke.mjs
```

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

## Headless audio QA

Generate local data with `uv run --frozen python scripts/generate_edge_qa.py` and use the existing listener at [http://127.0.0.1:8765/qa/](http://127.0.0.1:8765/qa/). The lab and its generated data stay on loopback. Use a separate test browser profile. See [the lab procedure](AUDIO_EDGE_QA.md).

For a trusted Windows review checkout, create or extend the local .codex/config.toml with the entry below. This scopes Microsoft Playwright MCP 0.0.86 to an isolated, sandboxed, headless Chrome and loopback origins over stdio. The allowlist does not secure arbitrary navigation or redirects. Use only the loopback lab, with no personal profile or unrestricted file access. The live Selenium test intercepts requests and blocks foreign origins. The pinned MCP package was verified directly through stdio when the current Codex client did not discover the project entry. If a client supports trusted project configuration, enable only the named `svarachanam_browser` entry. To disable, remove that stanza from the local project configuration or disable it in that client's configuration. Global settings need no changes.

```toml
[mcp_servers.svarachanam_browser]
command = "cmd.exe"
args = ["/d", "/c", "npx.cmd", "-y", "@playwright/mcp@0.0.86", "--headless", "--isolated", "--sandbox", "--browser", "chrome", "--block-service-workers", "--allowed-origins", "http://127.0.0.1:8765;http://localhost:8765"]
```

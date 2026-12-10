# Known Issues

Maintain stable `KI-XXX` identifiers. Never delete closed issues; mark them `Resolved` with verification evidence.

| ID | Status | Severity | Summary & Mitigation |
| :--- | :--- | :--- | :--- |
| **KI-001** | Open (Sandbox Limitation) | Low | **Chromium enterprise policy blocks `http://127.0.0.1` inside the Gemini remote sandbox.** `tests/test_browser_e2e.py` automatically detects `"This page is blocked"` and falls back to `file://` with `--allow-file-access-from-files`. Does not affect standard Windows/Linux developer machines. |
| **KI-002** | Open (Dependency Warning) | Low | **`pydub 0.25.1` emits a Python `DeprecationWarning` for `audioop` (removed in Python 3.13).** Currently runs cleanly on Python `3.11.2`. For Python 3.13+ compatibility in future phases, prefer `soundfile` + `scipy` + `ffmpeg` over `pydub`. |
| **KI-003** | Open (Sandbox Environment) | Low | **Container `BASH_ENV` profile resets working directory on sub-shell `bash` invocation.** When invoking `bash scripts/bootstrap.sh` inside the Gemini sandbox, unset `BASH_ENV` (`unset BASH_ENV && bash scripts/bootstrap.sh`) or execute from the repository root with `BASH_ENV=""`. Does not affect standard Linux/Windows shells. |
| **KI-004** | Open (Optional Tool) | Low | **`sox` is not installed in the unprivileged sandbox** (requires system package manager privileges). All Phase 00B/01 audio needs are covered by `ffmpeg`, `ffprobe`, `soundfile`, `scipy`, and `praat-parselmouth`. |
| **KI-005** | Open (Acceptance) | Low | **Physical TV and assistive-input acceptance pending.** Chrome used a 1920×1080 viewport, large text and keyboard arrows. Review the ZIP on the intended TV/remote setup to verify distance readability and navigation. |

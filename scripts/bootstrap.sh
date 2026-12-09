#!/usr/bin/env bash
set -euo pipefail

# Idempotent, unprivileged bootstrap script for Svarachanam on Linux / macOS.
# Does not require sudo or root privileges and avoids machine-specific paths.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [ -d "${HOME}/.local/bin" ]; then
  export PATH="${HOME}/.local/bin:${PATH}"
fi

echo "==> Svarachanam Bootstrap (POSIX)"
echo "    Repository root: ${REPO_ROOT}"

cd "${REPO_ROOT}"

# 1. Verify required base tools
python3 scripts/check-environment.py

# 2. Sync isolated Python virtual environment via uv
echo "==> Syncing Python dependencies into .venv via uv..."
if [ -f "uv.lock" ]; then
  uv sync --frozen
else
  uv sync
fi

# 3. Install JavaScript dev dependencies
echo "==> Installing JavaScript dependencies..."
if [ -f "package-lock.json" ]; then
  npm ci --no-audit --no-fund
else
  npm install --no-audit --no-fund
fi

# 4. Run schema & Python smoke verification
echo "==> Validating JSON Schemas..."
npm run validate:schemas

echo "==> Bootstrap complete. Run 'uv run pytest' to execute the test suite."

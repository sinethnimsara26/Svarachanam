#!/usr/bin/env bash
set -euo pipefail

# Creates and verifies a portable Git bundle containing full repository history.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
OUT_FILE="${1:-${REPO_ROOT}/../svarachanam.bundle}"

cd "${REPO_ROOT}"
git bundle create "${OUT_FILE}" --all
git bundle verify "${OUT_FILE}"
echo "Verified Git bundle created at: ${OUT_FILE}"

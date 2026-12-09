#Requires -Version 5.1
<#
.SYNOPSIS
    Idempotent, unprivileged bootstrap script for Svarachanam on Windows.
.DESCRIPTION
    Verifies required tools (Git, Python >=3.11, uv, Node.js >=20, npm, FFmpeg),
    installs locked Python and JavaScript dependencies without administrator rights,
    and validates JSON Schemas.
#>
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..")
Set-Location $RepoRoot

Write-Host "==> Svarachanam Bootstrap (Windows PowerShell)" -ForegroundColor Cyan
Write-Host "    Repository root: $RepoRoot"

# Resolve Python launcher
$PythonCmd = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
& $PythonCmd scripts\check-environment.py
if ($LASTEXITCODE -ne 0) {
    Write-Error "Environment check failed. Install missing required tools (see docs/DEVELOPMENT_ENVIRONMENT.md) and re-run."
    exit 1
}

Write-Host "==> Syncing Python dependencies into .venv via uv..." -ForegroundColor Cyan
if (Test-Path "uv.lock") {
    uv sync --frozen
} else {
    uv sync
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "==> Installing JavaScript dependencies..." -ForegroundColor Cyan
if (Test-Path "package-lock.json") {
    npm ci --no-audit --no-fund
} else {
    npm install --no-audit --no-fund
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "==> Validating JSON Schemas..." -ForegroundColor Cyan
npm run validate:schemas
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "==> Bootstrap complete. Run 'uv run pytest' to execute the test suite." -ForegroundColor Green

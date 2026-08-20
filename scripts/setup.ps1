# scripts/setup.ps1
# Bootstraps a local dev environment for zengrc-toolkit on Windows/PowerShell.
#
# Usage (from the repo root):
#   .\scripts\setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "Creating virtual environment (.venv)..." -ForegroundColor Cyan
python -m venv .venv

Write-Host "Activating virtual environment..." -ForegroundColor Cyan
. .\.venv\Scripts\Activate.ps1

Write-Host "Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

Write-Host "Installing project (editable) with dev dependencies..." -ForegroundColor Cyan
pip install -e ".[dev]"

if (-not (Test-Path ".env")) {
    Write-Host "No .env found — copying examples\.env.example to .env" -ForegroundColor Yellow
    Copy-Item "examples\.env.example" ".env"
    Write-Host "Edit .env and fill in ZENGRC_KEY_ID / ZENGRC_KEY_SECRET before running the pipeline." -ForegroundColor Yellow
}

Write-Host "Running test suite..." -ForegroundColor Cyan
pytest

Write-Host "`nSetup complete. Next steps:" -ForegroundColor Green
Write-Host "  1. Fill in .env with real credentials (see docs\setup.md)"
Write-Host "  2. Run: python scripts\fetch_openapi_spec.py   (to pull the real API spec)"
Write-Host "  3. Run: python -m zengrc_toolkit.pipeline --entity risks --dry-run"

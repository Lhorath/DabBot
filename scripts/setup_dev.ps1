# Creates .venv and installs runtime + test dependencies for DabBot.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

if (-not (Test-Path ".venv")) {
    Write-Host "Creating .venv ..."
    python -m venv .venv
}

$pip = Join-Path $Root ".venv\Scripts\pip.exe"
& $pip install --upgrade pip
& $pip install -r requirements-dev.txt

Write-Host ""
Write-Host "Done. Activate with: .\.venv\Scripts\Activate.ps1"
Write-Host "Copy .env.example to .env before running: python bot.py"
Write-Host "Run tests with: pytest"

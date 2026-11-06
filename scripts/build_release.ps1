# Build ./RELEASE from the repo root.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
python "$Root\scripts\build_release.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

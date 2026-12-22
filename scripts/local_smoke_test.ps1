$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..")
try {
    $python = if (Test-Path ".venv/Scripts/python.exe") { ".venv/Scripts/python.exe" } else { "python" }
    & $python scripts/local_smoke.py @args
    exit $LASTEXITCODE
} finally {
    Pop-Location
}

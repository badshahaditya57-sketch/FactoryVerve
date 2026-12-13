# Optional: serve the compiled React app and API on one local port, like Render.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path 'frontend\dist\index.html')) {
    throw 'Run setup.ps1 before starting production preview.'
}
Write-Host 'Production-style preview: http://127.0.0.1:8000' -ForegroundColor Cyan
& .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

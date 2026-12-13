$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
Write-Host 'Starting FactoryVerve FastAPI backend on http://127.0.0.1:8000' -ForegroundColor Green
& .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

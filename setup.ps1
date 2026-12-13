# FactoryGuard Windows installation. Run from PowerShell:
# powershell -ExecutionPolicy Bypass -File .\setup.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
Write-Host "`nFactoryGuard | Full-stack setup" -ForegroundColor Cyan
foreach ($cmd in @('python','node','npm')) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        throw "Missing required command: $cmd. Install Python 3.12 and Node.js 20+ before setup."
    }
}
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python environment creation failed.' }
}
$py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
Write-Host 'Installing Python packages...' -ForegroundColor Cyan
& $py -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'pip upgrade failed.' }
& $py -m pip install -r backend\requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependencies failed.' }
Write-Host 'Installing React dependencies...' -ForegroundColor Cyan
Push-Location frontend
try {
    npm install --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'npm install failed.' }
    npm run build
    if ($LASTEXITCODE -ne 0) { throw 'React build failed.' }
} finally { Pop-Location }
Write-Host 'Running backend tests...' -ForegroundColor Cyan
& $py -m pytest -q tests
if ($LASTEXITCODE -ne 0) { throw 'Backend tests failed. See the error output above.' }
Write-Host "`nSETUP COMPLETED!" -ForegroundColor Green
Write-Host 'Run: powershell -ExecutionPolicy Bypass -File .\start.ps1' -ForegroundColor Green
Write-Host 'Open: http://localhost:5173' -ForegroundColor Green

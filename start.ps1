# Starts local backend & React frontend in separate PowerShell windows.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path '.venv\Scripts\python.exe') -or -not (Test-Path 'frontend\node_modules')) {
    throw 'First run: powershell -ExecutionPolicy Bypass -File .\setup.ps1'
}
Start-Process powershell.exe -ArgumentList @('-NoExit','-ExecutionPolicy','Bypass','-File',('"' + (Join-Path $PSScriptRoot 'run-backend.ps1') + '"'))
Start-Sleep -Seconds 2
Start-Process powershell.exe -ArgumentList @('-NoExit','-ExecutionPolicy','Bypass','-File',('"' + (Join-Path $PSScriptRoot 'run-frontend.ps1') + '"'))
Write-Host 'FactoryVerve launched in two PowerShell windows.' -ForegroundColor Green
Write-Host 'Dashboard: http://localhost:5173' -ForegroundColor Cyan
Write-Host 'API docs:   http://localhost:8000/docs' -ForegroundColor Cyan
Write-Host 'Close those two PowerShell windows to stop the local servers.'

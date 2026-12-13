$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'frontend')
Write-Host 'Starting FactoryGuard dashboard on http://localhost:5173' -ForegroundColor Green
npm run dev

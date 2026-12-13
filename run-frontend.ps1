$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot 'frontend')
Write-Host 'Starting FactoryVerve dashboard on http://localhost:5173' -ForegroundColor Green
npm run dev

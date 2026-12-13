@echo off
setlocal
cd /d "%~dp0"
title FactoryGuard - One-Click Setup and Launch
color 0B
echo.
echo =====================================================
echo   FACTORYGUARD - ONE-CLICK WINDOWS INSTALL AND RUN
 echo =====================================================
echo.
echo Installing Python and React dependencies if required.
echo Internet is needed for the first setup only.
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
if errorlevel 1 (
  echo.
  echo Setup could not finish. Check the error shown above.
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
if errorlevel 1 (
  echo Could not launch FactoryGuard.
  pause
  exit /b 1
)
echo.
echo Your dashboard should be available at http://localhost:5173
echo Press any key to close this setup window. The servers
 echo will remain open in their own PowerShell windows.
pause >nul
endlocal

@echo off
rem Windows wrapper: the default execution policy blocks .ps1 files,
rem so this calls PowerShell with a bypass for this run only.
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %*
endlocal

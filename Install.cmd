@echo off
setlocal
title Real Croatia Overhaul - installer
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%PS%" set "PS=powershell.exe"
set "PSModulePath="
echo.
echo  Real Croatia Overhaul - installer (Suspect Native / VISE)
echo.
set "TARGET=%~1"
if "%TARGET%"=="" set "TARGET=E:\suspect\native"
echo  Target: %TARGET%
echo.
set /p "WHAT=Install [I] or Uninstall [U]? (Enter = Install): "
if /I "%WHAT%"=="U" (
  "%PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install.ps1" -Target "%TARGET%" -Uninstall
) else (
  "%PS%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install.ps1" -Target "%TARGET%"
)
exit /b %ERRORLEVEL%

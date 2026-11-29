@echo off
setlocal
title Growtopia Instance Launcher

echo.
echo   Growtopia Instance Launcher
echo   Choose how many game windows to open:
echo.
choice /c 234 /n /m "  2, 3, or 4 instances? "
if errorlevel 3 set "COUNT=4"
if errorlevel 2 if not defined COUNT set "COUNT=3"
if errorlevel 1 if not defined COUNT set "COUNT=2"

echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Growtopia-Multi.ps1" -Count %COUNT%
if errorlevel 1 pause
endlocal

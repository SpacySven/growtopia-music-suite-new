@echo off
setlocal
title Growtopia Instance Launcher

:menu
echo.
echo   Growtopia Instance Launcher
echo   Choose how many game windows to open:
echo.
choice /c 234 /n /m "  2, 3, or 4 instances? "
if errorlevel 3 goto four
if errorlevel 2 goto three
if errorlevel 1 goto two
goto menu

:two
set "COUNT=2"
goto launch

:three
set "COUNT=3"
goto launch

:four
set "COUNT=4"

:launch
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Growtopia-Multi.ps1" -Count %COUNT%
if errorlevel 1 pause
endlocal

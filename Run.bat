@echo off
setlocal

set "SCRIPT=%~dp0extract_ips.py"

if not exist "%SCRIPT%" (
    echo extract_ips.py not found. Place this .bat in the same folder as the script.
    pause
    exit /b 1
)

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found on PATH. Install Python and ensure "Add to PATH" is checked.
    pause
    exit /b 1
)

where powershell >nul 2>&1
if %errorlevel% equ 0 (
    powershell -NoProfile -Command "python '%SCRIPT%'"
) else (
    echo PowerShell not found, falling back to cmd...
    python "%SCRIPT%"
)

@echo off
cd /d "%~dp0"

if not exist "extract_ips.py" (
    echo [ERROR] extract_ips.py not found.
    echo Make sure Run.bat and extract_ips.py are in the same folder.
    pause
    exit /b 1
)

:: Detect Python
set "PYTHON="
py --version >nul 2>&1 && set "PYTHON=py"
if not defined PYTHON python --version >nul 2>&1 && set "PYTHON=python"
if not defined PYTHON python3 --version >nul 2>&1 && set "PYTHON=python3"
if not defined PYTHON (
    echo [ERROR] Python not found. Install Python from https://python.org
    pause
    exit /b 1
)

:: Prefer pwsh (PowerShell 7+), fall back to Windows PowerShell, then CMD
where pwsh >nul 2>&1 && (
    echo Running via pwsh...
    pwsh -NoProfile -NoLogo -ExecutionPolicy Bypass -Command "$env:PYTHONIOENCODING='utf-8'; & '%PYTHON%' extract_ips.py; if ($?) { Write-Host ''; Write-Host 'Done. Press Enter to close...' } else { Write-Host ''; Write-Host 'Script error. Press Enter to close...' }; Read-Host"
    exit /b 0
)
where powershell >nul 2>&1 && (
    echo Running via powershell...
    powershell -NoProfile -NoLogo -ExecutionPolicy Bypass -Command "$env:PYTHONIOENCODING='utf-8'; & '%PYTHON%' extract_ips.py; if ($?) { Write-Host ''; Write-Host 'Done. Press Enter to close...' } else { Write-Host ''; Write-Host 'Script error. Press Enter to close...' }; Read-Host"
    exit /b 0
)

:: No PowerShell — run directly in CMD
set "PYTHONIOENCODING=utf-8"
%PYTHON% extract_ips.py
pause

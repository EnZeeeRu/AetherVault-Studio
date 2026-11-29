@echo off
setlocal EnableExtensions
title AetherVault Studio v7.3 Lamppost - Portable Launcher
cd /d "%~dp0"

set "PY_CMD="
set "PYW_CMD="
if exist "%~dp0.venv\Scripts\python.exe" set "PY_CMD=%~dp0.venv\Scripts\python.exe"
if exist "%~dp0.venv\Scripts\pythonw.exe" set "PYW_CMD=%~dp0.venv\Scripts\pythonw.exe"

if not defined PY_CMD (
    where py >nul 2>&1 && (
        for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PY_CMD=%%P"
    )
)
if not defined PY_CMD (
    where python >nul 2>&1 && (
        for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "PY_CMD=%%P"
    )
)

if not defined PY_CMD (
    echo =======================================================================
    echo  [AETHERVAULT STUDIO] Python 3.10+ was not found on this PC.
    echo =======================================================================
    where winget >nul 2>&1
    if %errorlevel%==0 (
        choice /C YN /M "Install Python 3.11 automatically via winget now?"
        if not errorlevel 2 (
            winget install -e --id Python.Python.3.11 --accept-package-agreements --accept-source-agreements
            echo [OK] Please close and double-click Launch.bat again!
            pause
            exit /b 0
        )
    )
    echo Download Python 3.11+ from https://www.python.org/downloads/ (check Add to PATH).
    pause
    exit /b 1
)

if not defined PYW_CMD (
    for %%F in ("%PY_CMD%") do if exist "%%~dpFpythonw.exe" set "PYW_CMD=%%~dpFpythonw.exe"
)

set "USE_CLI=0"
for %%A in (%*) do (
    if /I "%%~A"=="--cli" set "USE_CLI=1"
)

if "%USE_CLI%"=="1" (
    "%PY_CMD%" "%~dp0manager.py" %*
    exit /b %errorlevel%
)
if defined PYW_CMD (
    start "" "%PYW_CMD%" "%~dp0manager.py" %*
    exit /b 0
)
"%PY_CMD%" "%~dp0manager.py" %*

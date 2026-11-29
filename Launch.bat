@echo off
setlocal EnableExtensions
title AetherVault Studio v7.15.1 Lamppost - Portable Launcher
cd /d "%~dp0"

set "PY_CMD="
set "PYW_CMD="

if exist "%~dp0.venv\Scripts\python.exe" set "PY_CMD=%~dp0.venv\Scripts\python.exe"
if exist "%~dp0.venv\Scripts\pythonw.exe" set "PYW_CMD=%~dp0.venv\Scripts\pythonw.exe"
if defined PY_CMD goto :resolve_pyw

where py >nul 2>&1
if errorlevel 1 goto :try_python
for /f "usebackq delims=" %%P in (`py -3 -c "import sys; print(sys.executable)" 2^>nul`) do set "PY_CMD=%%P"
if defined PY_CMD goto :resolve_pyw

:try_python
where python >nul 2>&1
if errorlevel 1 goto :no_python
for /f "usebackq delims=" %%P in (`python -c "import sys; print(sys.executable)" 2^>nul`) do set "PY_CMD=%%P"
if defined PY_CMD goto :resolve_pyw

:no_python
echo =======================================================================
echo  [AETHERVAULT STUDIO] Python 3.10+ was not found on this PC.
echo =======================================================================
where winget >nul 2>&1
if errorlevel 1 goto :manual_python
choice /C YN /M "Install Python 3.11 automatically via winget now?"
if errorlevel 2 goto :manual_python
winget install -e --id Python.Python.3.11 --accept-package-agreements --accept-source-agreements
echo [OK] Please close and double-click Launch.bat again!
pause
exit /b 0

:manual_python
echo Download Python 3.11+ from https://www.python.org/downloads/ and check Add to PATH.
pause
exit /b 1

:resolve_pyw
if not defined PYW_CMD for %%F in ("%PY_CMD%") do if exist "%%~dpFpythonw.exe" set "PYW_CMD=%%~dpFpythonw.exe"

set "USE_CONSOLE=0"
for %%A in (%*) do if /I "%%~A"=="--cli" set "USE_CONSOLE=1"
for %%A in (%*) do if /I "%%~A"=="--debug" set "USE_CONSOLE=1"
if "%USE_CONSOLE%"=="1" goto :run_console
if defined PYW_CMD goto :run_windowless

:run_console
"%PY_CMD%" "%~dp0manager.py" %*
set "AVS_RC=%errorlevel%"
if not "%AVS_RC%"=="0" echo.
if not "%AVS_RC%"=="0" echo [AETHERVAULT STUDIO] Launcher exited with code %AVS_RC%.
if not "%AVS_RC%"=="0" pause
exit /b %AVS_RC%

:run_windowless
start "" "%PYW_CMD%" "%~dp0manager.py" %*
exit /b 0

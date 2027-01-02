@echo off
REM CampusMate v2 — one-command launcher (Windows)
REM Creates a virtual environment, installs deps, starts the Flask showcase.

setlocal enabledelayedexpansion

set VENV=.venv
set PYTHON=python
set PORT=5000

echo ============================================================
echo CampusMate v2  —  Keyword-Matching Chatbot (Skill 02)
echo ============================================================

REM 1. Create venv if missing
if not exist "%VENV%\" (
    echo [1/3] Creating virtual environment...
    %PYTHON% -m venv %VENV% || goto :error
) else (
    echo [1/3] Virtual environment exists.
)

REM 2. Install deps
echo [2/3] Installing dependencies...
%VENV%\Scripts\python -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto :error

REM 3. Start app
echo [3/3] Starting Flask on http://127.0.0.1:%PORT% ...
echo.
echo Press Ctrl+C to stop.
echo.

%VENV%\Scripts\python app.py

goto :eof

:error
echo.
echo [ERROR] Something failed. Check output above.
pause
exit /b 1
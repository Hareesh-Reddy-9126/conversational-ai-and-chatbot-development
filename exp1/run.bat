@echo off
rem One-command launcher for CampusMate (Skill 01) on Windows.
rem Creates .venv if needed, installs Flask, then starts the web showcase.
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
    set "PY=py"
) else (
    set "PY=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment in .venv ...
    %PY% -m venv .venv || goto :error
)

call ".venv\Scripts\activate.bat"
python -m pip install --quiet --disable-pip-version-check -r requirements.txt || goto :error

echo.
echo Starting CampusMate at http://127.0.0.1:5000  (press Ctrl+C to stop)
echo Tip: the CLI needs no install - run "python chatbot.py --demo".
echo.
python app.py
goto :eof

:error
echo.
echo Setup failed. Make sure Python 3.10 or newer is installed and available on PATH.
exit /b 1

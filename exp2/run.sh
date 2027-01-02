#!/usr/bin/env bash
# CampusMate v2 — one-command launcher (macOS / Linux / Git Bash / WSL)
# Creates a virtual environment, installs deps, starts the Flask showcase.

set -euo pipefail

VENV=".venv"
PYTHON="${PYTHON:-python3}"
PORT="${PORT:-5000}"

echo "============================================================"
echo "CampusMate v2  —  Keyword-Matching Chatbot (Skill 02)"
echo "============================================================"

# 1. Create venv if missing
if [[ ! -d "$VENV" ]]; then
    echo "[1/3] Creating virtual environment..."
    "$PYTHON" -m venv "$VENV"
else
    echo "[1/3] Virtual environment exists."
fi

# 2. Install deps
echo "[2/3] Installing dependencies..."
"$VENV/bin/python" -m pip install --quiet --disable-pip-version-check -r requirements.txt

# 3. Start app
echo "[3/3] Starting Flask on http://127.0.0.1:$PORT ..."
echo
echo "Press Ctrl+C to stop."
echo

exec "$VENV/bin/python" app.py
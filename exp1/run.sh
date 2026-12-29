#!/usr/bin/env bash
# One-command launcher for CampusMate (Skill 01).
# Creates .venv if needed, installs Flask, then starts the web showcase.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

PYTHON_BIN="${PYTHON:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

if [ ! -x ".venv/bin/python" ]; then
  echo "Creating virtual environment in .venv ..."
  "$PYTHON_BIN" -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --quiet --disable-pip-version-check -r requirements.txt

echo
echo "Starting CampusMate at http://127.0.0.1:5000  (press Ctrl+C to stop)"
echo "Tip: the CLI needs no install — run 'python chatbot.py --demo'."
echo
exec python app.py

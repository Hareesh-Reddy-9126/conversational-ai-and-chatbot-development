# CampusMate v2 (Skill 02) developer shortcuts
# Works on macOS / Linux and Windows (Git Bash, MSYS, or make with cmd).

PYTHON ?= python
VENV ?= .venv
ifeq ($(OS),Windows_NT)
	VENV_PY := $(VENV)/Scripts/python.exe
else
	VENV_PY := $(VENV)/bin/python
endif

.PHONY: help venv install install-dev run cli demo intents test lint check clean

help:
	@echo "CampusMate v2 developer shortcuts:"
	@echo "  make install       Create .venv and install Flask"
	@echo "  make install-dev   Install runtime + dev dependencies (Ruff)"
	@echo "  make run           Start the Flask web showcase at http://127.0.0.1:5000"
	@echo "  make cli           Start the interactive CLI chat"
	@echo "  make demo          Run the scripted CLI showcase (no Flask needed)"
	@echo "  make intents       Print all intents and keywords"
	@echo "  make test          Run all unittest checks"
	@echo "  make lint          Run Ruff"
	@echo "  make check         Lint + tests (same as CI)"
	@echo "  make clean         Remove caches and the virtual environment"

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(VENV_PY) -m pip install --quiet --disable-pip-version-check -r requirements.txt

install-dev: venv
	$(VENV_PY) -m pip install --quiet --disable-pip-version-check -r requirements-dev.txt

run: install
	$(VENV_PY) app.py

cli:
	$(PYTHON) -X utf8 chatbot.py

demo:
	$(PYTHON) -X utf8 chatbot.py --demo

intents:
	$(PYTHON) -X utf8 chatbot.py --rules

test: install-dev
	$(VENV_PY) -X utf8 -m unittest discover -s tests -v

lint: install-dev
	$(VENV_PY) -m ruff check .

check: lint test

clean:
	rm -rf $(VENV) __pycache__ tests/__pycache__ .ruff_cache .pytest_cache instance server.log
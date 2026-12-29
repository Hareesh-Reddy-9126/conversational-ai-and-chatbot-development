# Changelog

All notable changes to this repository are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

- `exp2/` — Create a Chatbot Using Keyword Matching (Skill 02).
- `exp3/` … `exp14/` — the remaining skilling sessions of course 24ALT3303.

## [1.0.0] - 2026-12-29

First public release of the course repository, shipping **Skill 01: CampusMate**.

### Added — course repository

- Root `README.md` with an animated 3D course banner, course snapshot, 14-session roadmap, repository layout, quick start and quality gates.
- `assets/course-banner.svg` — animated 3D isometric skill staircase (Skill 01 live, Skills 02–14 upcoming).
- Open-source community health files: MIT `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`.
- Repository configuration: `.gitignore`, `.gitattributes`, `.editorconfig`.
- GitHub automation: CI workflow (`.github/workflows/ci.yml`), Dependabot (`.github/dependabot.yml`), issue forms and pull-request template.

### Added — `exp1/` CampusMate (Skill 01 · Build a Rule-Based Chatbot Using Python)

- **Rule engine** (`chatbot.py`)
  - 17 explicit `if / elif` topic rules (`R01`–`R17`) plus a safe fallback rule (`R99`).
  - Deterministic text normalization: Unicode NFKC, lowercase, punctuation removal, whitespace collapsing.
  - Whole-word / whole-phrase keyword matching so `fee` never matches inside `coffee`.
  - Explainable response model (`BotResponse`, `RuleTrace`) exposing matched keyword, rules checked, plain-English `why` and latency.
  - Standard-library-only CLI: interactive chat, `--demo` scripted showcase, `--rules` rulebook printer and `--version`.
- **Flask API and web showcase** (`app.py`, `templates/`, `static/`)
  - `GET /`, `GET /api/health`, `GET /api/rules`, `POST /api/chat` with validation and JSON error handlers.
  - Responsive three-column chat workspace, live trace inspector, clickable rulebook, suggestion chips, session statistics, keyboard-accessible tabs and reduced-motion support.
  - Self-hosted Bricolage Grotesque, DM Sans and JetBrains Mono fonts with their OFL 1.1 license texts.
- **Tests** (`tests/`)
  - 48 `unittest` checks: 31 for the rule engine and CLI, 17 for the Flask API. No test dependencies beyond Flask.
- **Documentation and visual assets** (`docs/`, `screenshots/`)
  - Animated 3D README banner (`docs/assets/banner.svg`), animated architecture diagram (`docs/assets/architecture.svg`) and a recorded 14-second demo GIF (`docs/assets/demo.gif`).
  - Six desktop and mobile screenshots.
  - `docs/EXPERIMENT_RECORD.md` (aim, procedure, observations, result, viva notes) and `docs/SHOWCASE_GUIDE.md` (3-minute demo script and Q&A).
  - `docs/Skill1_CampusMate_Showcase.pptx` — presentation deck for the classroom demo.
- **Tooling**
  - `requirements.txt`, `requirements-dev.txt`, `pyproject.toml` (Ruff configuration), `run.bat`, `run.sh`, `Makefile`.

### Added — continuous integration

- GitHub Actions CI running Ruff and all 48 unit/API tests on Python 3.10, 3.11, 3.12 and 3.13 inside `exp1/`.
- Live-server smoke job that boots `exp1/app.py`, then probes `/api/health`, `/api/rules`, `/api/chat` (fee match + fallback) and the HTML page.

[Unreleased]: https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/releases/tag/v1.0.0

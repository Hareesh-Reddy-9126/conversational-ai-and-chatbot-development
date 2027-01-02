# Changelog

All notable changes to this repository are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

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

## [1.1.0] - 2027-01-02

Second public release, shipping **Skill 02: CampusMate v2** (Keyword Matching).

### Added — `exp2/` CampusMate v2 (Skill 02 · Create a Chatbot Using Keyword Matching)

- **Keyword engine** (`chatbot.py`)
  - 15 intent objects + fallback loaded from `rules.json` (declarative, editable without code changes).
  - Priority-sorted matching loop (numeric `priority` field, higher = checked first), tie-break by intent ID.
  - Per-intent `confidence` scores (0.0–1.0) returned in trace for UI confidence bars.
  - Cached whole-word regex per keyword (same NFKC + lookaround boundaries as Skill 01).
  - Stdlib-only CLI: interactive chat, `--demo` scripted showcase, `--rules` intent printer, `--json` machine output, `--version`.
- **Flask API and web showcase** (`app.py`, `templates/`, `static/`)
  - `GET /`, `GET /api/health`, `GET /api/intents`, `POST /api/chat` with validation and JSON error handlers.
  - Responsive three-column chat workspace, live trace inspector, clickable **Intent Index** tab, suggestion chips, session statistics.
  - Trace shows matched keyword, intent, intents checked, latency, confidence bar, plain-English `why`.
  - Intent Details drawer shows keywords, priority, confidence, suggestions.
  - Same self-hosted fonts and accessibility features as exp1.
- **Tests** (`tests/`)
  - 55 `unittest` checks: 39 for the keyword engine and CLI, 16 for the Flask API.
  - Covers normalization, keyword boundaries, all intents, priority conflicts, trace fields, fallback, determinism, CLI flags, API success/error paths.
- **Documentation and visual assets** (`docs/`, `screenshots/`)
  - Animated 3D README banner (`docs/assets/banner.svg`), animated architecture diagram (`docs/assets/architecture.svg`).
  - Six desktop and mobile screenshots.
  - `docs/EXPERIMENT_RECORD.md` (aim, procedure, observations, result, viva notes) and `docs/SHOWCASE_GUIDE.md` (3-minute demo script and Q&A).
  - `docs/Skill2_CampusMate_Showcase.pptx` — presentation deck for the classroom demo.
- **Tooling**
  - `requirements.txt`, `requirements-dev.txt`, `pyproject.toml` (Ruff), `run.bat`, `run.sh`, `Makefile`.

### Changed — continuous integration

- CI workflow now runs lint + tests on Python 3.10–3.13 for both `exp1/` and `exp2/`.
- Live-server smoke test for `exp2/` probes `/api/health`, `/api/intents`, `/api/chat` (fee → `fees`, hostel fee → `hostel`, coffee → fallback, empty → 400) and the HTML page.
- Dependabot watches `pip` in `exp2/` and GitHub Actions weekly.

[Unreleased]: https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/releases/tag/v1.0.0

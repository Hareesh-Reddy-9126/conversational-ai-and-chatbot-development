# Contributing

Thanks for your interest in improving **Conversational AI & Chatbot Development** (course 24ALT3303)!
This repository is a learning-in-public course repo, and thoughtful contributions are welcome — whether that is a bug report, a documentation fix, a new test, or an improvement to an experiment.

Please read this guide together with our [Code of Conduct](CODE_OF_CONDUCT.md) and [Security Policy](SECURITY.md) before you start.

---

## Table of contents

- [Ways to contribute](#ways-to-contribute)
- [Development setup](#development-setup)
- [Before you open a pull request](#before-you-open-a-pull-request)
- [Coding standards](#coding-standards)
- [Adding a new experiment (`expN/`)](#adding-a-new-experiment-expn)
- [Adding a rule to CampusMate (`exp1/`)](#adding-a-rule-to-campusmate-exp1)
- [Commit and pull-request conventions](#commit-and-pull-request-conventions)
- [Reporting bugs and requesting features](#reporting-bugs-and-requesting-features)
- [Reporting security issues](#reporting-security-issues)

---

## Ways to contribute

| I want to… | Do this |
|---|---|
| Report something that is broken | Open a [bug report](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/issues/new/choose) |
| Suggest a feature or a better rule | Open a [feature request](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/issues/new/choose) |
| Fix a typo, broken link, or unclear explanation | Small PRs are welcome — no issue needed |
| Improve tests, accessibility or CI | Open an issue or PR describing the change |
| Add an experiment from the course handout | Follow [Adding a new experiment](#adding-a-new-experiment-expn) |

If you are unsure whether something is in scope, open an issue first. It is easier to discuss an idea than to rework a large pull request.

---

## Development setup

### Requirements

- **Python 3.10 or newer** (CI tests 3.10, 3.11, 3.12 and 3.13)
- **Git**
- Optional: a modern browser (Chrome, Edge or Firefox) to check the UI

### 1. Fork and clone

```bash
git clone https://github.com/<your-username>/conversational-ai-and-chatbot-development.git
cd conversational-ai-and-chatbot-development
```

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies for the experiment you are changing

All experiments live in their own folder. For `exp1/`:

```bash
cd exp1
python -m pip install -r requirements-dev.txt
```

### 4. Run the checks

```bash
# Lint
ruff check .

# All 48 unit + API tests
python -X utf8 -m unittest discover -s tests -v

# Optional: boot the web showcase
python app.py        # → http://127.0.0.1:5000
```

---

## Before you open a pull request

- [ ] Your change is focused on one experiment or one concern.
- [ ] `ruff check .` passes inside every experiment folder you touched (`exp1/`).
- [ ] `python -X utf8 -m unittest discover -s tests -v` passes inside the affected experiment.
- [ ] New behaviour has tests (engine logic, API responses, CLI output, or manual UI screenshots as appropriate).
- [ ] Documentation is updated: the experiment `README.md`, `docs/`, and `CHANGELOG.md` under `[Unreleased]` when user-visible.
- [ ] No secrets, tokens, virtual environments, `__pycache__` folders or generated junk files are committed.
- [ ] The pull-request template is filled in, with screenshots or sample trace JSON for UI changes.

CI runs automatically on every pull request. A pull request should be green before it is merged.

---

## Coding standards

### Python (`exp1/` and future experiments)

- Target **Python 3.10+** syntax (`X | None`, `from __future__ import annotations`).
- Formatting follows **Ruff** with the configuration in `exp1/pyproject.toml` (line length 120, double quotes, sorted imports, `E`, `F`, `I`, `UP`, `B` rules).
- Use type hints for public functions and dataclasses for structured data.
- Keep the rule engine free of third-party imports — `chatbot.py` must stay runnable with the Python standard library alone.
- Prefer small, named functions and clear docstrings over comments that restate the code.
- User-facing strings should be plain English, inclusive, and free of jargon that a first-year student would not recognise.

### Web (`templates/`, `static/`)

- Vanilla HTML, CSS and JavaScript only — no build step and no front-end framework.
- Render every dynamic value as **text** (`textContent`), never as HTML. Bot replies and user input must not be injected with `innerHTML`.
- Keep the interface keyboard accessible: visible `:focus-visible` outlines, proper ARIA roles for tabs and live regions, and `prefers-reduced-motion` support.
- Honour the existing design tokens and breakpoints in `static/styles.css` instead of adding one-off overrides.

### Documentation and assets

- Write Markdown with one sentence per line where practical (clean diffs) and wrap code blocks in a language tag.
- Every image needs meaningful `alt` text. Animated assets should keep their text readable at static first-frame.
- Label fictional data as **sample data** wherever it appears.

---

## Adding a new experiment (`expN/`)

Each skilling session from the course handout gets its own top-level folder:

```text
expN/
├── README.md            # showcase README: banner, demo GIF, features, how to run, tests, rule/model details
├── docs/
│   ├── EXPERIMENT_RECORD.md
│   ├── SHOWCASE_GUIDE.md
│   └── assets/          # animated SVG banner, architecture, demo GIF
├── screenshots/
├── tests/
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml       # Ruff config (copy from exp1 and adjust)
```

Checklist for a new experiment:

- [ ] Folder is named `expN/` (lowercase, matching the session number on the handout).
- [ ] Code runs from a clean clone using the steps in its README and starts with a single command.
- [ ] Automated tests cover the core behaviour and pass on Python 3.10–3.13.
- [ ] `requirements.txt` lists runtime dependencies with version bounds; `requirements-dev.txt` adds lint/test tooling.
- [ ] README includes: what it does, animated artwork, a short demo (GIF or code block), how it works, how to run, tests and a `../LICENSE` link.
- [ ] The new folder is added to the root `README.md` roadmap and layout, and `CHANGELOG.md` is updated.
- [ ] `.github/workflows/ci.yml` is extended so CI lints and tests the new experiment.
- [ ] Any dataset, image, font or audio asset is either original, generated in-repo, or licensed for reuse with its license included.

---

## Adding a rule to CampusMate (`exp1/`)

1. **Define the rule** in `RULES` in `exp1/chatbot.py` using `_rule(...)`:
   - pick the next free ID (`R18`, …) and a short topic name;
   - list lowercase whole-word triggers (phrases are allowed);
   - write a clear, sample-data reply and four follow-up suggestions that each hit a real rule (not `R17`).
2. **Insert its branch** into the `if / elif` chain in `match_rule()`. Order matters: the first matching rule wins, so put more specific topics above broader ones, and never insert `R99` — it is the final `else`.
3. **Add tests** in `exp1/tests/test_chatbot.py`:
   - the sample prompt triggers the new rule;
   - a boundary case (a word that must *not* trigger it);
   - priorities relative to neighbouring rules;
   - update any test that asserts a total rule count (currently 17 active / 18 total).
4. **Update docs** if the count or feature list changes: `exp1/README.md`, `exp1/docs/EXPERIMENT_RECORD.md`, root `README.md`, `CHANGELOG.md`, and the UI copy that mentions “17 rules”.
5. Run `ruff check .` and the full test suite inside `exp1/`.

Because the UI loads the rulebook from `GET /api/rules`, new rules appear in the inspector automatically — no front-end change is required.

---

## Commit and pull-request conventions

Use short, imperative commit subjects in [Conventional Commits](https://www.conventionalcommits.org/) style. Scopes are optional but helpful:

```text
feat(exp1): add scholarship renewal rule
fix(exp1): keep "coffee" from matching the fee rule
docs: add viva questions to the exp1 showcase guide
ci: run smoke test on Python 3.13
chore(deps): bump flask from 3.1.1 to 3.1.2
```

- Keep each commit logically small.
- Reference issues in the pull-request description (`Closes #12`), not in every commit subject.
- Do not force-push to `main`; open a feature branch such as `feat/exp2-keyword-chatbot` or `fix/exp1-fee-trigger`.
- PR titles should follow the same Conventional Commits style.

---

## Reporting bugs and requesting features

Use the GitHub issue forms:

- **Bug report** — include what happened, what you expected, exact steps, your environment (OS, Python, Flask, browser) and any trace JSON, logs or screenshots.
- **Feature request** — describe the problem, the proposed solution, alternatives you considered, and whether it comes from the course handout or is an extra idea.

Please search existing issues first. For questions about course content, mention the skilling session number (`Skill 01`, `Skill 07`, …) so the context is clear.

---

## Reporting security issues

**Do not open a public issue for security problems.** Follow the private reporting steps in [SECURITY.md](SECURITY.md).

---

## Licence

By contributing, you agree that your contributions are licensed under the repository's [MIT License](LICENSE).

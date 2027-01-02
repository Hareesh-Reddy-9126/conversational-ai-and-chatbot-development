<div align="center">

<img src="assets/course-banner.svg" alt="Animated 3D course banner: Conversational AI and Chatbot Development. Skill 01 rule-based is live; Skills 02 to 14 are coming soon." width="100%" />

# Conversational AI & Chatbot Development

**Course repository · 24ALT3303 · K L Deemed to be University · 2026–2027, Even Semester**

From transparent Python `if / elif` rules to a deployable AI chatbot — built one skilling session at a time.

[![CI](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask 3](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Skills shipped](https://img.shields.io/badge/skilling%20sessions-2%20of%2014%20shipped-FFD43B?labelColor=11152A)](#-skilling-session-roadmap)
[![Open Source Love](https://img.shields.io/badge/Open%20Source-%E2%9D%A4-FF69B4.svg)](#-contributing)

[**Skill 01 · CampusMate**](exp1/README.md) · [Course snapshot](#-course-snapshot) · [14-session roadmap](#-skilling-session-roadmap) · [Repository layout](#-repository-layout) · [Quick start](#-quick-start) · [Quality gates](#-quality-gates) · [Contributing](#-contributing)

</div>

---

## 📚 Course snapshot

| | |
|---|---|
| **Course** | Conversational AI and Chatbot Development |
| **Course code** | 24ALT3303 |
| **Programme** | B.Tech CSE · 2026–2027, Even Semester |
| **University** | K L Deemed to be University |
| **Structure** | 3-0-0-2 · 3.5 credits · 14 skilling sessions |
| **Course coordinator** | Aravinth S Seshadri |
| **Maintainer** | [Hareesh Reddy](https://github.com/Hareesh-Reddy-9126) |
| **Licence** | [MIT](LICENSE) |

**What this repository is.** One version-controlled home for every skilling session in the course. Each session lives in its own numbered folder — `exp1/`, `exp2/`, … — and is treated like a real open-source project: runnable code, automated tests, a showcase README with animated 3D artwork and a live demo, architecture notes, and documentation you can open during the viva.

**What it is not.** A folder of classroom scripts. Every experiment should run from a clean clone, explain every line of its logic, and pass CI before it lands on `main`.

---

## 🚀 Skill 01 · CampusMate

> **Build a Rule-Based Chatbot Using Python** — ✅ **Complete** · [`exp1/`](exp1/README.md) · `v1.0.0`

**CampusMate** is a college helpdesk chatbot that answers questions about 17 campus topics — fees, hostel, placements, exams, scholarships and more — using **only explicit `if / elif` rules**. No ML models, no NLP libraries, no LLM or external AI APIs. Every reply ships with a trace that proves which rule fired, which keyword matched, how many rules were checked, and why.

<a href="exp1/README.md"><img src="exp1/screenshots/02-live-trace.png" alt="CampusMate web app: chat in the centre, live rule trace inspector on the right" width="100%" /></a>

| | |
|---|---|
| **Rule engine** | 17 topic rules (`R01`–`R17`) + a safe fallback (`R99`), whole-word keyword matching, deterministic normalization (case, punctuation, Unicode NFKC) |
| **Web showcase** | Flask JSON API + responsive UI with a live trace inspector, clickable rulebook, suggestion chips and session stats |
| **Explainability** | Every reply carries `rule`, `trace` (raw input, normalized input, matched keyword, rules checked, latency, plain-English `why`) and follow-up `suggestions` |
| **CLI** | `python chatbot.py` (interactive), `--demo` (scripted 8-turn showcase), `--rules` (print the rulebook) — standard library only |
| **Verification** | 48 automated `unittest` checks (engine/CLI + API), Ruff lint, 126-check Playwright browser QA, CI on Python 3.10–3.13 |
| **Docs** | [Showcase README](exp1/README.md) · [Experiment record](exp1/docs/EXPERIMENT_RECORD.md) · [Showcase & viva guide](exp1/docs/SHOWCASE_GUIDE.md) · [Presentation deck](exp1/docs/Skill1_CampusMate_Showcase.pptx) |

### 🎬 Watch the 14-second demo

<img src="exp1/docs/assets/demo.gif" alt="Animated demo of CampusMate: asking about fees, a hostel fee question that hits the hostel rule, a coffee fallback, opening the rulebook tab and clicking R05 Placements" width="100%" />

<p align="center"><sub>Recorded from the live app: fee structure → hostel fee (R02 beats R07) → coffee (R99 fallback, no false “fee” match) → rulebook → R05 Placements.</sub></p>

**Try it in 30 seconds:**

```bash
git clone https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development.git
cd conversational-ai-and-chatbot-development/exp1
python -m pip install -r requirements.txt
python app.py        # open http://127.0.0.1:5000
```

No install needed for the CLI: `python chatbot.py --demo`.

➡️ **[Read the full CampusMate showcase — architecture, rulebook, API reference, tests and viva notes →](exp1/README.md)**

---

## 🧭 Skilling session roadmap

All 14 skilling sessions below are listed in the course handout and map to **CO5**. Each completed session gets its own folder with the same open-source quality bar.

| # | Skilling session | What it covers | Status | Folder |
|:--:|---|---|:--:|---|
| **01** | **Build a Rule-Based Chatbot Using Python** | Explicit `if / elif` rules, deterministic replies, explainable trace | ✅ **Complete** | [`exp1/`](exp1/README.md) |
| **02** | **Create a Chatbot Using Keyword Matching** | Priority-sorted keyword index, JSON-driven intents, confidence scores | ✅ **Complete** | [`exp2/`](exp2/README.md) |
| 03 | Text Preprocessing Using Python | Lowercasing, punctuation, regex cleaning, normalization | ⏳ Planned | `exp3/` |
| 04 | Tokenization and Stop-word Removal Using NLTK | NLTK tokenizers, stop words, text cleaning | ⏳ Planned | `exp4/` |
| 05 | Develop a Simple FAQ Chatbot | FAQ matching and retrieval | ⏳ Planned | `exp5/` |
| 06 | Text Classification Using Bag-of-Words | Feature vectors and text classifiers | ⏳ Planned | `exp6/` |
| 07 | Sentiment Analysis of Text | Polarity scoring and sentiment models | ⏳ Planned | `exp7/` |
| 08 | Spam Message Detection Using Machine Learning | Spam vs. legitimate message classifier | ⏳ Planned | `exp8/` |
| 09 | Text Classification Using Naive Bayes | Naive Bayes classification | ⏳ Planned | `exp9/` |
| 10 | Intent Identification for a Chatbot | Intent classification for user messages | ⏳ Planned | `exp10/` |
| 11 | Develop a Simple NLP-Based Chatbot | End-to-end NLP chatbot pipeline | ⏳ Planned | `exp11/` |
| 12 | Develop a Chatbot Using Python and Flask | Chatbot backend and web interface | ⏳ Planned | `exp12/` |
| 13 | Create a Chatbot Using Streamlit | Streamlit chat application | ⏳ Planned | `exp13/` |
| 14 | Develop and Deploy a Simple Chatbot Application | Packaging and deployment | ⏳ Planned | `exp14/` |

> **Progress:** `2 / 14` skilling sessions shipped. Watch this space — and the [CHANGELOG](CHANGELOG.md) — as the semester progresses.

---

## 📁 Repository layout

```text
conversational-ai-and-chatbot-development/
├── .github/
│   ├── workflows/ci.yml          # Lint + 48 tests on Python 3.10–3.13 + live server smoke test
│   ├── dependabot.yml            # Weekly pip and GitHub Actions updates
│   ├── ISSUE_TEMPLATE/           # Bug report form, feature request form, contact links
│   └── PULL_REQUEST_TEMPLATE.md
├── assets/
│   └── course-banner.svg         # Animated 3D course banner (used above)
├── exp1/                         # ⭐ Skill 01 — CampusMate, the rule-based chatbot
│   ├── app.py                    # Flask JSON API + web showcase entry point
│   ├── chatbot.py                # Rule engine, 17 if/elif rules + R99 fallback, CLI
│   ├── templates/index.html      # Chat workspace, trace inspector, rulebook
│   ├── static/                   # styles.css, app.js, favicon, self-hosted fonts (+ OFL licences)
│   ├── tests/                    # 48 unittest checks (test_chatbot.py + test_app.py)
│   ├── docs/
│   │   ├── assets/               # Animated 3D banner, architecture diagram, demo.gif
│   │   ├── EXPERIMENT_RECORD.md  # Aim, procedure, observations, result, viva notes
│   │   ├── SHOWCASE_GUIDE.md     # 3-minute demo script and Q&A
│   │   └── Skill1_CampusMate_Showcase.pptx
│   ├── screenshots/              # Desktop + mobile screenshots
│   ├── requirements.txt          # Runtime dependency: Flask 3.x
│   ├── requirements-dev.txt      # + Ruff
│   ├── pyproject.toml            # Ruff configuration
│   ├── Makefile / run.sh / run.bat
│   └── README.md                 # Full CampusMate showcase
├── exp2/                         # ⭐ Skill 02 — CampusMate v2, keyword-matching chatbot
│   ├── app.py                    # Flask JSON API + web showcase entry point
│   ├── chatbot.py                # Keyword engine, priority-sorted intents, JSON-driven, CLI
│   ├── rules.json                # 15 intents + fallback: keywords, responses, priority, confidence
│   ├── templates/index.html      # Chat workspace, trace inspector, Intent Index
│   ├── static/                   # styles.css, app.js, favicon, self-hosted fonts (+ OFL licences)
│   ├── tests/                    # 55 unittest checks (test_chatbot.py + test_app.py)
│   ├── docs/
│   │   ├── assets/               # Animated 3D banner, architecture diagram, demo.gif
│   │   ├── EXPERIMENT_RECORD.md  # Aim, procedure, observations, result, viva notes
│   │   ├── SHOWCASE_GUIDE.md     # 3-minute demo script and Q&A
│   │   └── Skill2_CampusMate_Showcase.pptx
│   ├── screenshots/              # Desktop + mobile screenshots
│   ├── requirements.txt          # Runtime dependency: Flask 3.x
│   ├── requirements-dev.txt      # + Ruff
│   ├── pyproject.toml            # Ruff configuration
│   ├── Makefile / run.sh / run.bat
│   └── README.md                 # Full CampusMate v2 showcase
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
├── LICENSE
└── README.md                     # ← you are here
```

Future experiments `exp2/` … `exp14/` will follow the same shape: numbered folder, runnable code, tests, `docs/` with an experiment record and showcase guide, visual assets, and a README that links back to this course overview.

---

## ⚡ Quick start

### Run Skill 01 · CampusMate

```bash
git clone https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development.git
cd conversational-ai-and-chatbot-development/exp1
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** and try:

1. Click **Fee structure** — rule `R07` fires after checking 7 rules.
2. Type **“What is the HOSTEL fee?!”** — normalization strips the noise, and `R02 Hostel` wins because it is checked before `R07`.
3. Type **“coffee”** — no rule matches (whole-word guard keeps `fee` out of `coffee`), so `R99 Fallback` replies safely.
4. Open the **Rulebook** tab and click any rule to send its sample question. Watch the **Live trace** tab explain each step.

Prefer the terminal? `chatbot.py` needs no third-party packages at all:

```bash
cd exp1
python chatbot.py --demo      # scripted 8-message showcase
python chatbot.py             # interactive chat ("rules" shows the rulebook, "exit" quits)
python chatbot.py --rules     # print all 18 rules with triggers and sample prompts
```

Want the scripted classroom walkthrough? See [`exp1/docs/SHOWCASE_GUIDE.md`](exp1/docs/SHOWCASE_GUIDE.md).

### Verify it yourself

```bash
cd exp1
python -m pip install -r requirements-dev.txt
ruff check .
python -X utf8 -m unittest discover -s tests -v     # Ran 48 tests ... OK
```

No install at all? `run.bat` (Windows) and `run.sh` (macOS/Linux) create a virtual environment, install dependencies and start the app in one step.

---

## 🌐 Live Localhost Links (for Classroom Demo)

| Experiment | Skill | URL | Engine |
|---|---|---|---|
| **Exp 1** | 01 — Rule-Based | <http://127.0.0.1:5000> | `if / elif` chain (17 rules + R99) |
| **Exp 2** | 02 — Keyword Matching | <http://127.0.0.1:5001> | Priority-sorted keyword index (17 intents + fallback) |

**To start both servers:**
```bash
# Terminal 1 — Exp 1
cd exp1 && python app.py

# Terminal 2 — Exp 2
cd exp2 && $env:PORT="5001"; python app.py   # PowerShell
# or: PORT=5001 python app.py                 # Bash/WSL/Linux/macOS
```

**One-command launchers (no manual venv):**
```bash
# Exp 1
cd exp1 && run.bat        # Windows
cd exp1 && ./run.sh       # Git Bash / WSL / Linux / macOS

# Exp 2
cd exp2 && run.bat
cd exp2 && ./run.sh
```

> **Note:** These are local development servers. For a public URL, deploy to Render/Railway/PythonAnywhere (see [CONTRIBUTING.md](CONTRIBUTING.md)).

---

## ✅ Quality gates

Every push and pull request to `main` runs the workflow in [`.github/workflows/ci.yml`](.github/workflows/ci.yml):

| Job | What it does |
|---|---|
| **Lint & test** (`Python 3.10`, `3.11`, `3.12`, `3.13`) | Installs `exp1/requirements-dev.txt`, runs `ruff check .` and all 48 `unittest` checks |
| **Live server smoke test** | Boots `exp1/app.py`, then probes `GET /api/health`, `GET /api/rules`, `POST /api/chat` (fee → `R07`, `coffee` → `R99`, empty body → HTTP 400) and `GET /` over real HTTP |

Repository standards:

- 📜 **MIT licence** and [Keep a Changelog](CHANGELOG.md) format.
- 🤝 [Contributing guide](CONTRIBUTING.md), [Code of Conduct](CODE_OF_CONDUCT.md) (Contributor Covenant 2.1) and [Security Policy](SECURITY.md).
- 🐛 Structured **issue forms** (bug report, feature request) and a **pull-request template**.
- 🔄 **Dependabot** for `pip` in `exp1/` and for GitHub Actions.
- 🧹 `.gitignore`, `.gitattributes` (LF normalisation, CRLF for Windows scripts, binary asset handling) and `.editorconfig`.
- ♿ Accessible, responsive UI with self-hosted fonts and their OFL licence texts.

---

## 🧭 Design principles

1. **Explainable over magical.** If a rule fires, the app can show exactly why. No hidden model, no external API call, no prompt injection surface.
2. **Honest scope.** CampusMate is rule-based and says so. When no rule matches, it falls back instead of inventing an answer.
3. **Tests are part of the feature.** Every rule, priority conflict, API error path and CLI mode is covered by automated checks.
4. **Real open-source hygiene.** Licence, changelog, CI, templates, code of conduct, security policy and readable docs ship alongside the code.
5. **Learn in public.** Each new skilling session is added as a new experiment, keeping earlier work runnable and comparable.

---

## 🤝 Contributing

Contributions, suggestions and corrections are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) first, then:

1. Open an issue using the [bug report or feature request form](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/issues/new/choose).
2. Fork the repo and create a branch such as `feat/exp2-keyword-chatbot`.
3. Make your change with tests and docs, run `ruff check .` and the test suite inside the affected experiment.
4. Open a pull request and fill in the template.

Please follow our [Code of Conduct](CODE_OF_CONDUCT.md). For security issues, use private reporting as described in [SECURITY.md](SECURITY.md).

---

## 📌 Notes & disclaimer

- **Sample data only.** Every fee, phone number, email address, placement statistic and campus detail in CampusMate belongs to the fictional *CampusMate Institute* and exists purely for classroom demonstration.
- **Local demo server.** `python app.py` uses Flask's built-in development server. For a public deployment, put it behind a production WSGI server and reverse proxy.
- **Course materials.** Skilling-session titles and course details follow the course handout for 24ALT3303; all code, documentation, artwork and tests in this repository are original work by the maintainer unless stated otherwise.

---

## 🙏 Acknowledgements

- Built with [Python](https://www.python.org/) and [Flask](https://flask.palletsprojects.com/) (BSD-3-Clause).
- Fonts: [Bricolage Grotesque](https://github.com/ateliertriay/bricolage), [DM Sans](https://github.com/googlefonts/dm-fonts) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), licensed under the SIL Open Font License 1.1 (licence texts in [`exp1/static/fonts/licenses/`](exp1/static/fonts/licenses/)).
- Animations, architecture diagram, demo GIF and screenshots are generated from the real project for this repository.
- Code of Conduct adapted from the [Contributor Covenant](https://www.contributor-covenant.org/), version 2.1.

---

<div align="center">

**If this repository helped your learning, consider giving it a ⭐ — it helps other students find it.**

Built with Python, Flask, 48 tests and a lot of explicit `if / elif` — because explainable beats magical.

</div>

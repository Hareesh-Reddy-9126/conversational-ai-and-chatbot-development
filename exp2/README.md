<div align="center">

<img src="docs/assets/banner.svg" alt="CampusMate v2 — animated 3D illustration: keyword pills flow through a priority-sorted intent index, whole-word regex matching, first match wins, reply with trace" width="100%" />

# CampusMate v2 — Keyword-Matching Chatbot

**Skill 02 - Create a Chatbot Using Keyword Matching** · Course `24ALT3303` · `v2.0.0`

Ask. **Match.** Reply. — a college helpdesk chatbot built with a **data-driven keyword index** instead of hardcoded `if / elif` chains.

[![CI](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask 3](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Tests](https://img.shields.io/badge/tests-55%20passing-brightgreen)](tests/)
[![Intents](https://img.shields.io/badge/intents-15%20keyword%20mappings%20%2B%20fallback-FFD43B?labelColor=11152A)](#-the-intent-index)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-Ruff-261230?logo=ruff&logoColor=white)](pyproject.toml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-35D0A5.svg)](../CONTRIBUTING.md)

[Demo](#-see-it-in-action) · [Overview](#-what-is-campusmate-v2) · [Architecture](#-architecture) · [Intent Index](#-the-intent-index) · [API](#-json-api-reference) · [CLI](#-command-line-interface) · [Run locally](#-run-it-locally) · [Tests](#-tests-and-quality) · [Docs](#-documentation) · [Course repo](../README.md)

</div>

---

## 🎬 See it in action

<img src="docs/assets/demo.gif" alt="14-second recording of the CampusMate v2 web app: fee structure reply with fees intent, 'What is the HOSTEL fee?!' hitting hostel intent, 'coffee' reaching the fallback, opening the intent index tab, and clicking Placements" width="100%" />

<p align="center"><sub><b>Live recording</b> (960×540 · 10 fps · ~14 s) — fee structure → "What is the HOSTEL fee?!" → "coffee" → Intent Index tab → click Placements.<br/>Every frame was captured from the real Flask app — no mock-ups, no post-editing of replies.</sub></p>

### Screenshots

| Home — three-column workspace | Live trace after a fee question |
|:---:|:---:|
| <img src="screenshots/01-home.png" alt="CampusMate v2 home screen: intro column with pipeline, central chat with suggestion chips, rule inspector on the right" width="100%" /> | <img src="screenshots/02-live-trace.png" alt="CampusMate v2 after asking about fees: reply bubble with fees intent pill and live trace showing normalized input, matched keyword 'fee', intents checked, latency and confidence" width="100%" /> |
| **Intent Index — 16 clickable intents** | **Fallback, honestly labelled** |
| <img src="screenshots/03-intents.png" alt="Intent Index tab listing all 16 intents with their IDs, names, descriptions, keywords and priority" width="100%" /> | <img src="screenshots/04-fallback.png" alt="Typing 'coffee' shows the fallback reply, explaining that no keyword matched and suggesting valid topics" width="100%" /> |
| **Mobile — 390 × 844** | **Full mobile conversation** |
| <img src="screenshots/05-mobile.png" alt="CampusMate v2 on a 390 pixel wide phone screen: stacked layout with intro, chat card and input" width="100%" /> | <img src="screenshots/06-mobile-full.png" alt="Full-page mobile screenshot showing the conversation and the inspector stacked vertically" width="100%" /> |

---

## 🤖 What is CampusMate v2?

**CampusMate v2** is a keyword-matching college helpdesk chatbot for a fictional campus (*CampusMate Institute*). It answers questions about **15 campus topics** — scholarships, hostel, transport, library, placements, events, fees, contact, admissions, courses, results, exams, office hours, and small talk (greeting, thanks, goodbye, help) — and falls back gracefully for anything else.

It evolves Skill 01's explicit `if / elif` chain into a **data-driven keyword index**:

| Skill 01 (Rule-Based) | Skill 02 (Keyword Matching) |
|---|---|
| Hardcoded `if / elif / else` chain in `match_rule()` | Intents loaded from **`rules.json`** — editable without touching code |
| One function per rule | Each intent: keywords, response, suggestions, priority, confidence |
| Priority = source code order | Priority = explicit numeric field (higher = checked first) |
| Adding a topic = new `elif` + tests | Adding a topic = new JSON object + tests |
| Whole-word regex per rule | Cached whole-word regex per keyword (shared) |
| Trace: rule ID, matched keyword, checked count | Trace: intent ID, matched keyword, intents checked, latency, confidence, why |

The **same normalization pipeline** (NFKC, lowercase, punctuation→space, whitespace collapse) and **same whole-word regex boundaries** prevent false positives (`fee` ↛ `coffee`). The engine is still **deterministic**, **stdlib-only**, and **fully explainable** — every reply carries an intent pill and a live trace showing the matched keyword, intents checked, confidence, and a plain-English `why`.

### Highlights

- 🎯 **15 intents + safe fallback** — each intent has keywords, response, suggestions, priority, confidence
- 📂 **External `rules.json`** — add/modify topics without touching Python code
- 🔍 **Live trace inspector** — raw input, normalized text, matched intent & keyword, intents checked, latency, confidence, plain-English `why`
- 📋 **Clickable Intent Index** — browse all 16 intents, see keywords, priority, confidence, tap to send sample
- 💬 **Polished chat UI** — suggestion chips, typing indicator, intent pills, session stats, clear chat, inline error with retry, responsive from 1440 px desktops to 390 px phones
- ♿ **Accessible by construction** — semantic landmarks, ARIA tabs with arrow-key support, focus-visible outlines, `aria-live` conversation log, reduced-motion support, self-hosted fonts
- 🛡️ **Safe rendering** — every dynamic value written with `textContent`; HTML in a message shown as text, never executed
- ✅ **48 automated tests**, Ruff lint, and CI on Python 3.10–3.13

### Why this is genuinely keyword-matching (not ML)

| Keyword-matching — what CampusMate v2 does | Not used |
|---|---|
| Keywords stored in JSON, loaded at startup | No machine-learning models |
| Whole-word regex with cached patterns | No NLP libraries (no NLTK, spaCy, scikit-learn, transformers) |
| Deterministic priority order (numeric field) | No LLM or external AI APIs, no API keys |
| Same input → same intent, same reply, every time | No embeddings, vector stores or training data |
| Explainable trace for every match | No probabilistic scoring, no hidden layers |

The only third-party runtime dependency is **Flask**, used purely to serve the UI and JSON API. The keyword engine (`chatbot.py`) imports only the Python standard library.

---

## 🏗️ Architecture

<img src="docs/assets/architecture.svg" alt="Animated architecture diagram: the browser sends POST /api/chat to the Flask API, which calls get_response in the keyword engine; normalize → keyword index (priority-sorted) → first match wins or fallback → JSON response returns reply, intent, trace and suggestions to the UI" width="100%" />

**How a reply is decided**

1. **Browser UI** (`static/app.js`) sends `POST /api/chat` with `{"message": "..."}`. No reply logic lives in the front end.
2. **Flask API** (`app.py`) validates the JSON body — an object with a non-empty string `message` of at most 500 characters — and calls `get_response(message)`.
3. **Keyword engine** (`chatbot.py`):
   - `normalize(text)` → NFKC, lowercase, punctuation→space, collapse whitespace, strip
   - Iterate intents sorted by `priority` (desc), then `id` (asc)
   - For each intent, test its keywords in order using cached whole-word regex
   - First keyword hit → return that intent's response + trace
   - No hits → fallback response
4. **JSON response** returns `reply`, `intent` (id, name, matchedOn, checked, totalIntents, priority, confidence), `trace` (raw, normalized, latencyMs, why, confidence), `suggestions`, `isFallback`.
5. **UI** renders bubble with intent pill, updates live trace panel, shows suggestion chips.

---

## 📋 The Intent Index

All 15 intents + fallback, in priority order (highest first). Each intent defines keywords tested in order; first match wins.

| Priority | Intent | Keywords (sample) | Confidence |
|---|---|---|---|
| 70 | **Hostel** | hostel, accommodation, room, mess, wifi, curfew | 0.90 |
| 60 | **Fees & Payment** | fee, fees, tuition, payment, installment, refund, scholarship | 0.90 |
| 60 | **Transport** | transport, bus, route, timing, pickup, bus fee, shuttle | 0.90 |
| 55 | **Results** | result, grade, cgpa, transcript, revaluation, marksheet | 0.90 |
| 50 | **Admissions** | admission, apply, eligibility, cutoff, counseling, documents | 0.90 |
| 50 | **Courses & Departments** | course, program, department, branch, btech, mba, phd | 0.90 |
| 50 | **Library** | library, book, journal, ebook, borrow, renew, database, ieee | 0.90 |
| 50 | **Placements** | placement, job, company, package, ctc, internship, tpo | 0.90 |
| 50 | **Exams & Timetable** | exam, test, midterm, timetable, hall ticket, grading, supply | 0.90 |
| 45 | **Scholarships** | scholarship, financial aid, grant, merit, ews, obc, minority | 0.85 |
| 45 | **Office Hours** | office hour, timing, available, meet, faculty, registrar, dean | 0.85 |
| 40 | **Events & Clubs** | event, fest, club, hackathon, workshop, cultural, technical | 0.85 |
| 40 | **Contact & Location** | contact, address, location, phone, email, map, metro, airport | 0.85 |
| 10 | **Greeting** | hello, hi, hey, good morning, good afternoon, greetings | 0.95 |
| 10 | **Goodbye** | bye, goodbye, see you, farewell, exit, quit, later | 0.95 |
| 10 | **Thanks** | thanks, thank you, thx, ty, appreciate | 0.95 |
| 5 | **Help & Menu** | help, menu, what can you do, topics, commands, options | 0.90 |
| — | **Fallback** | *(no keywords)* | 0.00 |

**Priority conflicts resolved by design:**
- `hostel fee` → **Hostel** (priority 70) before **Fees** (60)
- `exam results` → **Results** (55) before **Exams** (50)
- `hi, what is the fee?` → **Fees** (60) before **Greeting** (10)
- `admission process` → **Admissions** (50) before **Help** (5)

---

## 🔌 JSON API Reference

All endpoints return JSON. Errors are JSON with `{ "error": "..." }`.

### `GET /`
Returns the HTML showcase page.

### `GET /api/health`
```json
{
  "status": "ok",
  "version": "2.0.0",
  "engine": "keyword-matching",
  "totalIntents": 15,
  "activeIntents": 15,
  "rulesFile": "rules.json"
}
```

### `GET /api/intents`
Returns intent metadata (no responses) for the Intent Index tab.
```json
{
  "intents": [
    {
      "id": "hostel",
      "name": "Hostel",
      "description": "On-campus accommodation...",
      "keywords": ["hostel", "accommodation", "room", "mess", "wifi", ...],
      "priority": 70,
      "confidence": 0.9,
      "suggestions": ["Hostel fee details", "Room types", "Mess menu", "Hostel rules"]
    },
    ...
  ],
  "total": 16,
  "totalActive": 15
}
```

### `POST /api/chat`
**Request:** `Content-Type: application/json`
```json
{ "message": "What is the hostel fee?!" }
```
**Validation:**
- `message` must be a non-empty string (after trim)
- Max 500 characters

**Success (200):**
```json
{
  "reply": "🏠 **Hostel Facilities at CampusMate Institute...**",
  "intent": {
    "id": "hostel",
    "name": "Hostel",
    "type": "keyword",
    "matchedOn": "hostel",
    "checked": 3,
    "totalIntents": 15,
    "priority": 70,
    "confidence": 0.9
  },
  "trace": {
    "rawInput": "What is the HOSTEL fee?!",
    "normalizedInput": "what is the hostel fee",
    "latencyMs": 0.087,
    "why": "The normalized input contains the whole-word keyword \"hostel\". Intents are checked in priority order (highest first), so \"Hostel\" matched before any lower-priority intent.",
    "confidence": 0.9
  },
  "suggestions": ["Hostel fee details", "Room types", "Mess menu", "Hostel rules"],
  "isFallback": false
}
```

**Fallback (200, `isFallback: true`):**
```json
{
  "reply": "I don't have a rule for that yet...",
  "intent": null,
  "trace": {
    "rawInput": "coffee",
    "normalizedInput": "coffee",
    "latencyMs": 0.042,
    "why": "No keyword matched after checking 15 intents. Fallback is returned with is_fallback=true.",
    "confidence": 0.0
  },
  "suggestions": ["Admission process", "Fee structure", "Hostel facilities", "Placement stats", "What can you do?"],
  "isFallback": true
}
```

**Errors:**
- `400` — invalid JSON, missing/empty `message`, non-string, >500 chars
- `404` — unknown route
- `405` — wrong method

---

## ⌨️ Command-Line Interface

The engine runs with **zero packages** (stdlib only):

```bash
# Scripted demo (8 messages with intent, keyword, checked, latency, confidence)
python chatbot.py --demo

# Print all 15 intents + fallback with keywords, priority, confidence
python chatbot.py --rules

# Single message as JSON
python chatbot.py --json "What is the fee?"

# Interactive chat
python chatbot.py

# Version
python chatbot.py --version
```

**Demo output sample:**
```text
You > What is the hostel fee?!

CampusMate  [hostel · Hostel]
  🏠 **Hostel Facilities at CampusMate Institute...**
  └─ keyword "hostel" · checked 3/15 · 0.087 ms · conf=0.90
  Try: Hostel fee details | Room types | Mess menu | Hostel rules
```

---

## 🏃 Run it locally

### Prerequisites
- Python **3.10+** (developed on 3.12; CI tests 3.10, 3.11, 3.12, 3.13)
- No system packages needed

### Option 1: One-command launchers
```bash
# Windows
run.bat

# macOS / Linux / Git Bash / WSL
./run.sh
```
Both create `.venv/`, install Flask, and start `http://127.0.0.1:5000`.

### Option 2: Manual (recommended for development)
```bash
cd exp2
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py               # → http://127.0.0.1:5000
```

### Option 3: Make shortcuts
```bash
make install   # create venv + install Flask
make run       # start web showcase
make demo      # CLI demo (no Flask)
make cli       # interactive CLI
make intents   # print all intents
make test      # run all 48 tests
make lint      # Ruff
make check     # lint + test (CI equivalent)
```

### Option 4: CLI only (no Flask, no venv)
```bash
python chatbot.py --demo
python chatbot.py --rules
python chatbot.py "What is the fee?"
```

---

## 🧪 Tests and quality

```bash
# Lint
ruff check .

# Unit + API tests (48 total)
python -X utf8 -m unittest discover -s tests -v
```

### Test breakdown
| Suite | Tests | Coverage |
|---|---|---|
| `NormalizationTests` | 6 | NFKC, lowercase, punctuation, whitespace, empty, non-string |
| `KeywordBoundaryTests` | 10 | `fee`↛`coffee`, `bus`↛`business`, `hi`↛`this`, `mark`↛`market`, phrases, case, unicode |
| `IntentMatchingTests` | 12 | All 15 intents, priority conflicts, fallback, empty |
| `TraceTests` | 6 | All trace fields, why text, intents_checked, confidence, latency |
| `ResponseStructureTests` | 5 | Reply, suggestions validity, fallback suggestions, intent info |
| `DeterminismTests` | 3 | Same input → same reply/intent/keyword/checked |
| `MetadataIntegrityTests` | 5 | Required fields, no duplicate IDs, priority ordering, fallback, JSON load |
| `CLITests` | 6 | `--version`, `--rules`, `--demo`, `--json`, single message |
| `DefaultRulesTests` | 2 | Embedded fallback structure |
| **Total** | **55** | |

> **Note:** Exp2 has 55 tests (7 more than exp1) because the data-driven engine has more metadata surface (priority, confidence, JSON loading, CLI JSON output) to verify.

### CI (GitHub Actions)
Same workflow as exp1 (`.github/workflows/ci.yml` at repo root):
- **Lint & test matrix** on Python **3.10, 3.11, 3.12, 3.13** — `ruff check .` and all 55 tests inside `exp2/`
- **Live server smoke test** — boots `python app.py`, then checks `/api/health`, `/api/intents`, `/api/chat` (fee → `fees`, hostel fee → `hostel`, coffee → fallback, empty → 400) and `/` over real HTTP
- **Dependabot** checks `pip` in `exp2/` and GitHub Actions weekly

---

## 📚 Documentation

| File | Purpose |
|---|---|
| `docs/EXPERIMENT_RECORD.md` | Aim, design, pseudo-code, observations, result, viva Q&A |
| `docs/SHOWCASE_GUIDE.md` | 3-minute live demo script + viva question bank |
| `docs/Skill2_CampusMate_Showcase.pptx` | Presentation deck for classroom demo |
| `docs/assets/banner.svg` | Animated 3D README banner (keyword pills → priority index) |
| `docs/assets/architecture.svg` | Animated architecture diagram |
| `docs/assets/demo.gif` | 14-second live recording |
| `screenshots/01–06*.png` | Desktop & mobile screenshots |

---

## 🧩 Extend it

Want to add a new campus topic? Three small steps:

1. **Add the intent** to `rules.json` with the next priority tier, keywords, response, suggestions, confidence.
2. **Add tests** in `tests/test_chatbot.py` — a match, a boundary that must not match, priority against neighbours — and update any count assertions.
3. **Run** `ruff check .` and `python -X utf8 -m unittest discover -s tests -v`.

The Intent Index tab updates automatically because it loads intents from `GET /api/intents`.

---

## 📁 Project structure

```
exp2/
├── chatbot.py                 # Keyword engine: normalize, keyword index, get_response, CLI
├── rules.json                 # Intent data: keywords, responses, priority, confidence
├── app.py                     # Flask API: /, /api/health, /api/intents, /api/chat
├── requirements.txt           # Flask>=3.1.3,<4  (runtime)
├── requirements-dev.txt       # + ruff==0.17.8  (dev / CI)
├── pyproject.toml             # Ruff configuration
├── run.bat · run.sh · Makefile# One-command launchers and shortcuts
├── templates/
│   └── index.html             # Showcase HTML
├── static/
│   ├── app.js                 # Frontend logic (vanilla ES5, accessible)
│   ├── styles.css             # Bricolage Grotesque + DM Sans + JetBrains Mono, OFL fonts
│   ├── favicon.svg
│   └── fonts/                 # Self-hosted webfonts + license texts
├── tests/
│   ├── test_chatbot.py        # 39 engine/CLI tests
│   └── test_app.py            # 16 Flask API tests
├── docs/
│   ├── EXPERIMENT_RECORD.md
│   ├── SHOWCASE_GUIDE.md
│   ├── Skill2_CampusMate_Showcase.pptx
│   └── assets/
│       ├── banner.svg         # Animated 3D keyword pipeline
│       ├── architecture.svg   # Animated flow diagram
│       └── demo.gif           # 14s live recording
├── screenshots/
│   ├── 01-home.png
│   ├── 02-live-trace.png
│   ├── 03-intents.png
│   ├── 04-fallback.png
│   ├── 05-mobile.png
│   └── 06-mobile-full.png
└── README.md                  # ← you are here
```

---

## 🎓 Course context

| Course | Conversational AI and Chatbot Development (24ALT3303) |
|---|---|
| University | K L Deemed to be University |
| Program | B.Tech CSE · 3-0-0-2 · 3.5 credits |
| Semester | 2026–2027 Even |
| Skill | 02 — Create a Chatbot Using Keyword Matching |
| Previous | [Skill 01 · CampusMate v1](../exp1/README.md) (explicit `if / elif` rules) |
| Next | Skill 03 — Text Preprocessing |

**Handout mapping:** This experiment corresponds to Skilling Session 2 in the course handout (pp. 32–39).

---

## 📄 License & attribution

**MIT License** — see [`../LICENSE`](../LICENSE).

Campus data is **fictional sample data** for classroom demonstration.

Fonts: Bricolage Grotesque (OFL 1.1), DM Sans (OFL 1.1), JetBrains Mono (OFL 1.1) — license texts in `static/fonts/licenses/`.

All code, documentation, artwork and tests are original work by the maintainer unless stated otherwise.

---

## 🤝 Contributing

See [`../CONTRIBUTING.md`](../CONTRIBUTING.md). New experiments follow the same quality bar:
- Runnable code, automated tests, Ruff-clean
- Showcase README with animated 3D banner, live demo GIF, architecture diagram
- Experiment record, showcase guide, presentation deck
- Screenshots (desktop + mobile)
- CI passing on Python 3.10–3.13

---

<div align="center">
<sub>Built for <strong>Conversational AI and Chatbot Development (24ALT3303)</strong> · Skill 02 · 2026–2027 Even Semester</sub>
</div>
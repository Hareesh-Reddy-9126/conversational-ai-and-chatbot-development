<div align="center">

<img src="docs/assets/banner.svg" alt="CampusMate — animated 3D illustration: keyword pills flow through a four-layer rule stack — normalize, check 17 rules, match, reply with trace" width="100%" />

# CampusMate · Rule-Based College Helpdesk Chatbot

**Skill 01 — Build a Rule-Based Chatbot Using Python** · Course `24ALT3303` · `v1.0.0`

Ask. **Match.** Reply. — a college helpdesk chatbot built with nothing but explicit Python `if / elif` rules.

[![CI](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask 3](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Tests](https://img.shields.io/badge/tests-48%20passing-brightgreen)](tests/)
[![Rule engine](https://img.shields.io/badge/rule%20engine-17%20if%2Fel%20rules%20%2B%20R99-FFD43B?labelColor=11152A)](#-the-rulebook)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-Ruff-261230?logo=ruff&logoColor=white)](pyproject.toml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-35D0A5.svg)](../CONTRIBUTING.md)

[Demo](#-see-it-in-action) · [Overview](#-what-is-campusmate) · [Architecture](#-architecture) · [Rulebook](#-the-rulebook) · [API](#-json-api-reference) · [CLI](#-command-line-interface) · [Run locally](#-run-it-locally) · [Tests](#-tests-and-quality) · [Docs](#-documentation) · [Course repo](../README.md)

</div>

---

## 🎬 See it in action

<img src="docs/assets/demo.gif" alt="14-second recording of the CampusMate web app: fee structure reply with R07, 'What is the HOSTEL fee?!' hitting R02, 'coffee' reaching the R99 fallback, opening the rulebook tab, and clicking R05 Placements" width="100%" />

<p align="center"><sub><b>Live recording</b> (960×540 · 10 fps · ~14 s) — fee structure → “What is the HOSTEL fee?!” → “coffee” → Rulebook tab → click R05 Placements.<br/>Every frame was captured from the real Flask app — no mock-ups, no post-editing of replies.</sub></p>

### Screenshots

| Home — three-column workspace | Live trace after a fee question |
|:---:|:---:|
| <img src="screenshots/01-home.png" alt="CampusMate home screen: intro column with pipeline, central chat with suggestion chips, rule inspector on the right" width="100%" /> | <img src="screenshots/02-live-trace.png" alt="CampusMate after asking about fees: reply bubble with R07 pill and live trace showing normalized input, matched keyword 'fee' and 7 of 17 rules checked" width="100%" /> |
| **Rulebook — 18 clickable rules** | **Fallback, honestly labelled** |
| <img src="screenshots/03-rulebook.png" alt="Rulebook tab listing all 18 rules with their IDs, names, descriptions and trigger chips" width="100%" /> | <img src="screenshots/04-fallback.png" alt="Typing 'coffee' shows the R99 Fallback reply, explaining that no rule matched and suggesting valid topics" width="100%" /> |
| **Mobile — 390 × 844** | **Full mobile conversation** |
| <img src="screenshots/05-mobile.png" alt="CampusMate on a 390 pixel wide phone screen: stacked layout with intro, chat card and input" width="100%" /> | <img src="screenshots/06-mobile-full.png" alt="Full-page mobile screenshot showing the conversation and the inspector stacked vertically" width="100%" /> |

---

## 🧠 What is CampusMate?

**CampusMate** is a rule-based college helpdesk chatbot for a fictional campus (*CampusMate Institute*). It answers questions about 17 topics — scholarships, hostel, transport, library, placements, events & clubs, fees, contact & location, admissions, courses, results, exams, office hours, thanks, help, greetings and goodbyes — and falls back gracefully for anything else.

It is deliberately built with **explicit Python `if / elif` logic** (the syllabus topic of Skill 01) and wrapped in a polished Flask showcase so the matching is *visible*: each bot message carries a rule pill, and the **rule inspector** shows exactly how the reply was chosen. The same engine runs in the terminal with zero third-party packages.

### Highlights

- 🧠 **17 topic rules + safe fallback** — every rule has an ID, name, description, triggers, sample prompt, reply and follow-up suggestions.
- 🔍 **Live trace inspector** — raw input, normalized text, matched rule and keyword, rules checked, latency and a plain-English `why`.
- 📖 **Clickable rulebook** — browse all 18 rules in the UI and tap any one to send its sample question.
- 💬 **Polished chat UI** — suggestion chips, typing indicator, rule pills, session stats, clear chat, inline error with retry, responsive from 1440 px desktops to 390 px phones.
- ♿ **Accessible by construction** — semantic landmarks, ARIA tabs with arrow-key support, focus-visible outlines, `aria-live` conversation log, reduced-motion support, self-hosted fonts.
- 🛡️ **Safe rendering** — every dynamic value is written with `textContent`; HTML in a message is shown as text, never executed.
- ✅ **48 automated tests**, Ruff lint, 126-check browser QA, and CI on Python 3.10–3.13.

### Why this is genuinely rule-based

| Rule-based — what CampusMate does | Not used |
|---|---|
| Explicit `if / elif / else` chain in `match_rule()` | No machine-learning models |
| Hand-written trigger lists per topic | No NLP libraries (no NLTK, spaCy, scikit-learn, transformers) |
| Deterministic normalization + whole-word regex | No LLM or external AI APIs, no API keys |
| Same input → same rule and same reply, every time | No embeddings, vector stores or training data |

The only third-party runtime dependency is **Flask**, used purely to serve the UI and JSON API. The rule engine (`chatbot.py`) imports only the Python standard library.

---

## 🏗 Architecture

<img src="docs/assets/architecture.svg" alt="Animated architecture diagram: the browser sends POST /api/chat to the Flask API, which calls get_response in the rule engine; normalize, if/elif over 17 rules, first match wins or R99 fallback, then a JSON response returns reply, rule, trace and suggestions to the UI" width="100%" />

**How a reply is decided**

1. **Browser UI** (`static/app.js`) sends `POST /api/chat` with `{"message": "..."}`. No reply logic lives in the front end.
2. **Flask API** (`app.py`) validates the JSON body — an object with a non-empty string `message` of at most 500 characters — and calls `get_response(message)`.
3. **Rule engine** (`chatbot.py`):
   - `normalize()` applies Unicode NFKC, lowercases, replaces punctuation and collapses whitespace: `"What is the HOSTEL fee?!"` → `"what is the hostel fee"`.
   - `match_rule()` walks `R01` → `R17` with an explicit `if / elif` chain. Each rule calls `find_keyword()`, which tests whole-word / whole-phrase regexes in trigger order.
   - **The first match wins.** If nothing matches, the chain's `else` selects `R99 Fallback`.
4. **Response model** (`BotResponse.to_dict()`) returns `reply`, `rule`, `trace`, `suggestions` and `isFallback` as JSON.
5. **UI** renders the reply as text, a rule pill (e.g. `R07 · Fees & Payment`), suggestion chips and the trace in the inspector — all via `textContent`.

```text
Browser  (templates/index.html · static/app.js · static/styles.css)
   │   POST /api/chat   {"message": "What is the HOSTEL fee?!"}
   ▼
Flask API  (app.py)  ──  validate JSON · non-empty · ≤ 500 chars · JSON errors (400 / 404 / 405)
   │   get_response(message)
   ▼
Rule engine  (chatbot.py)  ──  normalize() → match_rule() [if / elif × 17] → R01…R16 | R17 | R99
   │   BotResponse(reply, rule, trace, suggestions, isFallback)
   ▼
JSON response  ──►  reply bubble · rule pill · live trace · suggestion chips
```

### Project structure

```text
exp1/
├── app.py                      # Flask app factory, 4 routes, JSON error handlers
├── chatbot.py                  # Rule engine: RULES, normalize, find_keyword, match_rule, get_response, CLI
├── templates/
│   └── index.html              # Single-page showcase: intro, chat workspace, rule inspector
├── static/
│   ├── styles.css              # Design tokens; 3-column → 2-column → 1-column responsive layout
│   ├── app.js                  # Chat state, fetch, safe rendering, tabs, trace, rulebook
│   ├── favicon.svg
│   └── fonts/                  # Self-hosted Bricolage Grotesque, DM Sans, JetBrains Mono (+ OFL licences)
├── tests/
│   ├── test_chatbot.py         # 31 engine + CLI tests
│   └── test_app.py             # 17 Flask API tests
├── docs/
│   ├── assets/                 # banner.svg · architecture.svg · demo.gif
│   ├── EXPERIMENT_RECORD.md    # Aim, design, observations, result, viva Q&A
│   ├── SHOWCASE_GUIDE.md       # 3-minute live demo script + viva question bank
│   └── Skill1_CampusMate_Showcase.pptx
├── screenshots/                # 01-home.png … 06-mobile-full.png
├── requirements.txt            # Flask>=3.1.3,<4  (runtime)
├── requirements-dev.txt        # + ruff==0.17.8  (dev / CI)
├── pyproject.toml              # Ruff configuration
├── run.bat · run.sh · Makefile # One-command launchers and shortcuts
└── README.md                   # ← you are here
```

### Under the hood

The core of the project is small enough to read in one sitting. From [`chatbot.py`](chatbot.py):

```python
_PUNCTUATION_RE = re.compile(r"[^\w\s]", flags=re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")

def normalize(text: str) -> str:
    """Lowercase text, remove punctuation, and collapse extra spaces."""
    if not isinstance(text, str):
        return ""
    cleaned = unicodedata.normalize("NFKC", text).lower()
    cleaned = _PUNCTUATION_RE.sub(" ", cleaned)
    return _WHITESPACE_RE.sub(" ", cleaned).strip()

@cache
def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    # (?<!\w) and (?!\w) are whole-word boundaries. They stop "fee" from
    # matching inside "coffee", and "bus" from matching inside "business".
    return re.compile(rf"(?<!\w){re.escape(keyword)}(?!\w)")

def match_rule(normalized: str) -> tuple[str, str | None]:
    """Pick one rule with an explicit if / elif / else chain. First match wins."""
    if (hit := find_keyword(normalized, RULES["R01"].triggers)) is not None:
        rule_id, matched_on = "R01", hit
    elif (hit := find_keyword(normalized, RULES["R02"].triggers)) is not None:
        rule_id, matched_on = "R02", hit
    # ... R03 through R16 — one explicit elif per rule ...
    elif (hit := find_keyword(normalized, RULES["R17"].triggers)) is not None:
        rule_id, matched_on = "R17", hit
    else:
        rule_id, matched_on = FALLBACK_RULE_ID, None
    return rule_id, matched_on
```

Every rule is declared once in the ordered `RULES` dictionary with its reply and four follow-up suggestions:

```python
"R07": _rule(
    "R07",
    "Fees & Payment",
    "Program-wise tuition and instalment options.",
    (
        "fee", "fees", "tuition", "cost", "payment", "pay", "instalment",
        "instalments", "installment", "installments", "fee structure",
        "how much", "fee payment",
    ),
    "What is the fee structure for CSE?",
    """
Annual tuition (sample data):
• B.Tech CSE / CSE (AI & ML) — ₹1,20,000
• B.Tech ECE / EEE / Mechanical — ₹95,000
• M.Tech / MBA — ₹80,000

Pay in two instalments. Scholarships and education loans are available.
""",
    ("Get scholarships", "Hostel fee details", "Admission process", "Contact details"),
),
```

---

## 📖 The rulebook

Rules are checked **top to bottom** and the **first match wins**. `R01`–`R17` are keyword rules; `R99` is the `else` branch.

| # | ID | Topic | Example triggers | Sample question |
|:--:|:--:|---|---|---|
| 1 | `R01` | Scholarships | scholarship, scholarships, concession, financial aid, merit scholarship | What scholarships are available? |
| 2 | `R02` | Hostel | hostel, hostels, accommodation, dorm, mess, warden | Tell me about the hostel facilities. |
| 3 | `R03` | Transport | bus, buses, transport, shuttle, bus pass | What bus routes are available? |
| 4 | `R04` | Library | library, librarian, book, books, borrow, journals | What are the library timings? |
| 5 | `R05` | Placements | placement, placements, job, internship, company, package | How are the placement records? |
| 6 | `R06` | Events & Clubs | event, events, fest, club, clubs, sports | What events and clubs are there on campus? |
| 7 | `R07` | Fees & Payment | fee, fees, tuition, cost, payment, installment, fee structure | What is the fee structure for CSE? |
| 8 | `R08` | Contact & Location | contact, phone, email, address, located, how to reach | Where is the campus located? |
| 9 | `R09` | Admissions | admission, admissions, apply, eligibility, documents | What is the admission process? |
| 10 | `R10` | Courses & Departments | course, courses, branch, department, program, btech, cse, ece | Which courses are offered? |
| 11 | `R11` | Results | result, results, marks, grade, cgpa, transcript, revaluation | When are the results announced? |
| 12 | `R12` | Exams & Timetable | exam, exams, timetable, schedule, midterm, hall ticket | When is the exam timetable released? |
| 13 | `R13` | Office Hours | office hours, working hours, hours, timings, open, holiday | What are the office hours? |
| 14 | `R14` | Thanks | thank you, thanks, thx, appreciate it, helpful | Thanks, that was helpful! |
| 15 | `R15` | Help & Menu | help, menu, options, what can you do, topics | What can you do? |
| 16 | `R16` | Greeting | hi, hello, hey, good morning, namaste | Hello! |
| 17 | `R17` | Goodbye | bye, goodbye, see you, exit, quit | Goodbye! |
| — | `R99` | **Fallback** (`else`) | — *(no whole-word trigger matched)* | Who won the football match yesterday? |

> The table shows representative triggers. The complete trigger list for every rule is in [`chatbot.py`](chatbot.py), in the **Rulebook** tab of the app, and from `GET /api/rules`. Replies use **fictional sample campus data** and are not included in `/api/rules`.

### Priority in practice

| You type | Rule that fires | Why |
|---|---|---|
| `What is the fee for CSE?` | `R07` Fees & Payment | `fee` is a whole-word match for `R07`; 7 rules checked |
| `What is the HOSTEL fee?!` | `R02` Hostel | `R02` is checked before `R07` — hostel-fee questions stay with the hostel rule |
| `bus fee` / `library fine` | `R03` Transport / `R04` Library | Topic rules above `R07` win when they match |
| `exam fee` / `admission fee` / `course fee` | `R07` Fees & Payment | `R07` sits above `R09`, `R10` and `R12`, so fee questions are not “stolen” |
| `exam results` / `internal marks` | `R11` Results | `R11` is checked before `R12` Exams |
| `hi, what is the fee?` | `R07` Fees & Payment | Campus topics outrank small talk; `R16` Greeting is checked later |
| `thanks for the help` | `R14` Thanks | `R14` is checked before `R15` Help and `R16` Greeting |
| `how do I apply for a bus pass?` | `R03` Transport | `R03` (`bus`) is checked before `R09` (`apply`) |
| `coffee` | `R99` Fallback | `fee` inside `coffee` is not a whole word — no rule matches, 17 rules checked |
| `???` *(becomes empty)* | `R99` Fallback | Nothing left to match, so CampusMate asks for a question instead of guessing |

Each of these behaviours is locked in by a unit test (see [`tests/test_chatbot.py`](tests/test_chatbot.py)).

---

## 🔌 JSON API reference

Base URL for local development: `http://127.0.0.1:5000`

| Method | Endpoint | Purpose | Success | Errors |
|---|---|---|---|---|
| `GET` | `/` | Web showcase (HTML) | `200 text/html` | — |
| `GET` | `/api/health` | Liveness, engine version, rule counts | `200` JSON | — |
| `GET` | `/api/rules` | Rulebook metadata for all 18 rules (no replies) | `200` JSON | — |
| `POST` | `/api/chat` | Reply, rule, trace and suggestions for one message | `200` JSON | `400` invalid body / empty / too long |
| — | unknown route | JSON 404 | — | `404 {"error": "Not found."}` |
| — | wrong method | JSON 405 | — | `405 {"error": "Method not allowed."}` |

### `GET /api/health`

```json
{
  "activeRules": 17,
  "engine": "rule-based",
  "status": "ok",
  "totalRules": 18,
  "version": "1.0.0"
}
```

### `GET /api/rules`

Returns `disclaimer`, `total` (18), `totalActive` (17), `version`, and `rules` — ordered `R01` … `R17`, `R99`. Each rule has `id`, `name`, `description`, `triggers`, `samplePrompt` and `isFallback`:

```json
{
  "disclaimer": "Campus details are sample data for classroom demonstration.",
  "total": 18,
  "totalActive": 17,
  "version": "1.0.0",
  "rules": [
    {
      "id": "R01",
      "name": "Scholarships",
      "description": "Merit, need-based, and special-category scholarship details.",
      "triggers": ["scholarship", "scholarships", "concession", "financial aid", "freeship", "merit scholarship", "scholarship cell"],
      "samplePrompt": "What scholarships are available?",
      "isFallback": false
    }
  ]
}
```

### `POST /api/chat`

Request body: `{"message": "What is the fee for CSE?"}`

**Matched rule — `R07`** (actual response; `latencyMs` varies per call):

```json
{
  "reply": "Annual tuition (sample data):\n• B.Tech CSE / CSE (AI & ML) — ₹1,20,000\n• B.Tech ECE / EEE / Mechanical — ₹95,000\n• M.Tech / MBA — ₹80,000\n\nPay in two instalments. Scholarships and education loans are available.",
  "rule": {
    "id": "R07",
    "name": "Fees & Payment",
    "type": "keyword",
    "matchedOn": "fee",
    "checked": 7,
    "totalRules": 17
  },
  "trace": {
    "rawInput": "What is the fee for CSE?",
    "normalizedInput": "what is the fee for cse",
    "latencyMs": 0.112,
    "why": "The normalized input contains the whole-word keyword \"fee\". Rules are checked top to bottom, so Fees & Payment fires before any later rule is checked."
  },
  "suggestions": ["Get scholarships", "Hostel fee details", "Admission process", "Contact details"],
  "isFallback": false
}
```

**Fallback — `R99`** (request: `{"message": "coffee"}`; this capture was the first call in a fresh process, which pays the one-time regex compilation cost — warm calls are typically a fraction of a millisecond):

```json
{
  "reply": "I don't have a rule for that yet. 🤔\nI'm rule-based, so I only answer topics I have been explicitly taught. Try one of the suggestions below or type \"help\" to see all 17 topics.",
  "rule": {
    "id": "R99",
    "name": "Fallback",
    "type": "fallback",
    "matchedOn": null,
    "checked": 17,
    "totalRules": 17
  },
  "trace": {
    "rawInput": "coffee",
    "normalizedInput": "coffee",
    "latencyMs": 13.552,
    "why": "All 17 rules were checked from top to bottom, but none matched. The fallback rule returns a safe reply instead of guessing."
  },
  "suggestions": ["What can you do?", "Fee structure", "Hostel facilities", "Placement records"],
  "isFallback": true
}
```

**Validation errors** (`400`):

| Request body | Response |
|---|---|
| missing / invalid JSON, or `message` missing / not a string | `{"error": "Send a JSON body like {\"message\": \"What is the fee?\"}."}` |
| `{"message": ""}` or `{"message": "   "}` | `{"error": "Type a question first."}` |
| `message` longer than 500 characters after trimming | `{"error": "Messages can be at most 500 characters."}` |

**Try it with curl**

```bash
curl http://127.0.0.1:5000/api/health
curl http://127.0.0.1:5000/api/rules

curl -X POST http://127.0.0.1:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the HOSTEL fee?!"}'
```

**Or with PowerShell**

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/chat `
  -ContentType "application/json" `
  -Body '{"message": "What is the HOSTEL fee?!"}'
```

---

## 💻 Command-line interface

The rule engine doubles as a standalone CLI that needs **no third-party packages**:

```bash
cd exp1
python chatbot.py --demo      # 8 scripted messages with rule, keyword, rules checked and latency
python chatbot.py --rules     # print all 18 rules with triggers and sample prompts
python chatbot.py --version   # CampusMate 1.0.0
python chatbot.py             # interactive chat — type "rules" for the rulebook, "exit" to quit
```

Sample output from `python chatbot.py --demo`:

```text
You > What scholarships are available?

CampusMate  [R01 · Scholarships]
  Scholarships at a glance:
  • Merit scholarship — up to 50% tuition waiver for 90%+ in 10+2
  • Need-based aid — up to 25% for eligible families
  • Sports & cultural quota — up to 30% for state or national achievers

  Apply at the Scholarship Cell before 31 July with income and achievement certificates.
  └─ keyword "scholarships" · checked 1/17 rules · 0.021 ms
  Try: Fee structure | Admission process | Hostel facilities
```

---

## ⚡ Run it locally

### Prerequisites

- **Python 3.10 or newer** (developed on 3.12.10; CI tests 3.10, 3.11, 3.12 and 3.13)
- A modern browser for the web showcase
- `pip` (bundled with Python)

### Web showcase

```bash
cd exp1
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000**.

**One-command launchers** create `.venv`, install Flask and start the app for you:

| Platform | Command |
|---|---|
| Windows | double-click `run.bat`, or run `.\run.bat` |
| macOS / Linux | `./run.sh` (after `chmod +x run.sh` if needed) |
| Any (with `make`) | `make run` |

**Configuration** (environment variables read by `app.py`):

| Variable | Default | Meaning |
|---|---|---|
| `HOST` | `127.0.0.1` | Interface to bind |
| `PORT` | `5000` | Port for the web showcase |
| `FLASK_DEBUG` | `0` | Set to `1` to enable Flask debug mode during development |

### A 30-second tour to try

1. Click **Fee structure** → `R07` fires, trace shows `checked 7 / 17`, matched keyword `"fee"`.
2. Type **“What is the HOSTEL fee?!”** → normalized to `what is the hostel fee`; `R02` wins because it is checked before `R07` (2 of 17 checked).
3. Type **“coffee”** → `R99` fallback; all 17 rules checked, no false `fee` match.
4. Open the **Rulebook** tab and click **R05 Placements** → the sample question is sent and answered with `R05`.
5. Type an HTML payload such as `<b>hello</b>` → it is shown as plain text, never executed.
6. Try keyboard-only navigation: `Tab` to the inspector tabs and use the arrow keys.

### Developer shortcuts

```bash
python -m pip install -r requirements-dev.txt
make help         # install, install-dev, run, cli, demo, rules, test, lint, check, clean
```

| Task | Command |
|---|---|
| Lint | `ruff check .` |
| All tests | `python -X utf8 -m unittest discover -s tests -v` |
| Single test file | `python -X utf8 -m unittest tests.test_chatbot -v` |
| Scripted CLI demo | `python chatbot.py --demo` |

> On Windows PowerShell, if `python` is not on `PATH`, use `py` instead. `python -X utf8` keeps emoji and the rupee sign (`₹`) intact when output is piped.

---

## ✅ Tests and quality

### Automated tests — 48 passing

```text
$ python -X utf8 -m unittest discover -s tests -v
...
Ran 48 tests in 0.861s

OK
```

| Suite | Tests | What it covers |
|---|---:|---|
| `NormalizationTests` | 5 | Lowercasing, punctuation removal, Unicode NFKC (full-width `ＦＥＥ` → `fee`), non-string inputs, punctuation-only input |
| `KeywordMatchingTests` | 4 | Whole-word matches, non-matches inside words (`coffee`, `business`, `this`, `market`), phrase priority (`office hours` before `hours`), no match |
| `RuleMatchingTests` | 10 | Every rule's own prompt and matched keyword, fallback, priority conflicts (hostel/bus/library fee vs. `R07`, fee questions not stolen, results before exams, content before small talk, thanks/help/greeting), contact vs. exam cell, whole-word guard, `apply` routing |
| `ResponseTests` | 9 | Reply/rule/suggestions/trace contents, JSON-friendly `to_dict()`, transparent fallback, empty/punctuation safety, determinism, rule metadata integrity, every sample prompt hits its own rule, every suggestion leads to a real answer (not `R99`), checked count rises with rule position |
| `CliTests` | 3 | `--demo` scripted conversation, `--rules` output, `--version` |
| `CampusMateAppTests` | 17 | Page, static assets, health, rulebook metadata (and no leaked replies), chat success, raw Unicode JSON, fallback, whole-word guard, exact max length, trimming, oversized/empty/missing/non-string/invalid-JSON validation, JSON 404/405, app-factory independence |

### Browser QA — 126 checks passed

The UI was verified in Microsoft Edge via Playwright across **five viewports** — 1440×900, 1366×768, 1024×768 (two-column tablet), 768×1024 and 390×844 (mobile):

- no horizontal overflow, no clipped intro text, inspector inside the viewport, expected column counts, fonts loaded;
- suggestion-chip sends, typed sends, `R07` / `R02` / `R01` flows and the `coffee` fallback;
- rulebook rendering (18 rules), clicking a rule row, rule pills, live trace fields;
- keyboard tab navigation, ARIA state, clearing the chat while a request is pending;
- HTML/script input rendered as inert text;
- simulated network failure shows an inline error, logs the failure, and recovers on retry with zero unexpected console/page errors afterwards.

### Lint and CI

- **Ruff** (`ruff check .`): `All checks passed!` — config in [`pyproject.toml`](pyproject.toml) (`E`, `F`, `I`, `UP`, `B`; target Python 3.10; line length 120).
- **GitHub Actions** ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)) runs on every push and pull request to `main`:
  - **Lint & test** matrix on Python **3.10, 3.11, 3.12, 3.13** — `ruff check .` and all 48 tests inside `exp1/`.
  - **Live server smoke test** — boots `python app.py`, then checks `/api/health`, `/api/rules`, `/api/chat` (fee → `R07`, `coffee` → `R99`, empty body → `400`) and the HTML page over real HTTP.
- **Dependabot** checks `pip` dependencies in `exp1/` and GitHub Actions weekly.

---

## 🧩 Extend it

Want to add a new campus topic? It takes four small steps (full guide in [`../CONTRIBUTING.md`](../CONTRIBUTING.md)):

1. **Declare the rule** in `RULES` in [`chatbot.py`](chatbot.py) with the next free ID, triggers, reply and four suggestions.
2. **Add its branch** to the `if / elif` chain in `match_rule()` at the position that gives the right priority (always before the final `else`).
3. **Add tests** in [`tests/test_chatbot.py`](tests/test_chatbot.py) — a match, a boundary that must not match, priority against neighbours — and update any count assertions.
4. **Run** `ruff check .` and `python -X utf8 -m unittest discover -s tests -v`.

The Rulebook tab updates automatically because it loads rules from `GET /api/rules`.

---

## 📚 Documentation

| Document | What is inside |
|---|---|
| [`docs/EXPERIMENT_RECORD.md`](docs/EXPERIMENT_RECORD.md) | Aim, learning outcomes, design, pseudo-code, procedure, observation tables, test results, conclusion and 16 viva questions |
| [`docs/SHOWCASE_GUIDE.md`](docs/SHOWCASE_GUIDE.md) | Pre-demo checklist, timed 3-minute script, 90-second version, failure backup plan, 26-question viva bank |
| [`docs/Skill1_CampusMate_Showcase.pptx`](docs/Skill1_CampusMate_Showcase.pptx) | Classroom presentation deck for Skill 01 |
| [`docs/assets/banner.svg`](docs/assets/banner.svg) | Animated 3D README banner (SMIL animation, no JavaScript) |
| [`docs/assets/architecture.svg`](docs/assets/architecture.svg) | Animated architecture and data-flow diagram |
| [`docs/assets/demo.gif`](docs/assets/demo.gif) | Recorded 14-second live demo |
| [`../CHANGELOG.md`](../CHANGELOG.md) | Version history for the course repository |
| [`../README.md`](../README.md) | Course overview and 14-session roadmap |

---

## ⚠️ Limitations & disclaimer

- **Sample data only.** Every fee, phone number, email address, statistic and campus detail belongs to the fictional *CampusMate Institute* and exists for classroom demonstration. Nothing here is connected to a real institution.
- **Closed-world knowledge.** CampusMate only knows the 17 encoded topics; wording outside the trigger lists falls through to `R99`. There is no spelling correction, synonym model or multi-turn memory — by design for Skill 01.
- **First match wins.** If a message mentions several topics, the earliest matching rule answers it; suggestion chips invite the follow-up question.
- **Local demo server.** `python app.py` runs Flask's development server. For any public deployment, use a production WSGI server and a reverse proxy.
- **`latencyMs` is measured, not guaranteed.** It reflects engine time on the machine that produced the response; every other field is deterministic.

---

## 🙏 Acknowledgements

- Built with [Python](https://www.python.org/) and [Flask](https://flask.palletsprojects.com/) (BSD-3-Clause).
- Typefaces: [Bricolage Grotesque](https://github.com/ateliertriay/bricolage), [DM Sans](https://github.com/googlefonts/dm-fonts) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) — SIL Open Font License 1.1; licence texts are in [`static/fonts/licenses/`](static/fonts/licenses/).
- Banner, architecture diagram, demo GIF and screenshots are original assets generated from this project.

---

<div align="center">

**[⬅ Back to the course repository](../README.md)** · Licensed under the [MIT License](../LICENSE)

Built with explicit `if / elif`, 48 tests and zero ML — because explainable beats magical.

</div>

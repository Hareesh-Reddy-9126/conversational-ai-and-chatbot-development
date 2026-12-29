# Experiment Record — Skill 01

## Build a Rule-Based Chatbot Using Python

| | |
|---|---|
| **Course** | Conversational AI and Chatbot Development (24ALT3303) |
| **Programme** | B.Tech CSE · 2026–2027, Even Semester · K L Deemed to be University |
| **Skilling session** | 01 — Build a Rule-Based Chatbot Using Python |
| **CO mapping** | CO5 |
| **Project** | CampusMate `v1.0.0` — [`exp1/`](../README.md) |
| **Student / maintainer** | Hareesh Reddy |
| **Date** | December 2026 |
| **Environment** | Python 3.12.10 · Flask 3.1.3 · Ruff 0.17.8 · standard library (`re`, `unicodedata`, `dataclasses`, `time`, `argparse`, `unittest`) · HTML, CSS and vanilla JavaScript |

---

## 1. Aim

To design, implement, execute and explain a **rule-based chatbot** using explicit Python `if / elif / else` statements that answers college helpdesk questions deterministically, proves which rule produced each reply, and falls back safely when no rule matches.

---

## 2. Learning outcomes

After completing this experiment, the student is able to:

1. Explain what a rule-based chatbot is and how it differs from a machine-learning or LLM-based chatbot.
2. Normalize raw user text (case, punctuation, whitespace, Unicode) before matching.
3. Encode a multi-topic decision flow using explicit `if / elif / else` statements.
4. Resolve priority between overlapping rules, including a whole-word matching guard and a safe fallback.
5. Wrap the rule engine in a Flask JSON API and web interface without moving reply decisions into the presentation layer.
6. Verify the behaviour with automated unit/API tests, a live smoke test and an explainable trace, and defend the design in a viva.

---

## 3. Problem statement

A college helpdesk repeatedly receives the same questions — fees, hostel facilities, placements, exam schedules, scholarships and more. For Skill 01, the task is to build a chatbot whose entire decision logic is **explicit Python `if / elif` code** (no ML, no NLP libraries, no external AI APIs) that:

- answers 17 campus topics with accurate, polite, sample-data replies;
- never crashes or guesses when it does not know an answer;
- can show *why* a reply was chosen;
- can be demonstrated both in the terminal and in a browser.

---

## 4. Tools and environment

| Component | Choice | Notes |
|---|---|---|
| Language | Python 3.12.10 | Code targets Python 3.10+; CI tests 3.10, 3.11, 3.12 and 3.13 |
| Rule engine | Python standard library only | `re`, `unicodedata`, `dataclasses`, `functools.cache`, `time`, `argparse` |
| Web layer | Flask 3.1.3 | Only third-party runtime dependency |
| Front end | HTML5, CSS3, vanilla JavaScript | No framework, no build step |
| Linting | Ruff 0.17.8 | Config in [`pyproject.toml`](../pyproject.toml) |
| Testing | `unittest` (stdlib) | 48 tests: 31 engine/CLI + 17 Flask API |
| Browser QA | Microsoft Edge via Playwright | 126 automated checks across five viewports (local verification pass) |

---

## 5. Design

### 5.1 Architecture

![Animated architecture diagram: Browser UI → Flask API → rule engine → JSON response](assets/architecture.svg)

1. **Browser UI** (`static/app.js`) sends `POST /api/chat` with `{"message": "..."}`. It never decides a reply.
2. **Flask API** (`app.py`) validates the request — JSON object, string `message`, non-empty after trimming, at most 500 characters — and calls `get_response(message)`.
3. **Rule engine** (`chatbot.py`) normalizes the text, walks the `if / elif` chain and returns a `BotResponse`.
4. **JSON response** carries `reply`, `rule`, `trace`, `suggestions` and `isFallback`; the UI renders it as the reply bubble, rule pill, trace panel and suggestion chips.

### 5.2 Text normalization

`normalize()` converts raw input into a predictable lowercase form before any rule is checked:

```python
_PUNCTUATION_RE = re.compile(r"[^\w\s]", flags=re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")

def normalize(text: str) -> str:
    if not isinstance(text, str):
        return ""
    cleaned = unicodedata.normalize("NFKC", text).lower()
    cleaned = _PUNCTUATION_RE.sub(" ", cleaned)
    return _WHITESPACE_RE.sub(" ", cleaned).strip()
```

| Raw input | Normalized output |
|---|---|
| `"  Where   IS the Library?! "` | `"where is the library"` |
| `"Fee-structure, please!"` | `"fee structure please"` |
| `"ＦＥＥ"` (full-width letters) | `"fee"` (NFKC folds full-width characters to ASCII) |
| `"???"` | `""` (handled by the empty-input fallback message) |

### 5.3 Whole-word keyword matching

Each rule owns an ordered tuple of triggers. `find_keyword()` compiles each trigger once (cached) into a regex with word-boundary lookarounds:

```python
@cache
def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    return re.compile(rf"(?<!\w){re.escape(keyword)}(?!\w)")
```

`(?<!\w)` and `(?!\w)` mean the keyword must stand as a whole word or phrase. This prevents false matches:

- `fee` does **not** match inside **coffee** → `"coffee"` reaches the fallback instead of the fees rule.
- `bus` does **not** match inside **business**.
- `hi` does **not** match inside **this**, and `mark` does **not** match inside **market**.

### 5.4 Rule priority — first match wins

`match_rule()` is one explicit `if / elif / else` chain over `R01` … `R17`:

```python
def match_rule(normalized: str) -> tuple[str, str | None]:
    if (hit := find_keyword(normalized, RULES["R01"].triggers)) is not None:
        rule_id, matched_on = "R01", hit
    elif (hit := find_keyword(normalized, RULES["R02"].triggers)) is not None:
        rule_id, matched_on = "R02", hit
    # ... R03 through R16 ...
    elif (hit := find_keyword(normalized, RULES["R17"].triggers)) is not None:
        rule_id, matched_on = "R17", hit
    else:
        rule_id, matched_on = FALLBACK_RULE_ID, None
    return rule_id, matched_on
```

**Why order matters.** The first matching rule wins, so the order encodes the business rules:

| Input | Result | Reason |
|---|---|---|
| `hostel fee details` | `R02 Hostel` | `R02` is checked before `R07`, so hostel-fee questions go to the hostel rule |
| `bus fee` | `R03 Transport` | `R03` is above `R07` |
| `What is the fee for CSE?` / `exam fee` / `admission fee` | `R07 Fees & Payment` | `R07` is checked before later topics such as `R09` or `R12`, so fee questions stay with fees |
| `exam results` / `internal marks` | `R11 Results` | `R11` sits above `R12 Exams` |
| `hi, what is the fee?` | `R07 Fees & Payment` | Campus topics outrank small talk; `R16 Greeting` is checked later |
| `thanks for the help` | `R14 Thanks` | `R14` is checked before `R15 Help` and `R16 Greeting` |
| `how do I apply for a bus pass?` | `R03 Transport` | `R03` (`bus`) is checked before `R09 Admissions` (`apply`) |
| `exam cell contact` | `R08 Contact & Location` | `R08` is above `R12`, while `where is the exam cell?` has no `R08` trigger and reaches `R12` |
| `coffee` | `R99 Fallback` | No whole-word trigger matches (the `fee` inside `coffee` is ignored) |

### 5.5 Fallback rule (`R99`)

If every rule fails, the `else` branch selects `R99 Fallback`. Its reply is honest about the limitation and offers next steps instead of guessing:

> I don't have a rule for that yet. 🤔
> I'm rule-based, so I only answer topics I have been explicitly taught. Try one of the suggestions below or type "help" to see all 17 topics.

The trace reports `checked: 17` of `17` rules and `matchedOn: null`. Empty or punctuation-only input receives a separate, gentle prompt asking for a question.

### 5.6 Response model and explainability

`get_response()` returns an immutable `BotResponse` containing the reply, rule metadata, suggestions, `is_fallback`, and a `RuleTrace` with:

- `rawInput` — what the user typed (trimmed);
- `normalizedInput` — the cleaned text that was actually matched;
- `matchedOn` — the exact trigger keyword, or `null` for fallback;
- `rulesChecked` / `totalRules` — e.g. `7` of `17`;
- `why` — a plain-English explanation;
- `latencyMs` — time spent inside the engine, rounded to 3 decimals.

---

## 6. Algorithm (pseudo-code)

```text
START
  READ user_input
  normalized ← normalize(user_input)          # NFKC → lowercase → strip punctuation → collapse spaces

  IF normalized is empty:
      rule ← R99, matched ← NONE, reply ← "please type a question"
  ELSE IF trigger of R01 found as whole word/phrase in normalized:
      rule ← R01 (Scholarships)
  ELSE IF trigger of R02 found: rule ← R02 (Hostel)
  ...                                        # R03 … R17 in fixed order
  ELSE:
      rule ← R99 (Fallback), matched ← NONE

  checked ← position of the matched rule (1…17), or 17 for fallback
  trace   ← {raw input, normalized input, matched keyword, checked, why, latency}
  RETURN {reply, rule, trace, suggestions, isFallback}
END
```

The response is **deterministic**: for the same input, the same rule and reply are returned every time; only the measured `latencyMs` changes.

---

## 7. Procedure

### 7.1 Terminal (no dependencies)

```bash
cd exp1
python chatbot.py --demo      # 8 scripted messages, each showing the rule, keyword, rules checked and latency
python chatbot.py             # interactive chat; type "rules" for the rulebook, "exit" to quit
python chatbot.py --rules     # print all 18 rules (17 active + R99) with triggers and sample prompts
python chatbot.py --version   # CampusMate 1.0.0
```

### 7.2 Web showcase

```bash
cd exp1
python -m pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
```

`run.bat` (Windows) and `run.sh` (macOS/Linux) automate the virtual environment, install and launch. Optional environment variables: `HOST` (default `127.0.0.1`), `PORT` (default `5000`) and `FLASK_DEBUG=1` for Flask debug mode.

### 7.3 Automated checks

```bash
python -m pip install -r requirements-dev.txt
ruff check .                                          # All checks passed!
python -X utf8 -m unittest discover -s tests -v       # Ran 48 tests ... OK
```

### 7.4 API probes

```bash
curl http://127.0.0.1:5000/api/health
curl http://127.0.0.1:5000/api/rules
curl -X POST http://127.0.0.1:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the fee for CSE?"}'
```

---

## 8. Observations

### 8.1 Sample interactions

| User input | Normalized input | Rule | Matched keyword | Rules checked | Reply summary |
|---|---|---|---|---:|---|
| `What is the fee for CSE?` | `what is the fee for cse` | `R07` Fees & Payment | `fee` | 7 / 17 | Annual tuition table (sample data), instalments, scholarships and loans |
| `What is the HOSTEL fee?!` | `what is the hostel fee` | `R02` Hostel | `hostel` | 2 / 17 | Hostel rooms, mess, fee range and warden office |
| `When are the results announced?` | `when are the results announced` | `R11` Results | `results` | 11 / 17 | Result portal, revaluation and transcript info |
| `apply` | `apply` | `R09` Admissions | `apply` | 9 / 17 | Admission process and help desk |
| `how do I apply for a bus pass?` | `how do i apply for a bus pass` | `R03` Transport | `bus` | 3 / 17 | Bus routes, timings and pass details |
| `Thanks, that was helpful!` | `thanks that was helpful` | `R14` Thanks | `thanks` | 14 / 17 | Friendly acknowledgement with suggestions |
| `coffee` | `coffee` | `R99` Fallback | — | 17 / 17 | Safe fallback; no false `fee` match |
| `???` | *(empty)* | `R99` Fallback | — | 17 / 17 | Asks the user to type a question with a few words |

### 8.2 Trace and latency

- A warm in-process call to `get_response()` typically takes **well under 1 ms** (e.g. `0.11 ms` for the fee question on the development machine); the first call in a process pays a small one-time regex/import cost.
- The trace makes each decision self-documenting. Example for `What is the fee for CSE?`:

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

### 8.3 Test and QA results

| Check | Result |
|---|---|
| Rule-engine and CLI unit tests (`tests/test_chatbot.py`) | **31 / 31 passed** |
| Flask API tests (`tests/test_app.py`) | **17 / 17 passed** |
| Total `unittest` suite | **48 / 48 passed** (`Ran 48 tests ... OK`) |
| Ruff lint (`ruff check .`) | **All checks passed** |
| Live HTTP smoke test (health, rules, fee chat, fallback chat, validation, HTML) | **Passed locally** against a running `python app.py`; the CI *Live server smoke test* job in `.github/workflows/ci.yml` repeats the same probes on every push |
| Browser QA (Playwright, Microsoft Edge) | **126 / 126 checks passed** across 1440×900, 1366×768, 1024×768, 768×1024 and 390×844 viewports — chips and typed sends, `R07`/`R02`/`R01` and fallback, rulebook tab, keyboard tab navigation, HTML/script input rendered as text, clearing during a pending request, simulated network error and recovery, zero unexpected console/page errors |

---

## 9. Result

The rule-based chatbot was designed, implemented, executed and verified:

- All 17 campus topics respond with the intended rule, reply and follow-up suggestions.
- Priority conflicts behave as designed (for example `hostel fee` → `R02`, `exam fee` → `R07`, `exam results` → `R11`).
- Non-matching input such as `coffee` is handled by `R99` without false keyword hits.
- Every reply is explainable through the rule pill and live trace, in the browser and in the CLI.
- The user interface is responsive, keyboard-operable, safe against HTML injection and free of unexpected console errors.
- 48 automated tests and Ruff pass locally, and CI repeats them on Python 3.10–3.13 plus a live-server smoke test.

---

## 10. Conclusion

Skill 01's aim is achieved: CampusMate is a genuinely rule-based chatbot whose behaviour is fully determined by readable Python `if / elif` logic. The experiment also demonstrates good engineering practice around that logic — normalization, whole-word matching, conflict-aware ordering, transparent traceability, automated tests, documentation and CI — which forms the foundation for the keyword-matching, NLP and machine-learning chatbots in the later skilling sessions.

---

## 11. Viva questions and answers

**Q1. What is a rule-based chatbot?**
A chatbot that chooses replies from explicitly coded rules — here, an `if / elif / else` chain over normalized keywords — instead of learning patterns from data. It is deterministic and fully explainable.

**Q2. Why did you use `if / elif` instead of machine learning?**
Skill 01 requires explicit decision logic that can be executed and explained line by line. With 17 well-defined topics and sample data, rules are simpler, dependency-free and testable; ML is introduced in later skilling sessions.

**Q3. What happens when a message matches more than one rule?**
The first matching rule in the chain wins. The order is deliberate: specific campus topics come before broad fee questions where needed (`hostel fee` → `R02`), results come before exams (`exam results` → `R11`), and small talk (`R14`–`R17`) comes after content rules (`hi, what is the fee?` → `R07`).

**Q4. Why normalize the text before matching?**
Normalization removes irrelevant variation — case, punctuation, repeated spaces and Unicode width — so `"What is the HOSTEL fee?!"` becomes `"what is the hostel fee"` and can be matched with simple lowercase triggers. NFKC also turns full-width `ＦＥＥ` into `fee`.

**Q5. Why use whole-word regex instead of `keyword in text`?**
Substring checks produce false positives: `"fee" in "coffee"` is `True`, `"bus" in "business"` is `True`, `"hi" in "this"` is `True`. The lookaround pattern `(?<!\w)fee(?!\w)` only matches complete words or phrases.

**Q6. What is `R99`?**
The fallback rule implemented by the `else` branch. When no keyword matches, it returns an honest message saying it has no rule for that topic and suggests valid topics, with `isFallback: true` and `checked: 17`. It never invents an answer.

**Q7. How does the chatbot show why it replied?**
`get_response()` builds a `RuleTrace` (raw input, normalized input, matched keyword, rules checked, explanation, latency). The UI shows a rule pill on each reply and a live trace panel; the CLI prints the rule, keyword, checked count and latency.

**Q8. Is any ML, NLP library or LLM API used?**
No. `chatbot.py` imports only the Python standard library. Flask serves the UI and API; the reply logic itself uses no models, embeddings, training data or external services.

**Q9. What is the role of Flask then?**
Flask exposes the rule engine over HTTP: `GET /` serves the UI, `POST /api/chat` validates input and returns the JSON response, `GET /api/rules` exposes rulebook metadata and `GET /api/health` reports status. All reply decisions stay inside `get_response()`.

**Q10. How do you add a new rule?**
1) Add a `_rule(...)` entry to `RULES` in `chatbot.py` with the next ID, triggers, reply and suggestions. 2) Insert its `elif` branch into `match_rule()` at the correct priority position (before `else`). 3) Add tests for a match, a non-match boundary and priority with neighbours. The rulebook in the UI updates automatically because it is loaded from `/api/rules`.

**Q11. Why the walrus operator (`:=`) in `match_rule()`?**
It assigns the matched keyword to `hit` while testing the condition, so the same value can be returned as `matched_on` for the trace without calling `find_keyword()` twice.

**Q12. Why is `_keyword_pattern` cached with `@cache`?**
Each trigger's regex is compiled once and reused across requests, keeping matching fast. Compilation is deterministic, so caching has no effect on the result.

**Q13. How is the project tested?**
48 `unittest` checks cover normalization, keyword boundaries, every rule, priority conflicts, response/JSON structure, determinism, CLI modes and all API success/error paths. Ruff checks style, CI runs everything on Python 3.10–3.13 plus a live HTTP smoke test, and a 126-check Playwright pass verified the browser UI and accessibility flows.

**Q14. What are the limitations of CampusMate?**
It only knows its 17 encoded topics; synonyms outside the trigger lists fall back; it has no conversation memory or context (each message is independent); campus data is fictional sample data; and the Flask development server is for local demos, not production.

**Q15. How would you handle 500 topics instead of 17?**
Keeping 500 `elif` branches would be hard to maintain. The RuleInfo data could be stored in a table or JSON file and matched in a loop, or — as covered in later skilling sessions — an intent classifier could be trained. For Skill 01, the explicit `if / elif` chain is the point: it is transparent and directly demonstrates the syllabus outcome.

**Q16. Why does the front end not generate replies?**
Separating concerns: the engine is the single source of truth and is tested independently; the browser only sends messages and renders the JSON response. Moving reply logic into JavaScript would duplicate rules and make behaviour inconsistent.

---

## 12. Future scope

- Continue the course roadmap in sibling folders: `exp2/` keyword-matching chatbot, `exp3/` text preprocessing, `exp4/` NLTK tokenization and stop-word removal, … `exp14/` deployed chatbot.
- For CampusMate itself: richer trigger phrases and more campus topics, optional conversation context, localisation, and containerised production deployment.

---

## 13. References

1. Course handout, *Conversational AI and Chatbot Development* (24ALT3303), K L Deemed to be University, 2026–2027 Even Semester — Skilling Session 1 (pp. 24–31) and session plan (p. 25).
2. Python documentation — [`re`](https://docs.python.org/3/library/re.html), [`unicodedata`](https://docs.python.org/3/library/unicodedata.html), [`dataclasses`](https://docs.python.org/3/library/dataclasses.html), [`unittest`](https://docs.python.org/3/library/unittest.html).
3. Flask documentation — <https://flask.palletsprojects.com/>.
4. Project README — [`exp1/README.md`](../README.md) and the course overview in [`../README.md`](../../README.md).

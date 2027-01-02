# CampusMate v2 — 3-Minute Showcase & Viva Guide (Skill 02)

**Project:** CampusMate v2 — Keyword-Matching Chatbot  
**Skill:** 02 — Create a Chatbot Using Keyword Matching  
**Course:** Conversational AI and Chatbot Development (24ALT3303)  
**Maintainer:** Hareesh Reddy (B.Tech CSE, K L Deemed to be University)  
**Repo:** `exp2/` in [conversational-ai-and-chatbot-development](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development)

---

## 🎯 Quick reference

| Item | Detail |
|---|---|
| **Engine** | `chatbot.py` — stdlib only, loads `rules.json` |
| **Web API** | `app.py` — Flask 3.x, 4 endpoints |
| **CLI** | `python chatbot.py --demo` (no Flask needed) |
| **Tests** | 55 tests (`tests/test_chatbot.py` + `tests/test_app.py`) |
| **Lint** | `ruff check .` (E, F, I, UP, B; py310; 120 cols) |
| **Run web** | `./run.sh` or `make run` → `http://127.0.0.1:5000` |
| **Key files** | `rules.json` (15 intents), `chatbot.py` (engine), `static/app.js` (UI) |

---

## ⏱️ 3-Minute live demo script

> **Setup (before demo):**
> - `cd exp2 && ./run.sh` (or `make run`)
> - Open `http://127.0.0.1:5000` in browser
> - Resize window to show responsiveness (desktop → tablet → mobile)
> - Have terminal ready for CLI demo

| Time | Action | What to say |
|---|---|---|
| **0:00 – 0:20** | **Intro** — Show the home screen. Point at the left pipeline: "Normalize → Keyword Index → Priority Match → Reply + Trace". Mention the session stats (0/0/0/0.0). | "This is CampusMate v2 — Skill 02: Keyword Matching. Unlike Skill 01's hardcoded if/elif chain, the knowledge here lives in `rules.json`. The engine normalizes input, scans a priority-sorted keyword index, and returns an explainable trace." |
| **0:20 – 0:45** | **Click a suggestion chip** — "Fee structure". | "Clicking 'Fee structure' sends a POST to `/api/chat`. The reply comes with an intent pill — `fees` — and the live trace shows: raw input, normalized text, matched keyword `fee`, 7 intents checked, latency, confidence 0.9, and a plain-English why." |
| **0:45 – 1:15** | **Type a priority conflict** — "What is the HOSTEL fee?!" | "Watch: 'hostel fee' contains both 'hostel' and 'fee'. Hostel has priority 70, Fees has 60. The trace shows matched keyword `hostel`, intents checked = 3 (Hostel is 3rd in priority order). Priority is explicit data, not source-code order." |
| **1:15 – 1:40** | **Test fallback** — type "coffee". | "No keyword matches. The engine checks all 15 intents, then returns fallback with `isFallback=true`, `confidence=0.0`, and honest suggestions. Notice the intent pill says `fallback` in coral." |
| **1:40 – 2:05** | **Open Intent Index tab** (click "Available Intents" in left panel). Click "Placements". | "The Intent Index loads from `GET /api/intents` — same metadata the engine uses. Clicking Placements sends its first suggestion. The trace shows `placements` intent, priority 50, confidence 0.9." |
| **2:05 – 2:30** | **Show architecture** — switch to `docs/assets/architecture.svg` in browser or repo. | "Flow: Browser → Flask API → `get_response()` → normalize → priority-sorted intents → first keyword hit → JSON with reply, intent, trace, suggestions. Deterministic, stdlib-only engine." |
| **2:30 – 2:50** | **CLI demo** — terminal: `python chatbot.py --demo`. | "Same engine, zero packages. `--demo` runs 8 scripted messages showing intent, keyword, checked count, latency, confidence. `--rules` prints all 15 intents with keywords and priority. `--json` outputs machine-readable trace." |
| **2:50 – 3:00** | **Wrap up** — back to chat or architecture. | "Verified by 55 tests, Ruff, CI on Python 3.10–3.13 with live smoke test. Limitations: only 15 topics, sample data, exact keyword match. Next skills: text preprocessing (tokenization, stop words), then BoW, Naive Bayes, intent classification. Questions?" |

---

## 🎤 Viva question bank (with answers)

### A. Concept & Design

**1. What is keyword matching and how does it differ from Skill 01's rule-based approach?**
> Skill 01: each topic = one `elif` branch in Python code. Priority = line order. Skill 02: topics = intent objects in `rules.json` with `keywords`, `priority`, `confidence`. Engine loads JSON, sorts by priority, scans keywords in a loop. Adding a topic = edit JSON, not Python.

**2. Why move knowledge to JSON?**
> Separation of concerns. Knowledge (what to match, what to reply) changes more often than logic (how to match). JSON is editable by non-programmers, version-controllable, and loadable at runtime without code changes. Foundation for Skills 03–14 where the data format stays but matching logic evolves.

**3. How does priority work?**
> Each intent has integer `priority`. At startup, intents sorted by `(-priority, id)` — higher first, ties by ID. Matching loop iterates this sorted list; first keyword hit wins. Conflicts resolved by explicit data, not implicit code order.

**4. What is the `confidence` field?**
> Static per-intent score (0.0–1.0) set in `rules.json`. Reflects designer's trust in that intent's keyword coverage. Returned in trace for UI confidence bar. Not a computed probability — engine is deterministic.

**5. How does fallback work?**
> If no keyword matches after all intents checked, return fallback response with `is_fallback=true`, `matched_keyword=null`, `checked=total_intents`, `confidence=0.0`. Suggests valid topics instead of guessing.

### B. Matching & Normalization

**6. Why whole-word regex?**
> Prevents false positives: `fee` in `coffee`, `bus` in `business`, `hi` in `this`, `mark` in `market`. Pattern `(?<!\w)keyword(?!\w)` uses negative lookbehind/lookahead for word boundaries.

**7. How does normalization work?**
> `NFKC` → lowercase → punctuation→space → collapse whitespace → strip. Full-width `ＦＥＥ` becomes `fee`. `"What is the HOSTEL fee?!"` → `"what is the hostel fee"`.

**8. What happens with Unicode input?**
> NFKC folds compatibility characters (full-width, ligatures) to standard forms before matching. `"Ｈｅｌｌｏ"` → `"hello"`.

**9. How are multi-word keywords handled?**
> Same regex: `(?<!\w)hostel fee(?!\w)` matches the phrase as a unit. Keywords list order matters — first matching keyword in the list wins.

**10. Why cache `_keyword_pattern` with `@cache`?**
> ~100 keywords across 15 intents. Without caching, `re.compile` runs on every message. `@cache` compiles each pattern once per process lifetime.

### C. Engine & Trace

**11. What trace fields are returned?**
> `rawInput`, `normalizedInput`, `matched_intent`, `matched_keyword`, `intents_checked`, `total_intents`, `latencyMs`, `confidence`, `why`, `is_fallback`. Every field is explainable.

**12. What does `intents_checked` tell you?**
> Position of matched intent in priority-sorted list (1-based). `hostel fee` → 3 (Hostel is 3rd priority). `fee` → 7 (Fees is 7th). Fallback → 15 (all checked).

**13. How is latency measured?**
> `time.perf_counter()` around the match loop. Microsecond precision. Useful for performance regression detection.

**14. What does the `why` field contain?**
> Plain English: `"The normalized input contains the whole-word keyword \"hostel\". Intents are checked in priority order (highest first), so \"Hostel\" matched before any lower-priority intent."`

**14. How is determinism guaranteed?**
> Same input → same normalized → same sorted intent list → same keyword scan order → same first hit → same reply, trace, confidence. No randomness, no external state.

### D. API & Frontend

**15. What are the API endpoints?**
> `GET /` (HTML), `GET /api/health` (status), `GET /api/intents` (metadata, no responses), `POST /api/chat` (reply + trace). All JSON. Errors: 400 (bad input), 404, 405.

**16. How does the Intent Index tab work?**
> Loads `GET /api/intents` on page load. Renders clickable chips. Click → sends that intent's first suggestion. Stays in sync because it uses the same metadata the engine uses.

**17. How are suggestions validated?**
> Tests assert every suggestion in every intent triggers a non-fallback match. If a suggestion is added that falls back, the test fails.

**18. How is HTML injection prevented?**
> All dynamic content rendered via `textContent` (not `innerHTML`). User message, bot reply, trace fields — all escaped. Try typing `<script>alert(1)</script>` — shows as text.

**19. What accessibility features are included?**
> Semantic landmarks (`main`, `aside`, `header`), ARIA tabs with arrow keys, `aria-live` conversation log, focus-visible outlines, reduced-motion media query, self-hosted fonts (no external requests), skip link.

**20. How is linting and reproducibility enforced?**
> Ruff (`pyproject.toml`: E,F,I,UP,B; py310; 120 cols). `requirements.txt` pinned to `Flask>=3.1.3,<4`. `requirements-dev.txt` pins `ruff==0.17.8`. CI runs same commands on Python 3.10, 3.11, 3.12, 3.13.

### E. Engineering & Trade-offs

**21. What was the trickiest part and how did you solve it?**
> Two things: (1) **Keyword false positives** — solved with lookaround regex boundaries and 10 boundary tests (`coffee`, `business`, `this`, `market`, `category`). (2) **Priority conflicts** — solved by explicit numeric priority field instead of source-order, plus 12 priority conflict tests (hostel vs fees, results vs exams, content vs small talk).

**22. How would you add a new topic?**
> 1. Add intent object to `rules.json` with keywords, response, suggestions, priority, confidence. 2. Add tests: match, boundary, priority vs neighbors. 3. Run `ruff check .` and `python -m unittest discover -s tests -v`. 4. Intent Index updates automatically via `/api/intents`.

**23. What are the limitations of this approach?**
> - Closed world: only 15 encoded topics
> - No synonyms beyond explicit keyword lists
> - No spelling correction or fuzzy matching
> - No conversation memory (each message independent)
> - Multi-topic questions go to first matching priority
> - Sample data only (fictional CampusMate Institute)

**24. How does this prepare for later skills?**
> Skill 03: enrich normalization (tokenize, stem, stop words) — same priority loop.  
> Skill 04: NLTK integration — same data format.  
> Skill 05: FAQ chatbot — same engine, richer responses.  
> Skill 06: BoW vectors → Naive Bayes classifier replaces keyword loop.  
> Skill 07–10: Sentiment, spam, intent classification — same intent schema.  
> Skill 11–14: Neural/LLM — intent schema becomes training labels.

---

## ✅ Pre-demo checklist

- [ ] `cd exp2 && ./run.sh` starts without errors
- [ ] `http://127.0.0.1:5000` loads — three columns visible
- [ ] Suggestion chips work (Fee structure → `fees` intent)
- [ ] Typed message "What is the HOSTEL fee?!" → `hostel` intent, checked=3
- [ ] Typed "coffee" → fallback, coral pill, suggestions shown
- [ ] Intent Index tab expands, shows 15 intents, click Placements → works
- [ ] Live trace shows raw, normalized, keyword, checked, latency, confidence, why
- [ ] Intent Details drawer opens on match, shows keywords, priority, confidence
- [ ] Mobile view (DevTools device toolbar 390×844) — stacked, usable
- [ ] `python chatbot.py --demo` runs 8 messages with correct intents
- [ ] `python chatbot.py --rules` prints 15 intents + fallback
- [ ] `python chatbot.py --json "What is the fee?"` outputs valid JSON
- [ ] `ruff check .` → "All checks passed!"
- [ ] `python -X utf8 -m unittest discover -s tests -v` → 55 passed
- [ ] Screenshots folder has 01–06*.png
- [ ] `docs/assets/demo.gif` plays
- [ ] `docs/assets/banner.svg` and `architecture.svg` open in browser

---

## 🛠️ Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: flask` | Wrong env / not installed | `python -m pip install -r requirements.txt` |
| `Address already in use` | Port 5000 busy | `PORT=5001 ./run.sh` or kill old process |
| Intent Index empty | `/api/intents` failed | Check console network tab; ensure Flask running |
| Trace shows `checked=0` on match | Empty normalized input | Type non-whitespace; punctuation-only → fallback |
| `ruff` fails | Style issues | Run `ruff check . --fix` then review |
| Tests fail on priority | `rules.json` priority changed | Update test assertions to match new priority order |
| CLI `--demo` shows fallback for known topic | `rules.json` not loaded | Ensure `rules.json` in same dir as `chatbot.py` |

---

## 📎 Quick commands

```bash
# Web showcase
cd exp2 && ./run.sh                    # or: make run

# CLI demo (no Flask)
python chatbot.py --demo               # 8 scripted messages
python chatbot.py --rules              # print all intents + keywords
python chatbot.py --json "fee?"        # JSON output
python chatbot.py                      # interactive

# Quality
ruff check .                           # lint
python -X utf8 -m unittest discover -s tests -v  # 55 tests
make check                             # lint + test

# Clean
make clean                             # remove venv, caches
```

---

## 📚 Key files for viva

| File | Why it matters |
|---|---|
| `chatbot.py` | Engine: normalize, keyword index, priority loop, trace, CLI |
| `rules.json` | Declarative knowledge: 15 intents, keywords, priority, confidence |
| `app.py` | Flask API: validation, health, intents, chat endpoints |
| `tests/test_chatbot.py` | 39 engine tests: normalization, boundaries, priority, trace, CLI |
| `tests/test_app.py` | 16 API tests: health, intents, chat, 400/404/405 |
| `static/app.js` | Frontend: fetch, render, trace, suggestions, stats, accessibility |
| `docs/EXPERIMENT_RECORD.md` | Full design, pseudo-code, observations, viva Q&A |
| `docs/assets/architecture.svg` | Animated flow diagram for architecture explanation |

---

*Prepared for Skill 02 viva — Conversational AI and Chatbot Development (24ALT3303) — January 2027*
# CampusMate — Showcase & Viva Guide

A practical script for demonstrating **Skill 01 (Build a Rule-Based Chatbot Using Python)** in about three minutes, plus a bank of viva questions and a backup plan if the live demo misbehaves.

- [Before you start](#before-you-start)
- [The 3-minute live demo script](#the-3-minute-live-demo-script)
- [The 90-second version](#the-90-second-version)
- [If something goes wrong](#if-something-goes-wrong)
- [Viva question bank](#viva-question-bank)
- [Numbers worth remembering](#numbers-worth-remembering)

---

## Before you start

**Five-minute checklist**

- [ ] `python --version` shows **3.10 or newer**.
- [ ] From `exp1/`: `python -m pip install -r requirements.txt` has been run.
- [ ] `python app.py` is running and <http://127.0.0.1:5000> opens in the browser.
- [ ] `http://127.0.0.1:5000/api/health` returns `"status": "ok"` with `"activeRules": 17`, `"totalRules": 18`.
- [ ] The **Rulebook** tab shows 18 rules and the **Live trace** tab shows its empty-state prompt.
- [ ] Zoom is 100% (or 110% on a projector) and the window is wide enough for the three-column layout (≥ 1061 px). On a small laptop, 1366×768 works well.
- [ ] A second terminal is open in `exp1/` for the CLI backup (`python chatbot.py --demo`).
- [ ] Slides are open in another tab: [`Skill1_CampusMate_Showcase.pptx`](Skill1_CampusMate_Showcase.pptx).
- [ ] Optional: `docs/assets/demo.gif` is open in a tab as a visual backup.

**If the page looks stale:** press `Ctrl+F5` (hard refresh).

---

## The 3-minute live demo script

> Keep the browser at 100% zoom. The rule pill on every bot message and the right-hand inspector are the stars of the demo — point at them.

| Time | Action on screen | What you should see | What to say |
|---|---|---|---|
| **0:00 – 0:25** | Start on the home screen (no messages sent yet). Point to the hero, the pipeline and the inspector. | Three-column workspace: story on the left, chat in the middle, **Rule inspector** on the right. | “CampusMate is a rule-based college helpdesk chatbot for Skill 01. It answers 17 campus topics using only explicit Python `if / elif` rules — no ML, no NLP libraries, no API keys. On the right is the rule inspector; every reply can be traced back to the rule that produced it.” |
| **0:25 – 1:00** | Click the **Fee structure** chip. | User bubble; bot reply with the sample tuition table; rule pill `R07 · Fees & Payment`; **Live trace** shows: You sent → Normalized `what is the fee for cse` → Rule matched `R07`, `matched keyword: "fee"`, `Checked 7 of 17 rules` → reply time and the **Why this rule?** box. | “The text is normalized to lowercase without punctuation, then the rules run top to bottom with `if / elif`. `R07` is the seventh rule, so it checked 7 rules, found the whole word ‘fee’, and stopped — first match wins. The trace explains exactly that.” |
| **1:00 – 1:30** | Click the input, type `What is the HOSTEL fee?!` slowly, press **Enter**. | Normalized trace: `what is the hostel fee`. Rule pill `R02 · Hostel`. Trace: matched keyword `"hostel"`, **Checked 2 of 17 rules**. | “Normalization removes the capitals, punctuation and extra spaces. Both ‘hostel’ and ‘fee’ match a rule — but `R02 Hostel` is checked before `R07 Fees`, so hostel-fee questions go to the hostel rule. Order is part of the logic.” |
| **1:30 – 2:00** | Type `coffee` and press **Enter**. | Normalized `coffee`. Rule pill `R99 · Fallback`. Reply: “I don't have a rule for that yet…”. Trace: no keyword matched, **checked all 17 rules**, `isFallback`. | “Why doesn't the fee rule fire? Because ‘fee’ inside ‘coffee’ is not a whole word — the regex uses word boundaries. When nothing matches, `R99` is the `else` branch: it admits it doesn't know and suggests valid topics instead of guessing.” |
| **2:00 – 2:30** | Click the **Rulebook** tab, scroll a little, then click the **R05 Placements** row. | Rulebook closes into the chat: user sends R05's sample question; bot replies with placement highlights and a rule pill `R05 · Placements`. Switch back to **Live trace** if you like. | “The rulebook is loaded from `GET /api/rules`, so the UI can never drift from the engine. Clicking a rule sends its sample question — here `R05 Placements`, checked 5 of 17. Every rule has an ID, triggers, sample prompt and follow-up suggestions.” |
| **2:30 – 3:00** | Stay on the chat or switch to the architecture slide. Wrap up. | — | “The flow is simple: browser → Flask API → `get_response()` → normalize → `if / elif` chain → JSON with reply, rule, trace and suggestions. It's verified by 48 unit and API tests, Ruff, a 126-check browser QA pass, and CI on Python 3.10 to 3.13 with a live server smoke test. Limitations: it only knows its 17 topics and uses sample campus data. Next sessions replace rules with keyword matching, NLP and ML. Happy to take questions.” |

**Tip:** if time is tight, skip the full reply text and only point to the rule pill and the trace panel. The trace is the strongest evidence of understanding.

---

## The 90-second version

1. **Fee structure chip** → `R07`, matched `fee`, 7 of 17 rules → “normalize, if/elif top to bottom, first match wins, trace proves it.”
2. **`coffee`** → `R99` fallback, 17 of 17 rules → “whole-word matching stops ‘fee’ matching inside ‘coffee’; `else` falls back honestly.”
3. **Rulebook → R05 Placements** → rulebook comes from `/api/rules` → “one source of truth.”
4. **Close:** 17 rules + R99, 48 tests, Ruff, CI 3.10–3.13, zero ML or API keys.

---

## If something goes wrong

| Problem | Fix |
|---|---|
| Port 5000 is already in use | Run with another port: `PORT=5001 python app.py` (PowerShell: `$env:PORT=5001; python app.py`), then open `http://127.0.0.1:5001`. |
| `ModuleNotFoundError: No module named 'flask'` | Activate the right environment or run `python -m pip install -r requirements.txt`. |
| Browser shows an old UI | Hard refresh (`Ctrl+F5`). |
| Chat shows the inline error bubble | Click **Try again**; or check the server terminal and restart `python app.py`. |
| Projector/browser has no network | Everything is local: the app, fonts and rulebook work offline. Only the GitHub badge images in the README need the internet. |
| Live coding is expected in the viva | Show `match_rule()` in `chatbot.py` and add the `elif` line live, then run `python -X utf8 -m unittest discover -s tests`. |
| Laptop/browser fails completely | Switch to the terminal backup below. |

**Terminal backup (no Flask needed, standard library only):**

```bash
cd exp1
python chatbot.py --demo     # 8-message scripted walkthrough with rule, keyword, rules checked and latency
python chatbot.py --rules    # full rulebook
python chatbot.py            # interactive: type "coffee", "hostel fee", "rules", "exit"
```

**Other backup assets:**

- `docs/assets/demo.gif` — 14-second recording of the exact flow above.
- `screenshots/01-home.png` … `06-mobile-full.png` — stills for slides.
- `docs/Skill1_CampusMate_Showcase.pptx` — presentation deck.
- `python -X utf8 -m unittest discover -s tests -v` — show all 48 tests passing.

---

## Viva question bank

### A. Basics

**1. What is a rule-based chatbot?**
A chatbot whose replies are chosen by explicitly programmed rules. In CampusMate, `match_rule()` is an `if / elif / else` chain: normalized input is tested against each rule's trigger keywords; the first match wins, otherwise the fallback replies.

**2. How is it different from an AI/ML chatbot?**
A rule-based bot follows hand-written logic and is deterministic; an ML/LLM bot learns patterns from data (or is pre-trained) and produces probabilistic outputs. CampusMate needs no training data, no models and no external API, and every reply is traceable.

**3. What can CampusMate answer?**
17 topics: scholarships, hostel, transport, library, placements, events & clubs, fees & payment, contact & location, admissions, courses & departments, results, exams & timetable, office hours, thanks, help & menu, greetings and goodbye — plus `R99` fallback. (List is in `RULES` in `chatbot.py` and in the Rulebook tab.)

**4. Why “first match wins”?**
It gives a simple, predictable priority system. Ordering lets specific topics beat general ones — e.g. `hostel fee` → `R02` because `R02` is before `R07`; `exam fee` → `R07` because `R07` is before `R12`. Every priority is covered by tests.

**5. What does the fallback do?**
`R99` is the `else` branch. It says it has no rule for the message yet and points to suggestions or `help`. For empty/punctuation-only text it asks for a question. The JSON sets `isFallback: true`, and the trace shows all 17 rules were checked.

### B. Logic and text processing

**6. Walk through what happens to `"What is the HOSTEL fee?!"`.**
NFKC normalization → lowercase → punctuation replaced by spaces → whitespace collapsed: `what is the hostel fee`. `R01` fails, then `R02` finds the whole word `hostel` and returns; `matchedOn: "hostel"`, checked 2 of 17.

**7. Why does `"coffee"` not trigger the fees rule?**
`find_keyword()` wraps each trigger in `(?<!\w)` and `(?!\w)`: the trigger must be a complete word/phrase. `fee` does not match inside `coffee`. The unit tests also cover `business` (not `bus`), `this` (not `hi`) and `market` (not `mark`).

**8. Why normalize with `unicodedata.normalize("NFKC", ...)`?**
It makes visually equivalent Unicode forms comparable — for example full-width `ＦＥＥ` becomes `fee`. The test `test_unicode_normalization_handles_fullwidth_letters` verifies it.

**9. What if someone types only punctuation like `???`?**
`normalize("???")` returns an empty string. `get_response()` skips matching and returns `R99` with a specific message asking for a question with a few words; checked is 17 and `isFallback` is true.

**10. What if a user asks about two things at once, like “hostel and fees”?**
First match wins: whichever matching rule appears earlier in the chain handles it. `hostel` → `R02`; the reply includes follow-up suggestion chips so the user can ask about the other topic next. Handling multi-topic messages would be an extension.

**11. What does the trace contain and how is it built?**
`RuleTrace` stores raw input, normalized input, matched keyword, rules checked, total active rules, the `why` explanation and latency. `checked` is the matched rule's 1-based position (`RULE_ORDER.index(rule_id) + 1`) or 17 for fallback. Latency is measured with `time.perf_counter()`.

**12. Why the walrus operator (`:=`) in `match_rule()`?**
It stores the hit keyword from `find_keyword()` in `hit` while testing the condition, so the matched keyword is available for `matched_on` without searching twice.

### C. Engineering

**13. What is Flask's role?**
`app.py` is a thin HTTP layer: serves the page, validates `/api/chat` requests (JSON object, non-empty string, ≤ 500 chars), calls `get_response()` and returns JSON. `/api/rules` exposes rulebook metadata without replies; `/api/health` reports status and rule counts. Reply logic lives only in `chatbot.py`.

**14. How is the project tested?**
- 31 tests in `tests/test_chatbot.py`: normalization, keyword boundaries, every rule, priority conflicts, response/trace structure, determinism, metadata integrity, CLI flags.
- 17 tests in `tests/test_app.py`: page/static serving, all endpoints, Unicode JSON, fallback, length/empty/type/JSON validation, 404/405 JSON errors, app-factory independence.
- Ruff lint, GitHub Actions CI (Python 3.10–3.13 + live smoke test), and a 126-check Playwright browser QA pass.

**15. Why must suggestion chips never lead to the fallback?**
They should always help the user continue. A test iterates every rule's suggestions (excluding R17 Goodbye and the fallback) and asserts each one returns a real answer, not `R99`.

**16. How do you prevent XSS / HTML injection in chat?**
The front end writes every dynamic value — user text, reply, trace, rule data — with `textContent`, never `innerHTML`. Browser QA sends an HTML/script payload and confirms it is displayed as plain text with no script execution.

**17. What about accessibility?**
Semantic landmarks (`main`, `aside`, `role="log"` with `aria-live="polite"`), ARIA tablist with arrow-key navigation, visible `:focus-visible` outlines, labelled input and buttons, labelled SVGs, and a `prefers-reduced-motion` block that removes animations.

**18. What is the JSON shape of `POST /api/chat`?**
`{reply, rule: {id, name, type, matchedOn, checked, totalRules}, trace: {rawInput, normalizedInput, latencyMs, why}, suggestions, isFallback}`. See the README for a full example.

**19. What happens on bad input to `/api/chat`?**
Invalid or missing JSON, non-string or missing `message` → 400 with `Send a JSON body like {"message": "What is the fee?"}.`; empty/whitespace → 400 `Type a question first.`; over 500 characters (after trimming) → 400 with the limit message. 404 and 405 also return JSON.

**20. How is it linted and kept reproducible?**
Ruff (`pyproject.toml`: line length 120, rules `E,F,I,UP,B`, target Python 3.10), `requirements.txt` bound to `Flask>=3.1.3,<4`, `requirements-dev.txt` pinned to `ruff==0.17.8`, and CI running the same commands on four Python versions.

**21. What was the trickiest part and how did you solve it?**
Two things: (1) keyword false positives — solved with lookaround regex boundaries and tests (`coffee`, `business`, `this`, `market`); (2) rule conflicts like `hostel fee` vs `exam fee` — solved by deliberate ordering in the `if / elif` chain plus explicit priority tests.

**22. How would you add a new rule, say an academic calendar topic?**
Add `_rule("R18", "Academic Calendar", description, triggers, sample_prompt, reply, suggestions)` to `RULES`; insert its `elif` branch into `match_rule()` before `else` (and anywhere that respects desired priority); add tests for its sample prompt, a boundary non-match and priority conflicts; update count-dependent docs/UI copy. The Rulebook tab picks it up from `/api/rules` automatically.

### D. Critical thinking

**23. What are the limitations?**
Only 17 encoded topics; no synonyms beyond the trigger lists; no memory or multi-turn context; no spelling correction; single-topic priority; all campus facts are fictional sample data; Flask dev server is not a production deployment.

**24. How would you scale this to hundreds of intents?**
Keep rule metadata in a data file or database and loop over it instead of writing hundreds of `elif` lines, or train an intent classifier (later skilling sessions: Bag-of-Words, Naive Bayes, intent identification). For Skill 01, the explicit chain is intentionally visible and directly matches the syllabus outcome.

**25. Why does the front end not decide replies?**
Single source of truth and clean separation of concerns: the engine is pure Python and independently testable; the UI only renders JSON. Duplicating rules in JavaScript would risk drift and make testing harder.

**26. Could this be done without Flask at all?**
Yes — `chatbot.py` runs as a standalone CLI with no third-party packages (`python chatbot.py --demo`). Flask is only an optional presentation layer.

---

## Numbers worth remembering

| Fact | Value |
|---|---|
| Active topic rules | **17** (`R01`–`R17`) |
| Fallback rule | **1** (`R99`) → **18 total** |
| Max message length | **500** characters (after trimming) |
| Automated tests | **48** (31 engine/CLI + 17 API) |
| Browser QA checks | **126 / 126** passed across 5 viewports |
| CI Python versions | **3.10, 3.11, 3.12, 3.13** |
| Runtime dependency | **Flask 3.x** only (engine = stdlib) |
| Demo recording | **~14 s**, 960×540, 10 fps |
| Version | `1.0.0` |

---

*See also: [Project README](../README.md) · [Experiment record](EXPERIMENT_RECORD.md) · [Course repository](../../README.md)*

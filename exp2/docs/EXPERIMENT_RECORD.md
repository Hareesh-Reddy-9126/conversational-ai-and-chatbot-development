# Experiment Record — Skill 02: Create a Chatbot Using Keyword Matching

**Course:** Conversational AI and Chatbot Development (24ALT3303)  
**University:** K L Deemed to be University  
**Program:** B.Tech CSE · 3-0-0-2 · 3.5 credits  
**Semester:** 2026–2027 Even  
**Project:** CampusMate v2  
**Version:** 2.0.0  
**Date:** January 2027  
**Maintainer:** Hareesh Reddy (B.Tech CSE)  
**Repository:** `exp2/` in [conversational-ai-and-chatbot-development](https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development)

---

## 1. Aim

Design and implement a **keyword-matching chatbot** that evolves Skill 01's hardcoded `if / elif` rule chain into a **data-driven intent index** loaded from JSON. The chatbot must:

- Answer questions about 15 campus topics + fallback using keyword lookup
- Support **priority ordering** (numeric field) instead of source-code order
- Assign **confidence scores** per intent
- Keep the **same normalization pipeline** (NFKC, lowercase, punctuation, whitespace)
- Keep **whole-word regex boundaries** to prevent false positives (`fee` ↛ `coffee`)
- Return **explainable traces** (matched keyword, intent, intents checked, latency, confidence, why)
- Expose intent metadata via `GET /api/intents` for a clickable Intent Index UI
- Remain **deterministic**, **stdlib-only** in the engine, **Flask-only** for the web layer
- Ship with **automated tests**, **Ruff lint**, **CI on Python 3.10–3.13**, and **accessible UI**

---

## 2. Theory & background

### 2.1 From rules to keyword index

Skill 01 encoded each topic as an explicit `elif` branch in a single function. That is transparent but **rigid**: adding a topic means editing Python code, and priority is implicit in line order.

Skill 02 moves the **knowledge** (keywords, responses, metadata) into a **declarative data file** (`rules.json`) while keeping the **matching logic** in code. This separation of concerns is the foundation for later skills:

| Skill | Knowledge representation | Matching logic |
|---|---|---|
| 01 | Hardcoded in `if / elif` | Explicit chain |
| 02 | JSON (keywords, priority, confidence) | Priority-sorted loop + regex |
| 03–05 | Preprocessed text, tokenization, stop words | Same loop, richer normalization |
| 06–10 | Vectorized features (BoW, TF-IDF) | Classical ML classifiers |
| 11–14 | Learned embeddings / generative models | Neural / LLM inference |

### 2.2 Keyword matching with priority

Each intent declares:
- `keywords`: ordered list of trigger words/phrases
- `priority`: integer (higher = checked earlier)
- `confidence`: float 0–1 (shown in trace, usable for UI)

The engine sorts intents by `(-priority, id)` for deterministic order, then scans keywords in list order. First hit wins. This makes conflicts **explicit and auditable**:

```
Priority 70: Hostel      → "hostel fee" matches Hostel before Fees (60)
Priority 55: Results     → "exam results" matches Results before Exams (50)
Priority 10: Greeting    → "hi, fee?" matches Fees (60) before Greeting
```

### 2.3 Whole-word regex (reused from Skill 01)

Each keyword is compiled once (cached) into a regex with lookaround assertions:

```python
(?<!\w)keyword(?!\w)
```

This matches `fee` in `"what is the fee"` but **not** in `"coffee"`, `"business"`, `"this"`, `"market"`. The same patterns prevent false positives across all intents.

---

## 3. Design

### 3.1 Data model (`rules.json`)

```json
{
  "meta": { "version": "2.0.0", "default_confidence": 0.9 },
  "intents": [
    {
      "id": "hostel",
      "name": "Hostel",
      "description": "On-campus accommodation...",
      "keywords": ["hostel", "accommodation", "room", "mess", "wifi", ...],
      "response": "🏠 **Hostel Facilities...**",
      "suggestions": ["Hostel fee details", "Room types", ...],
      "priority": 70,
      "confidence": 0.9
    },
    ...
  ],
  "fallback": { "response": "...", "suggestions": [...] }
}
```

### 3.2 Engine classes

| Class | Responsibility |
|---|---|
| `KeywordChatbot` | Loads `rules.json`, sorts intents, caches regex, exposes `match()` |
| `IntentInfo` | Dataclass for intent metadata (id, name, keywords, response, priority, confidence, suggestions) |
| `MatchTrace` | Dataclass for explainable trace (raw, normalized, matched_intent, matched_keyword, intents_checked, total_intents, latency_ms, why, confidence, is_fallback) |
| `BotResponse` | Dataclass for final output (reply, intent, trace, suggestions, is_fallback) |

### 3.3 Matching algorithm

```python
def match(self, text: str) -> BotResponse:
    normalized = normalize(text)
    if not normalized: return fallback

    for intent in self.intents:  # already sorted by priority desc, id asc
        hit = find_keyword(normalized, intent.keywords)
        if hit:
            return BotResponse(
                reply=intent.response,
                intent=intent,
                trace=MatchTrace(
                    raw_input=text,
                    normalized_input=normalized,
                    matched_intent=intent.id,
                    matched_keyword=hit,
                    intents_checked=current_index,
                    total_intents=len(self.intents),
                    latency_ms=...,
                    why=f"The normalized input contains the whole-word keyword \"{hit}\". Intents are checked in priority order...",
                    confidence=intent.confidence,
                    is_fallback=False
                ),
                suggestions=intent.suggestions,
                is_fallback=False
            )
    return fallback_response
```

### 3.4 API endpoints

| Endpoint | Purpose |
|---|---|
| `GET /` | HTML showcase |
| `GET /api/health` | Engine status, version, intent counts |
| `GET /api/intents` | Intent metadata (no responses) for Intent Index tab |
| `POST /api/chat` | Reply + full trace |

### 3.5 Frontend (vanilla JS, accessible)

- Three-column layout: Pipeline/Stats | Chat | Live Trace/Intent Details
- Suggestion chips, intent pills, session stats
- Clickable Intent Index (loads from `/api/intents`)
- Trace panel shows raw/normalized, matched keyword, intents checked, latency, confidence bar, why
- Intent Details drawer shows keywords, priority, confidence, suggestions
- Safe rendering via `textContent`, semantic HTML, ARIA tabs, reduced-motion support

---

## 4. Pseudo-code

### 4.1 Normalization
```
normalize(text):
    if not string: return ""
    cleaned = NFKC(text).lower()
    cleaned = replace punctuation with space
    cleaned = collapse whitespace
    return cleaned.strip()
```

### 4.2 Keyword pattern (cached)
```
keyword_pattern(keyword):
    return regex("(?<!\w)" + escape(keyword) + "(?!\w)", IGNORECASE)
```

### 4.3 Find keyword
```
find_keyword(text, keywords):
    for kw in keywords:
        if keyword_pattern(kw).search(text):
            return kw
    return None
```

### 4.4 Main match
```
match(message):
    raw = message
    norm = normalize(message)
    if not norm: return fallback

    for intent in sorted_intents:
        checked += 1
        hit = find_keyword(norm, intent.keywords)
        if hit:
            return response(intent, hit, checked)

    return fallback(checked = len(intents))
```

---

## 5. Implementation notes

### 5.1 Files created

| File | Lines | Purpose |
|---|---|---|
| `chatbot.py` | ~420 | Engine, dataclasses, CLI, normalization, keyword matching |
| `rules.json` | ~1,100 | 15 intents + fallback, keywords, responses, priority, confidence |
| `app.py` | ~90 | Flask routes, validation, JSON responses |
| `templates/index.html` | ~220 | Accessible three-column showcase |
| `static/styles.css` | ~580 | Bricolage Grotesque / DM Sans / JetBrains Mono, dark/light, responsive |
| `static/app.js` | ~380 | Vanilla JS: fetch, render, trace, suggestions, stats, keyboard nav |
| `tests/test_chatbot.py` | ~520 | 39 engine/CLI tests |
| `tests/test_app.py` | ~350 | 16 Flask API tests |
| `requirements.txt` | 2 | Flask>=3.1.3,<4 |
| `requirements-dev.txt` | 2 | + ruff==0.17.8 |
| `pyproject.toml` | 35 | Ruff config (E,F,I,UP,B; py310; 120 cols) |
| `run.bat` / `run.sh` / `Makefile` | ~80 | Launchers |
| `docs/EXPERIMENT_RECORD.md` | This file |
| `docs/SHOWCASE_GUIDE.md` | Demo script + viva Q&A |
| `docs/Skill2_CampusMate_Showcase.pptx` | Presentation deck |
| `docs/assets/banner.svg` | Animated 3D keyword pipeline |
| `docs/assets/architecture.svg` | Animated flow diagram |
| `docs/assets/demo.gif` | 14s recording |
| `screenshots/01–06*.png` | Desktop & mobile |

### 5.2 Key differences from exp1

| Aspect | Exp1 (Rule-Based) | Exp2 (Keyword Matching) |
|---|---|---|
| Knowledge | Hardcoded `elif` chain | `rules.json` (declarative) |
| Priority | Source code order | Numeric `priority` field |
| Confidence | Fixed per rule | Per-intent `confidence` float |
| Adding topic | Edit Python + tests | Edit JSON + tests |
| Metadata API | `GET /api/rules` | `GET /api/intents` (no responses) |
| Trace fields | rule, matchedOn, checked | intent, matchedOn, checked, priority, confidence |
| Tests | 48 | 55 (+ CLI JSON, priority, confidence, JSON load) |

---

## 6. Observations & test results

### 6.1 Local verification

| Check | Result |
|---|---|
| `ruff check .` | **All checks passed** |
| `python -X utf8 -m unittest discover -s tests -v` | **55 tests passed** in 0.92s |
| CLI `--demo` | 8 messages, all correct intents/keywords |
| CLI `--rules` | 15 intents + fallback printed with keywords |
| CLI `--json` | Valid JSON with all trace fields |
| Flask `/api/health` | `{status:"ok", engine:"keyword-matching", totalIntents:15, activeIntents:15}` |
| Flask `/api/intents` | 16 entries (15 + fallback), no responses leaked |
| Flask `/api/chat` fee | `intent.id="fees"`, `matchedOn="fee"`, `checked=7`, `confidence=0.9` |
| Flask `/api/chat` hostel fee | `intent.id="hostel"`, `matchedOn="hostel"`, `checked=3`, `confidence=0.9` |
| Flask `/api/chat` coffee | `isFallback=true`, `intent=null`, `checked=15`, `confidence=0.0` |
| Flask `/api/chat` empty | `400 {error:"Type a question first."}` |
| Flask `/` | 200 HTML with "CampusMate v2" |
| Flask `/nope` | 404 JSON |

### 6.2 Priority conflict verification

| Input | Matched intent | Why |
|---|---|---|
| "What is the hostel fee?" | hostel (70) | Hostel priority > Fees (60) |
| "When are exam results?" | results (55) | Results priority > Exams (50) |
| "Hi, what is the fee?" | fees (60) | Content priority > Greeting (10) |
| "How do I apply for admission?" | admissions (50) | Admissions priority > Help (5) |

### 6.3 Keyword boundary verification

| Input | Should not match | Result |
|---|---|---|
| "coffee" | fee | ✅ Fallback (no false hit) |
| "business" | bus | ✅ Fallback |
| "this" | hi | ✅ Fallback |
| "market" | mark | ✅ Fallback |
| "category" | cat | ✅ Fallback |

### 6.4 Test breakdown

| Suite | Tests | Pass |
|---|---|---|
| NormalizationTests | 6 | 6 |
| KeywordBoundaryTests | 10 | 10 |
| IntentMatchingTests | 12 | 12 |
| TraceTests | 6 | 6 |
| ResponseStructureTests | 5 | 5 |
| DeterminismTests | 3 | 3 |
| MetadataIntegrityTests | 5 | 5 |
| CLITests | 6 | 6 |
| DefaultRulesTests | 2 | 2 |
| **Total** | **55** | **55** |

---

## 7. Result

The keyword-matching chatbot was designed, implemented, executed and verified:

- All 15 campus topics respond with the correct intent, reply, and follow-up suggestions.
- Priority conflicts behave as designed (hostel > fees, results > exams, content > small talk).
- Non-matching input such as `coffee` falls back honestly without false keyword hits.
- Every reply is explainable through the intent pill, live trace (matched keyword, intents checked, latency, confidence, why), and Intent Details drawer.
- The Intent Index tab loads from `GET /api/intents` and lets users browse keywords, priority, confidence.
- The UI is responsive, keyboard-operable, safe against HTML injection, and free of console errors.
- **55 automated tests** and **Ruff** pass locally; CI repeats them on Python 3.10–3.13 plus a live-server smoke test.

---

## 8. Conclusion

Skill 02 achieves its aim: **a keyword-matching chatbot whose knowledge lives in data, not code**. The engine demonstrates the core pattern that scales to classical ML (Skills 06–10) and neural methods (Skills 11–14):

1. **Declarative knowledge** (keywords, priority, confidence) in a structured format
2. **Deterministic matching logic** (normalize → sort → scan → first hit)
3. **Explainable traces** for every decision
4. **Stdlib-only engine** with a thin web layer

This forms the direct foundation for Skill 03 (Text Preprocessing), where the normalization pipeline is enriched with tokenization, stemming, and stop-word removal — still feeding the same priority-sorted keyword index.

---

## 9. Viva questions and answers

**Q1. What is the key difference between Skill 01 and Skill 02?**

Skill 01 hardcodes each rule as an `elif` branch in Python. Skill 02 moves the knowledge (keywords, responses, priority, confidence) into a JSON file. The engine loads this data at startup, sorts intents by priority, and scans keywords in a loop. Adding a topic in Skill 01 requires editing Python code; in Skill 02 it only requires editing JSON.

**Q2. How does priority work in the keyword engine?**

Each intent has a numeric `priority` field. At load time, intents are sorted by `(-priority, id)` — higher priority checked first, ties broken by ID for determinism. The matching loop iterates this sorted list; the first keyword hit wins. This makes priority **explicit data** rather than implicit source-code order.

**Q3. Why use whole-word regex instead of substring search?**

Substring search causes false positives: `"fee"` matches inside `"coffee"`, `"bus"` inside `"business"`, `"hi"` inside `"this"`. The regex `(?<!\w)keyword(?!\w)` uses negative lookbehind/lookahead to require word boundaries on both sides. This ensures `"fee"` only matches as a complete word.

**Q4. What does the `confidence` field represent?**

It is a static per-intent score (0.0–1.0) set by the designer in `rules.json`. It reflects how reliable the keyword set is for that intent. The trace returns it so the UI can show a confidence bar. It is **not** a computed probability — the engine is deterministic.

**Q5. How does the fallback work?**

If no keyword matches after checking all intents, the engine returns the fallback response with `is_fallback=true`, `matched_keyword=null`, `checked=total_intents`, `confidence=0.0`. The fallback suggests valid topics instead of guessing.

**Q6. Why is `_keyword_pattern` cached with `@cache`?**

Each keyword's regex is compiled once per process. Without caching, `re.compile` would run on every message for every keyword. With ~100 keywords across 15 intents, caching avoids thousands of redundant compilations per request.

**Q7. What trace fields are returned and why?**

- `rawInput` / `normalizedInput` — show what the user typed vs. what was matched
- `matched_intent` / `matched_keyword` — which intent won and on which trigger
- `intents_checked` / `total_intents` — how far down the priority list the match occurred
- `latencyMs` — measured with `time.perf_counter()` for performance visibility
- `confidence` — the intent's static confidence score
- `why` — plain-English explanation naming the keyword and priority logic
- `is_fallback` — boolean flag for UI styling

**Q8. How does the Intent Index tab stay in sync with the engine?**

It fetches `GET /api/intents` which returns the same `IntentInfo` dataclasses (minus responses) that the engine uses. If `rules.json` changes and the server restarts, the UI automatically reflects new intents, keywords, and priorities.

**Q9. What happens if two intents have the same priority?**

Tie-break is by `id` (alphabetical). This is deterministic and documented in the sort key `(-priority, id)`.

**Q10. How would you extend this to support synonyms without ML?**

Add synonyms as additional keywords in the same intent's `keywords` list. For example, `"fee": ["fee", "fees", "tuition", "cost", "price"]`. The first matching keyword in the list wins. This keeps the engine deterministic and explainable.

**Q11. Why is the engine stdlib-only?**

To demonstrate that keyword matching requires no external dependencies. The matching logic (normalize, cached regex, priority loop) is ~100 lines of pure Python. Flask is only the web transport. This makes the engine portable to CLI, serverless, or embedded contexts.

**Q12. What is the path from Skill 02 to Skill 06 (Bag-of-Words)?**

Skill 02: keywords = explicit list per intent → exact match  
Skill 03: normalize → tokenize → remove stop words  
Skill 04: NLTK tokenization, stemming, lemmatization  
Skill 05: FAQ chatbot with preprocessed text + keyword index  
Skill 06: Convert each message to a BoW vector → train a classifier (Naive Bayes) → predict intent  
The **data format** (`rules.json` with intents, keywords, priority) stays the same; only the **matching logic** evolves from exact regex to vector similarity to learned classification.

---

## 10. References

1. Course handout, *Conversational AI and Chatbot Development* (24ALT3303), K L Deemed to be University — Skilling Session 2 (pp. 32–39).
2. Python `re` module docs — lookaround assertions.
3. Unicode Standard Annex #15 — NFKC normalization.
4. Flask documentation — JSON API patterns.
5. WAI-ARIA Authoring Practices — tabs, live regions, focus management.
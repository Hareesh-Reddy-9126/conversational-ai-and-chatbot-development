#!/usr/bin/env python3
"""
CampusMate v2 — Keyword-Matching Chatbot (Skill 02)

A data-driven chatbot where keyword→response mappings are stored in JSON,
not hardcoded in if/elif chains. This is Skill 02 of the course:
"Create a Chatbot Using Keyword Matching".

The engine:
- Loads rules from a JSON file (keywords, responses, metadata)
- Normalizes input (same pipeline as Skill 01: NFKC, lowercase, punctuation, whitespace)
- Matches whole-word keywords using compiled regex patterns (cached)
- Supports multiple keywords per intent, priority ordering, and fallback
- Returns explainable trace: matched keyword, intent, confidence, why
"""

from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

# ----------------------------------------------------------------------
# Constants & paths
# ----------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
RULES_FILE = ROOT / "rules.json"
__version__ = "2.0.0"

# Minimal default rules (embedded fallback if rules.json missing)
DEFAULT_RULES: dict[str, Any] = {
    "meta": {
        "version": "2.0.0",
        "description": "CampusMate v2 — Keyword-matching chatbot (minimal fallback)",
        "default_confidence": 0.9,
        "fallback_confidence": 0.0,
    },
    "intents": [
        {
            "id": "greeting",
            "name": "Greeting",
            "description": "Say hello and offer help",
            "keywords": ["hello", "hi", "hey"],
            "response": "Hello! 👋 I'm CampusMate v2. Ask me about campus topics or type \"help\".",
            "suggestions": ["What can you do?", "Courses offered", "Fee structure"],
            "priority": 10,
        },
        {
            "id": "help",
            "name": "Help & Menu",
            "description": "Show all available topics",
            "keywords": ["help", "menu", "what can you do"],
            "response": "I can help with admissions, courses, fees, hostel, transport, library, "
                        "placements, events, exams, results, office hours, contact, scholarships.",
            "suggestions": ["Admission process", "Fee structure", "Hostel facilities"],
            "priority": 5,
        },
    ],
    "fallback": {
        "id": "fallback",
        "name": "Fallback",
        "description": "No keyword matched",
        "response": "I don't have a rule for that yet. Try \"help\" for topics.",
        "suggestions": ["Admission process", "Fee structure", "What can you do?"],
    },
}


# ----------------------------------------------------------------------
# Normalization (same as Skill 01 — deterministic, stdlib only)
# ----------------------------------------------------------------------
_PUNCTUATION_RE = re.compile(r"[^\w\s]", re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+", re.UNICODE)


def normalize(text: str) -> str:
    """Normalize input: NFKC, lowercase, punctuation→space, collapse whitespace, strip."""
    if not isinstance(text, str):
        return ""
    cleaned = unicodedata.normalize("NFKC", text).lower()
    cleaned = _PUNCTUATION_RE.sub(" ", cleaned)
    return _WHITESPACE_RE.sub(" ", cleaned).strip()


# ----------------------------------------------------------------------
# Keyword matching with cached whole-word regex
# ----------------------------------------------------------------------
@cache
def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Compile a whole-word regex for a keyword (cached)."""
    return re.compile(rf"(?<!\w){re.escape(keyword)}(?!\w)", re.IGNORECASE)


def find_keyword(text: str, keywords: list[str]) -> str | None:
    """Return the first keyword that matches as a whole word in text, or None."""
    for kw in keywords:
        if _keyword_pattern(kw).search(text):
            return kw
    return None


# ----------------------------------------------------------------------
# Data classes for explainable responses
# ----------------------------------------------------------------------
@dataclass
class IntentInfo:
    id: str
    name: str
    description: str
    keywords: list[str]
    response: str
    suggestions: list[str]
    priority: int
    confidence: float = 0.9


@dataclass
class MatchTrace:
    raw_input: str
    normalized_input: str
    matched_intent: str | None
    matched_keyword: str | None
    intents_checked: int
    total_intents: int
    latency_ms: float
    why: str
    confidence: float
    is_fallback: bool


@dataclass
class BotResponse:
    reply: str
    intent: IntentInfo | None
    trace: MatchTrace
    suggestions: list[str]
    is_fallback: bool


# ----------------------------------------------------------------------
# Rule engine — loads from JSON, matches keywords, returns traceable response
# ----------------------------------------------------------------------
class KeywordChatbot:
    def __init__(self, rules_path: Path | None = None):
        self.rules_path = rules_path or RULES_FILE
        self.intents: list[IntentInfo] = []
        self.fallback_response: str = ""
        self.fallback_suggestions: list[str] = []
        self._load_rules()
        self.intents.sort(key=lambda i: (-i.priority, i.id))

    def _load_rules(self) -> None:
        if self.rules_path.exists():
            with open(self.rules_path, encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = DEFAULT_RULES

        meta = data.get("meta", {})
        default_conf = meta.get("default_confidence", 0.9)

        for item in data.get("intents", []):
            self.intents.append(
                IntentInfo(
                    id=item["id"],
                    name=item["name"],
                    description=item["description"],
                    keywords=item["keywords"],
                    response=item["response"],
                    suggestions=item.get("suggestions", []),
                    priority=item.get("priority", 0),
                    confidence=item.get("confidence", default_conf),
                )
            )

        fb = data.get("fallback", {})
        self.fallback_response = fb.get("response", "I don't understand. Try \"help\".")
        self.fallback_suggestions = fb.get("suggestions", ["help"])

    def get_intents_metadata(self) -> list[dict[str, Any]]:
        """Return intent metadata for /api/intents endpoint (no responses)."""
        return [
            {
                "id": i.id,
                "name": i.name,
                "description": i.description,
                "keywords": i.keywords,
                "priority": i.priority,
                "confidence": i.confidence,
                "suggestions": i.suggestions,
            }
            for i in self.intents
        ] + [
            {
                "id": "fallback",
                "name": "Fallback",
                "description": "No keyword matched",
                "keywords": [],
                "priority": -1,
                "confidence": 0.0,
                "suggestions": self.fallback_suggestions,
            }
        ]

    def match(self, text: str) -> BotResponse:
        start = time.perf_counter()
        raw = text
        normalized = normalize(text)

        if not normalized:
            trace = MatchTrace(
                raw_input=raw,
                normalized_input=normalized,
                matched_intent=None,
                matched_keyword=None,
                intents_checked=0,
                total_intents=len(self.intents),
                latency_ms=0.0,
                why="Input was empty or whitespace after normalization.",
                confidence=0.0,
                is_fallback=True,
            )
            return BotResponse(
                reply=self.fallback_response,
                intent=None,
                trace=trace,
                suggestions=self.fallback_suggestions,
                is_fallback=True,
            )

        matched_intent: IntentInfo | None = None
        matched_keyword: str | None = None
        intents_checked = 0

        for intent in self.intents:
            intents_checked += 1
            hit = find_keyword(normalized, intent.keywords)
            if hit is not None:
                matched_intent = intent
                matched_keyword = hit
                break

        latency_ms = (time.perf_counter() - start) * 1000

        if matched_intent:
            why = (
                f"The normalized input contains the whole-word keyword \"{matched_keyword}\". "
                f"Intents are checked in priority order (highest first), so \"{matched_intent.name}\" "
                f"matched before any lower-priority intent."
            )
            trace = MatchTrace(
                raw_input=raw,
                normalized_input=normalized,
                matched_intent=matched_intent.id,
                matched_keyword=matched_keyword,
                intents_checked=intents_checked,
                total_intents=len(self.intents),
                latency_ms=round(latency_ms, 3),
                why=why,
                confidence=matched_intent.confidence,
                is_fallback=False,
            )
            return BotResponse(
                reply=matched_intent.response,
                intent=matched_intent,
                trace=trace,
                suggestions=matched_intent.suggestions,
                is_fallback=False,
            )
        else:
            why = (
                f"No keyword matched after checking {len(self.intents)} intents. "
                f"Fallback is returned with is_fallback=true."
            )
            trace = MatchTrace(
                raw_input=raw,
                normalized_input=normalized,
                matched_intent=None,
                matched_keyword=None,
                intents_checked=len(self.intents),
                total_intents=len(self.intents),
                latency_ms=round(latency_ms, 3),
                why=why,
                confidence=0.0,
                is_fallback=True,
            )
            return BotResponse(
                reply=self.fallback_response,
                intent=None,
                trace=trace,
                suggestions=self.fallback_suggestions,
                is_fallback=True,
            )


# ----------------------------------------------------------------------
# Singleton instance & convenience function
# ----------------------------------------------------------------------
_bot: KeywordChatbot | None = None


def get_bot() -> KeywordChatbot:
    global _bot
    if _bot is None:
        _bot = KeywordChatbot()
    return _bot


def get_response(message: str) -> BotResponse:
    """Main entry point — used by CLI and Flask API."""
    return get_bot().match(message)


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------
def print_rules() -> None:
    """Print all intents with their keywords (for --rules flag)."""
    bot = get_bot()
    print(f"CampusMate v2 — Keyword Intents ({len(bot.intents)} intents + fallback)\n")
    for i, intent in enumerate(bot.intents, 1):
        print(f"{i:2d}. [{intent.id}] {intent.name} (priority: {intent.priority})")
        print(f"    Description: {intent.description}")
        print(f"    Keywords ({len(intent.keywords)}): {', '.join(intent.keywords)}")
        print(f"    Suggestions: {', '.join(intent.suggestions)}")
        print()
    fb = bot.fallback_suggestions
    print("FB. [fallback] Fallback")
    print(f"    Suggestions: {', '.join(fb)}")


def run_demo() -> None:
    """Run a scripted demo conversation."""
    demo_messages = [
        "Hello!",
        "What scholarships are available?",
        "Tell me about hostel facilities",
        "What is the fee for CSE?",
        "How do I apply for admission?",
        "What companies visit for placements?",
        "When are the exams?",
        "coffee",
        "Thanks, bye!",
    ]
    print("CampusMate v2 guided demo — keyword matching engine\n")
    for msg in demo_messages:
        resp = get_response(msg)
        t = resp.trace
        print(f"You > {msg}")
        tag = "FALLBACK" if resp.is_fallback else f"{resp.intent.id} · {resp.intent.name}"
        kw = f'"{t.matched_keyword}"' if t.matched_keyword else "none"
        print(f"CampusMate  [{tag}]")
        print(f"  {resp.reply.split(chr(10))[0]}")
        trace_line = (
            f"  └─ keyword {kw} · checked {t.intents_checked}/{t.total_intents} "
            f"· {t.latency_ms:.3f} ms · conf={t.confidence:.1f}"
        )
        print(trace_line)
        if resp.suggestions:
            print(f"  Try: {' | '.join(resp.suggestions[:3])}")
        print()


def run_cli() -> None:
    """Interactive CLI loop."""
    print("CampusMate v2 — Keyword Matching Chatbot (type 'quit' to exit)")
    print("─" * 60)
    while True:
        try:
            user = input("\nYou > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if not user:
            continue
        if user.lower() in {"quit", "exit", "bye"}:
            print("Goodbye! 👋")
            break
        resp = get_response(user)
        t = resp.trace
        tag = "FALLBACK" if resp.is_fallback else f"{resp.intent.id} · {resp.intent.name}"
        kw = f'"{t.matched_keyword}"' if t.matched_keyword else "none"
        print(f"CampusMate  [{tag}]")
        print(f"  {resp.reply}")
        trace_line = (
            f"  └─ keyword {kw} · checked {t.intents_checked}/{t.total_intents} "
            f"· {t.latency_ms:.3f} ms · conf={t.confidence:.1f}"
        )
        print(trace_line)
        if resp.suggestions:
            print(f"  Suggestions: {', '.join(resp.suggestions)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="CampusMate v2 — Keyword-Matching Chatbot (Skill 02)")
    parser.add_argument("--version", action="version", version=f"CampusMate v{__version__}")
    parser.add_argument("--demo", action="store_true", help="Run scripted demo conversation")
    parser.add_argument("--rules", action="store_true", help="Print all intents and keywords")
    parser.add_argument("--json", action="store_true", help="Output demo as JSON")
    parser.add_argument("message", nargs="?", help="Single message to process (non-interactive)")
    args = parser.parse_args()

    if args.rules:
        print_rules()
        return
    if args.demo:
        run_demo()
        return
    if args.message is not None:
        resp = get_response(args.message)
        t = resp.trace
        out = {
            "reply": resp.reply,
            "intent": resp.intent.id if resp.intent else "fallback",
            "intent_name": resp.intent.name if resp.intent else "Fallback",
            "matched_keyword": t.matched_keyword,
            "intents_checked": t.intents_checked,
            "total_intents": t.total_intents,
            "latency_ms": t.latency_ms,
            "confidence": t.confidence,
            "why": t.why,
            "suggestions": resp.suggestions,
            "is_fallback": resp.is_fallback,
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    run_cli()


if __name__ == "__main__":
    main()
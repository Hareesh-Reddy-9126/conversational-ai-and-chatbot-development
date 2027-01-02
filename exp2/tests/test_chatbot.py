#!/usr/bin/env python3
"""
Unit tests for CampusMate v2 — Keyword-Matching Chatbot (Skill 02).

Covers:
- Normalization (NFKC, lowercase, punctuation, whitespace)
- Keyword boundary matching (whole-word regex, no false positives)
- Intent matching & priority ordering
- Trace fields (raw, normalized, matched keyword, intents checked, latency, why, confidence)
- Fallback behavior
- Determinism (same input → same output)
- Metadata integrity
- CLI flags (--rules, --demo, --version, --json)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chatbot_v2 import (
    DEFAULT_RULES,
    KeywordChatbot,
    find_keyword,
    get_bot,
    get_response,
    normalize,
)


class NormalizationTests(unittest.TestCase):
    """Input normalization pipeline."""

    def test_lowercase_and_strip(self):
        self.assertEqual(normalize("  Hello World  "), "hello world")

    def test_punctuation_removed(self):
        self.assertEqual(normalize("What is the fee?!"), "what is the fee")

    def test_unicode_nfkc_fullwidth(self):
        # Full-width characters should fold to ASCII
        self.assertEqual(normalize("ＦＥＥ"), "fee")
        self.assertEqual(normalize("Ｈｅｌｌｏ"), "hello")

    def test_whitespace_collapse(self):
        self.assertEqual(normalize("what    is   the    fee"), "what is the fee")

    def test_newlines_tabs_become_spaces(self):
        self.assertEqual(normalize("what\nis\tthe\nfee"), "what is the fee")

    def test_empty_input(self):
        self.assertEqual(normalize(""), "")
        self.assertEqual(normalize("   "), "")
        self.assertEqual(normalize("???"), "")

    def test_non_string_input(self):
        self.assertEqual(normalize(None), "")
        self.assertEqual(normalize(123), "")


class KeywordBoundaryTests(unittest.TestCase):
    """Whole-word keyword matching — no false positives inside words."""

    def test_fee_not_in_coffee(self):
        self.assertIsNone(find_keyword("coffee", ["fee"]))

    def test_bus_not_in_business(self):
        self.assertIsNone(find_keyword("business", ["bus"]))

    def test_hi_not_in_this(self):
        self.assertIsNone(find_keyword("this", ["hi"]))

    def test_mark_not_in_market(self):
        self.assertIsNone(find_keyword("market", ["mark"]))

    def test_cat_not_in_category(self):
        self.assertIsNone(find_keyword("category", ["cat"]))

    def test_exact_word_match(self):
        self.assertEqual(find_keyword("what is the fee", ["fee"]), "fee")

    def test_phrase_match(self):
        self.assertEqual(find_keyword("hostel fee details", ["hostel fee"]), "hostel fee")

    def test_first_keyword_wins(self):
        # Order in keyword list matters
        self.assertEqual(find_keyword("admission process", ["admission", "process"]), "admission")

    def test_case_insensitive(self):
        self.assertEqual(find_keyword("FEE", ["fee"]), "fee")
        self.assertEqual(find_keyword("Fee", ["fee"]), "fee")

    def test_unicode_word_boundary(self):
        # Full-width fee should match after normalization
        self.assertEqual(find_keyword(normalize("ＦＥＥ structure"), ["fee"]), "fee")


class IntentMatchingTests(unittest.TestCase):
    """Intent matching: priority order, first keyword match wins."""

    def setUp(self):
        self.bot = get_bot()

    def test_greeting_matches(self):
        resp = get_response("Hello!")
        self.assertEqual(resp.intent.id, "greeting")
        self.assertFalse(resp.is_fallback)

    def test_goodbye_matches(self):
        resp = get_response("Bye!")
        self.assertEqual(resp.intent.id, "goodbye")

    def test_help_shows_all_topics(self):
        resp = get_response("help")
        self.assertEqual(resp.intent.id, "help")
        self.assertIn("Admissions", resp.reply)
        self.assertIn("Hostel", resp.reply)

    def test_hostel_before_fees_priority(self):
        # hostel priority 70 > fees priority 60
        resp = get_response("What is the hostel fee?")
        self.assertEqual(resp.intent.id, "hostel")
        self.assertEqual(resp.trace.matched_keyword, "hostel")

    def test_fees_matches_fee_keyword(self):
        resp = get_response("What is the fee for CSE?")
        self.assertEqual(resp.intent.id, "fees")
        self.assertEqual(resp.trace.matched_keyword, "fee")

    def test_exam_results_before_exams(self):
        # results priority 55 > exams priority 50
        resp = get_response("When are exam results?")
        self.assertEqual(resp.intent.id, "results")

    def test_admission_before_general_help(self):
        # admissions priority 50 > help priority 5
        resp = get_response("How do I apply for admission?")
        self.assertEqual(resp.intent.id, "admissions")

    def test_small_talk_low_priority(self):
        # greeting/thanks/goodbye have priority 10, content intents have 40+
        resp = get_response("Hi, what is the fee?")
        self.assertEqual(resp.intent.id, "fees")

    def test_fallback_for_unknown(self):
        resp = get_response("coffee")
        self.assertTrue(resp.is_fallback)
        self.assertIsNone(resp.intent)
        self.assertEqual(resp.trace.matched_keyword, None)
        self.assertEqual(resp.trace.intents_checked, len(self.bot.intents))

    def test_empty_input_fallback(self):
        resp = get_response("   ")
        self.assertTrue(resp.is_fallback)
        self.assertEqual(resp.trace.intents_checked, 0)

    def test_whitespace_only_fallback(self):
        resp = get_response("???")
        self.assertTrue(resp.is_fallback)


class TraceTests(unittest.TestCase):
    """Trace field completeness and correctness."""

    def setUp(self):
        self.bot = get_bot()

    def test_trace_has_all_fields(self):
        resp = get_response("What is the fee?")
        t = resp.trace
        self.assertIsInstance(t.raw_input, str)
        self.assertIsInstance(t.normalized_input, str)
        self.assertIsInstance(t.matched_intent, str)
        self.assertIsInstance(t.matched_keyword, (str, type(None)))
        self.assertIsInstance(t.intents_checked, int)
        self.assertIsInstance(t.total_intents, int)
        self.assertIsInstance(t.latency_ms, float)
        self.assertIsInstance(t.why, str)
        self.assertIsInstance(t.confidence, float)
        self.assertIsInstance(t.is_fallback, bool)

    def test_why_explains_match(self):
        resp = get_response("What is the hostel fee?")
        self.assertIn("hostel", resp.trace.why.lower())
        self.assertIn("priority", resp.trace.why.lower())

    def test_why_explains_fallback(self):
        resp = get_response("coffee")
        self.assertIn("no keyword matched", resp.trace.why.lower())
        self.assertIn("fallback", resp.trace.why.lower())

    def test_intents_checked_count(self):
        # greeting is priority 10, but content intents have higher priority
        # So "hello" should match greeting (first checked among priority 10)
        # But "what is the fee" should check several before hitting fees
        resp = get_response("What is the fee for CSE?")
        self.assertGreaterEqual(resp.trace.intents_checked, 1)
        self.assertLessEqual(resp.trace.intents_checked, len(self.bot.intents))

    def test_confidence_on_match(self):
        resp = get_response("What is the fee?")
        self.assertGreater(resp.trace.confidence, 0.0)
        self.assertLessEqual(resp.trace.confidence, 1.0)

    def test_confidence_zero_on_fallback(self):
        resp = get_response("coffee")
        self.assertEqual(resp.trace.confidence, 0.0)

    def test_latency_non_negative(self):
        resp = get_response("What is the fee?")
        self.assertGreaterEqual(resp.trace.latency_ms, 0.0)


class ResponseStructureTests(unittest.TestCase):
    """BotResponse dataclass and suggestions."""

    def test_reply_is_string(self):
        resp = get_response("What is the fee?")
        self.assertIsInstance(resp.reply, str)
        self.assertGreater(len(resp.reply), 0)

    def test_suggestions_present(self):
        resp = get_response("What is the fee?")
        self.assertIsInstance(resp.suggestions, list)
        self.assertGreater(len(resp.suggestions), 0)
        self.assertLessEqual(len(resp.suggestions), 5)

    def test_suggestions_not_fallback(self):
        resp = get_response("What is the fee?")
        for s in resp.suggestions:
            resp2 = get_response(s)
            self.assertFalse(resp2.is_fallback, f"Suggestion '{s}' should not fall back")

    def test_fallback_suggestions_valid(self):
        resp = get_response("coffee")
        for s in resp.suggestions:
            resp2 = get_response(s)
            self.assertFalse(resp2.is_fallback, f"Fallback suggestion '{s}' should not fall back")

    def test_intent_info_in_response(self):
        resp = get_response("What is the fee?")
        self.assertIsNotNone(resp.intent)
        self.assertEqual(resp.intent.id, "fees")
        self.assertEqual(resp.intent.name, "Fees & Payment")
        self.assertGreater(len(resp.intent.keywords), 0)


class DeterminismTests(unittest.TestCase):
    """Same input always produces same output."""

    def test_deterministic_reply(self):
        for _ in range(10):
            r1 = get_response("What is the hostel fee?")
            r2 = get_response("What is the hostel fee?")
            self.assertEqual(r1.reply, r2.reply)
            self.assertEqual(r1.intent.id, r2.intent.id)
            self.assertEqual(r1.trace.matched_keyword, r2.trace.matched_keyword)
            self.assertEqual(r1.trace.intents_checked, r2.trace.intents_checked)

    def test_deterministic_fallback(self):
        for _ in range(10):
            r1 = get_response("coffee")
            r2 = get_response("coffee")
            self.assertEqual(r1.reply, r2.reply)
            self.assertTrue(r1.is_fallback and r2.is_fallback)

    def test_deterministic_latency_field(self):
        # Latency may vary but field should exist
        r1 = get_response("What is the fee?")
        r2 = get_response("What is the fee?")
        self.assertIsInstance(r1.trace.latency_ms, float)
        self.assertIsInstance(r2.trace.latency_ms, float)


class MetadataIntegrityTests(unittest.TestCase):
    """Intent metadata consistency."""

    def setUp(self):
        self.bot = get_bot()

    def test_all_intents_have_required_fields(self):
        for intent in self.bot.intents:
            self.assertTrue(intent.id)
            self.assertTrue(intent.name)
            self.assertTrue(intent.description)
            self.assertIsInstance(intent.keywords, list)
            self.assertGreater(len(intent.keywords), 0)
            self.assertTrue(intent.response)
            self.assertIsInstance(intent.suggestions, list)
            self.assertIsInstance(intent.priority, int)
            self.assertIsInstance(intent.confidence, float)
            self.assertGreaterEqual(intent.confidence, 0.0)
            self.assertLessEqual(intent.confidence, 1.0)

    def test_no_duplicate_intent_ids(self):
        ids = [i.id for i in self.bot.intents]
        self.assertEqual(len(ids), len(set(ids)))

    def test_priority_ordering(self):
        # Should be sorted by priority desc, then id asc
        prev_priority = float("inf")
        prev_id = ""
        for intent in self.bot.intents:
            self.assertLessEqual(intent.priority, prev_priority)
            if intent.priority == prev_priority:
                self.assertGreater(intent.id, prev_id)
            prev_priority = intent.priority
            prev_id = intent.id

    def test_fallback_exists(self):
        self.assertTrue(self.bot.fallback_response)
        self.assertIsInstance(self.bot.fallback_suggestions, list)
        self.assertGreater(len(self.bot.fallback_suggestions), 0)

    def test_rules_json_loads(self):
        # Should load without error
        bot2 = KeywordChatbot()
        self.assertEqual(len(bot2.intents), len(self.bot.intents))


class CLITests(unittest.TestCase):
    """Command-line interface flags."""

    def _run_cli(self, args: list[str]) -> subprocess.CompletedProcess:
        """Run CLI command with proper encoding handling."""
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, "chatbot_v2.py"] + args,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            cwd=Path(__file__).resolve().parents[1],
            env=env,
        )

    def test_version_flag(self):
        result = self._run_cli(["--version"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("CampusMate v2.0.0", result.stdout)

    def test_rules_flag(self):
        result = self._run_cli(["--rules"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("Keyword Intents", result.stdout)
        self.assertIn("greeting", result.stdout)
        self.assertIn("fallback", result.stdout.lower())

    def test_demo_flag(self):
        result = self._run_cli(["--demo"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("guided demo", result.stdout.lower())
        self.assertIn("hostel", result.stdout.lower())

    def test_json_output(self):
        result = self._run_cli(["--json", "What is the fee?"])
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout.strip())
        self.assertEqual(data["intent"], "fees")
        self.assertEqual(data["matched_keyword"], "fee")
        self.assertFalse(data["is_fallback"])

    def test_json_fallback(self):
        result = self._run_cli(["--json", "coffee"])
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout.strip())
        self.assertEqual(data["intent"], "fallback")
        self.assertTrue(data["is_fallback"])

    def test_single_message_non_interactive(self):
        result = self._run_cli(["What is the fee?"])
        self.assertEqual(result.returncode, 0)
        self.assertIn("fee", result.stdout.lower())


class DefaultRulesTests(unittest.TestCase):
    """Embedded DEFAULT_RULES constant sanity check."""

    def test_default_rules_structure(self):
        self.assertIn("meta", DEFAULT_RULES)
        self.assertIn("intents", DEFAULT_RULES)
        self.assertIn("fallback", DEFAULT_RULES)
        # Minimal default rules have 2 intents (greeting, help)
        self.assertEqual(len(DEFAULT_RULES["intents"]), 2)

    def test_default_rules_have_all_fields(self):
        for intent in DEFAULT_RULES["intents"]:
            self.assertIn("id", intent)
            self.assertIn("name", intent)
            self.assertIn("keywords", intent)
            self.assertIn("response", intent)
            self.assertIn("suggestions", intent)
            self.assertIn("priority", intent)


if __name__ == "__main__":
    unittest.main(verbosity=2)
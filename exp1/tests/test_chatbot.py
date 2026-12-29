"""Unit tests for the CampusMate rule engine and CLI (stdlib unittest only)."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from chatbot import (  # noqa: E402
    FALLBACK_EMPTY_REPLY,
    FALLBACK_RULE_ID,
    RULE_ORDER,
    RULES,
    find_keyword,
    get_response,
    list_rules,
    match_rule,
    normalize,
)


class NormalizationTests(unittest.TestCase):
    def test_lowercases_strips_punctuation_and_collapses_spaces(self):
        self.assertEqual(normalize("  Where   IS the Library?! "), "where is the library")

    def test_keeps_words_when_removing_punctuation(self):
        self.assertEqual(normalize("Fee-structure, please!"), "fee structure please")

    def test_unicode_normalization_handles_fullwidth_letters(self):
        self.assertEqual(normalize("ＦＥＥ"), "fee")

    def test_non_string_input_becomes_empty(self):
        self.assertEqual(normalize(None), "")  # type: ignore[arg-type]
        self.assertEqual(normalize(42), "")  # type: ignore[arg-type]

    def test_only_punctuation_becomes_empty(self):
        self.assertEqual(normalize(" ?!... "), "")


class KeywordMatchingTests(unittest.TestCase):
    def test_matches_whole_words(self):
        self.assertEqual(find_keyword("what is the fee", ("fee", "fees")), "fee")
        self.assertEqual(find_keyword("fees structure", ("fee", "fees")), "fees")

    def test_does_not_match_inside_another_word(self):
        self.assertIsNone(find_keyword("i like coffee", ("fee", "fees")))
        self.assertIsNone(find_keyword("business studies", ("bus", "buses")))
        self.assertIsNone(find_keyword("this is fine", ("hi", "hii")))
        self.assertIsNone(find_keyword("market day", ("mark", "marks")))

    def test_matches_phrases_and_prefers_first_keyword(self):
        self.assertEqual(
            find_keyword("what are the office hours", ("office hours", "hours")),
            "office hours",
        )
        self.assertEqual(
            find_keyword("what are the hours", ("office hours", "hours")),
            "hours",
        )

    def test_returns_none_when_nothing_matches(self):
        self.assertIsNone(find_keyword("football match", ("fee", "hostel", "bus")))


class RuleMatchingTests(unittest.TestCase):
    def test_every_rule_matches_its_own_query(self):
        cases = [
            ("Can I get a scholarship?", "R01", "scholarship"),
            ("Tell me about the hostel rooms.", "R02", "hostel"),
            ("Is college transport available?", "R03", "transport"),
            ("What are the library timings?", "R04", "library"),
            ("How are placements at the college?", "R05", "placements"),
            ("Tell me about student clubs.", "R06", "clubs"),
            ("What is the fee for CSE?", "R07", "fee"),
            ("Where is the campus located?", "R08", "located"),
            ("How do I reach the campus?", "R08", "reach the campus"),
            ("What is the admission process?", "R09", "admission"),
            ("Which courses are offered?", "R10", "courses"),
            ("When are the results announced?", "R11", "results"),
            ("When is the exam timetable released?", "R12", "exam"),
            ("What are the office hours?", "R13", "office hours"),
            ("Thanks, that was helpful!", "R14", "thanks"),
            ("What can you do?", "R15", "what can you do"),
            ("Hello!", "R16", "hello"),
            ("Goodbye!", "R17", "goodbye"),
        ]
        for message, expected_rule, expected_keyword in cases:
            with self.subTest(message=message):
                rule_id, matched_on = match_rule(normalize(message))
                self.assertEqual(rule_id, expected_rule)
                self.assertEqual(matched_on, expected_keyword)

    def test_unmatched_input_uses_fallback(self):
        self.assertEqual(match_rule("who won the match yesterday"), (FALLBACK_RULE_ID, None))

    def test_specific_topics_win_over_general_fee_rule(self):
        for message, expected in [
            ("hostel fee details", "R02"),
            ("bus fee", "R03"),
            ("library fine", "R04"),
        ]:
            with self.subTest(message=message):
                self.assertEqual(get_response(message).rule_id, expected)

    def test_fee_questions_are_not_stolen_by_other_topics(self):
        for message in ("What is the fee for CSE?", "exam fee", "admission fee", "course fee"):
            with self.subTest(message=message):
                self.assertEqual(get_response(message).rule_id, "R07")

    def test_results_are_checked_before_exams(self):
        self.assertEqual(get_response("exam results").rule_id, "R11")
        self.assertEqual(get_response("internal marks").rule_id, "R11")
        self.assertEqual(get_response("exam timetable").rule_id, "R12")

    def test_content_wins_over_small_talk(self):
        self.assertEqual(get_response("hi, what is the fee?").rule_id, "R07")
        self.assertEqual(get_response("hello, any update on results?").rule_id, "R11")
        self.assertEqual(get_response("thanks, can you share hostel details?").rule_id, "R02")
        self.assertEqual(get_response("help me choose a course").rule_id, "R10")
        self.assertEqual(get_response("apply for a scholarship").rule_id, "R01")

    def test_thanks_wins_over_help_and_help_wins_over_greeting(self):
        self.assertEqual(get_response("thanks for the help").rule_id, "R14")
        self.assertEqual(get_response("hi, what can you do?").rule_id, "R15")
        self.assertEqual(get_response("hello, what can you do?").rule_id, "R15")

    def test_contact_and_exam_cell_interactions(self):
        contact = get_response("exam cell contact")
        self.assertEqual(contact.rule_id, "R08")
        exams = get_response("where is the exam cell?")
        self.assertEqual(exams.rule_id, "R12")
        self.assertIn("Exam Cell", exams.reply)
        self.assertIn("Room 104", exams.reply)

    def test_whole_word_guard_keeps_coffee_out_of_fees(self):
        response = get_response("coffee")
        self.assertEqual(response.rule_id, FALLBACK_RULE_ID)
        self.assertTrue(response.is_fallback)
        self.assertIn("don't have a rule", response.reply)

    def test_apply_word_goes_to_the_right_topic(self):
        self.assertEqual(get_response("how do I apply for a bus pass?").rule_id, "R03")
        self.assertEqual(get_response("how do I apply for hostel?").rule_id, "R02")
        self.assertEqual(get_response("how do I apply for admission?").rule_id, "R09")


class ResponseTests(unittest.TestCase):
    def test_fee_response_carries_reply_rule_suggestions_and_trace(self):
        response = get_response("  WHAT'S THE FEE?!  ")
        self.assertFalse(response.is_fallback)
        self.assertEqual(response.rule_id, "R07")
        self.assertEqual(response.rule_name, "Fees & Payment")
        self.assertEqual(response.match_type, "keyword")
        self.assertEqual(response.matched_on, "fee")
        self.assertIn("₹1,20,000", response.reply)
        self.assertEqual(len(response.suggestions), 4)

        trace = response.trace
        self.assertEqual(trace.raw_input, "WHAT'S THE FEE?!")
        self.assertEqual(trace.normalized_input, "what s the fee")
        self.assertEqual(trace.rules_checked, 7)
        self.assertEqual(trace.total_rules, 17)
        self.assertGreaterEqual(trace.latency_ms, 0.0)
        self.assertIn('keyword "fee"', trace.why)
        self.assertIn("Fees & Payment", trace.why)
        self.assertIn("top to bottom", trace.why)

    def test_to_dict_is_json_friendly(self):
        payload = get_response("What is the fee?").to_dict()
        self.assertEqual(
            set(payload),
            {"reply", "rule", "trace", "suggestions", "isFallback"},
        )
        self.assertEqual(payload["rule"]["id"], "R07")
        self.assertEqual(payload["rule"]["matchedOn"], "fee")
        self.assertEqual(payload["rule"]["checked"], 7)
        self.assertEqual(payload["rule"]["totalRules"], 17)
        self.assertEqual(payload["trace"]["rawInput"], "What is the fee?")
        self.assertEqual(payload["trace"]["normalizedInput"], "what is the fee")
        self.assertIsInstance(payload["suggestions"], list)
        self.assertIsInstance(payload["trace"]["latencyMs"], float)
        self.assertFalse(payload["isFallback"])

    def test_fallback_response_is_transparent(self):
        response = get_response("Who won the football match yesterday?")
        self.assertTrue(response.is_fallback)
        self.assertEqual(response.rule_id, FALLBACK_RULE_ID)
        self.assertEqual(response.rule_name, "Fallback")
        self.assertEqual(response.match_type, "fallback")
        self.assertIsNone(response.matched_on)
        self.assertEqual(response.trace.rules_checked, 17)
        self.assertIn("All 17 rules were checked", response.trace.why)
        self.assertIn("instead of guessing", response.trace.why)
        self.assertEqual(response.suggestions, RULES["R99"].suggestions)
        self.assertTrue(all(not prompt.startswith("R") for prompt in response.suggestions))

    def test_empty_and_punctuation_only_inputs_are_handled_safely(self):
        for message in ("", "   ", "?!...", None, 123):
            with self.subTest(message=message):
                response = get_response(message)  # type: ignore[arg-type]
                self.assertEqual(response.reply, FALLBACK_EMPTY_REPLY)
                self.assertTrue(response.is_fallback)
                self.assertEqual(response.trace.normalized_input, "")
                self.assertEqual(response.trace.rules_checked, 17)
                self.assertIn("empty after normalization", response.trace.why)
                self.assertIsInstance(response.to_dict(), dict)

    def test_same_input_always_gives_same_decision(self):
        first = get_response("Where is the library?")
        second = get_response("where is the library")
        self.assertEqual(first.rule_id, second.rule_id)
        self.assertEqual(first.reply, second.reply)
        self.assertEqual(first.suggestions, second.suggestions)
        self.assertEqual(first.trace.why, second.trace.why)
        self.assertEqual(first.trace.rules_checked, second.trace.rules_checked)

    def test_all_rules_are_well_formed(self):
        rulebook = list_rules()
        self.assertEqual(len(RULE_ORDER), 17)
        self.assertEqual(len(rulebook), 18)
        self.assertEqual(len({rule["id"] for rule in rulebook}), 18)
        self.assertEqual(rulebook[-1]["id"], FALLBACK_RULE_ID)
        self.assertTrue(rulebook[-1]["isFallback"])
        self.assertFalse(any(rule["isFallback"] for rule in rulebook[:-1]))

        for rule in rulebook:
            info = RULES[rule["id"]]
            with self.subTest(rule=rule["id"]):
                self.assertTrue(info.reply.strip())
                self.assertTrue(info.description.strip())
                self.assertTrue(info.sample_prompt.strip())
                self.assertGreaterEqual(len(info.suggestions), 1)
                self.assertLessEqual(len(info.suggestions), 5)
                for trigger in info.triggers:
                    self.assertEqual(trigger, normalize(trigger), "trigger must be normalized")

    def test_every_sample_prompt_triggers_its_own_rule(self):
        for rule in list_rules():
            with self.subTest(rule=rule["id"], prompt=rule["samplePrompt"]):
                response = get_response(rule["samplePrompt"])
                self.assertEqual(response.rule_id, rule["id"])

    def test_every_suggestion_leads_to_an_answer_not_fallback(self):
        for rule_id, info in RULES.items():
            for prompt in info.suggestions:
                with self.subTest(rule=rule_id, prompt=prompt):
                    response = get_response(prompt)
                    self.assertFalse(response.is_fallback, f"{prompt!r} fell through to fallback")
                    self.assertLessEqual(response.trace.rules_checked, 17)
                    self.assertNotEqual(response.rule_id, "R17", f"{prompt!r} ended the chat")

    def test_checked_count_increases_with_rule_priority(self):
        self.assertEqual(get_response("scholarship").trace.rules_checked, 1)
        self.assertEqual(get_response("hostel").trace.rules_checked, 2)
        self.assertEqual(get_response("bus").trace.rules_checked, 3)
        self.assertEqual(get_response("fee").trace.rules_checked, 7)
        self.assertEqual(get_response("goodbye").trace.rules_checked, 17)


class CliTests(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "chatbot.py"), *args],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )

    def test_demo_mode_runs_scripted_conversation(self):
        result = self._run("--demo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CampusMate guided demo", result.stdout)
        self.assertIn("R99 · Fallback", result.stdout)
        self.assertIn("Demo complete: 7 rule matches, 1 fallback hit(s).", result.stdout)

    def test_rules_mode_prints_rulebook(self):
        result = self._run("--rules")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CampusMate rulebook", result.stdout)
        for rule_id in (*RULE_ORDER, FALLBACK_RULE_ID):
            self.assertIn(rule_id, result.stdout)

    def test_version_flag(self):
        result = self._run("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("CampusMate 1.0.0", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)

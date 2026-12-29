"""HTTP/API tests for the CampusMate Flask showcase."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app  # noqa: E402
from chatbot import FALLBACK_RULE_ID, MAX_INPUT_LENGTH, RULE_ORDER, RULES, __version__  # noqa: E402


class CampusMateAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(TESTING=True)
        cls.client = cls.app.test_client()

    def _post_json(self, payload):
        return self.client.post("/api/chat", json=payload)

    # ------------------------------------------------------------------ pages

    def test_index_page_renders_showcase(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.mimetype.startswith("text/html"))
        html = response.get_data(as_text=True)
        for marker in (
            "<title>CampusMate · Rule-Based Chatbot</title>",
            "How a reply is chosen",
            "Rule inspector",
            "Live trace",
            "Rulebook",
            "static/styles.css",
            "static/app.js",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, html)

    def test_static_assets_are_served(self):
        for path in (
            "/static/styles.css",
            "/static/app.js",
            "/static/favicon.svg",
            "/static/fonts/bricolage-latin.woff2",
            "/static/fonts/dm-sans-latin.woff2",
            "/static/fonts/jetbrains-mono-latin.woff2",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertGreater(len(response.get_data()), 0)
                response.close()

    # ------------------------------------------------------------------- api

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.is_json)
        self.assertEqual(
            response.get_json(),
            {
                "status": "ok",
                "engine": "rule-based",
                "version": __version__,
                "activeRules": 17,
                "totalRules": 18,
            },
        )

    def test_rules_endpoint_exposes_full_rulebook_without_replies(self):
        response = self.client.get("/api/rules")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["totalActive"], 17)
        self.assertEqual(data["total"], 18)
        self.assertEqual(data["version"], __version__)
        self.assertIn("sample data", data["disclaimer"])

        rules = data["rules"]
        self.assertEqual(len(rules), 18)
        self.assertEqual([rule["id"] for rule in rules], [*RULE_ORDER, FALLBACK_RULE_ID])
        self.assertEqual(rules[-1]["name"], "Fallback")
        self.assertTrue(rules[-1]["isFallback"])
        self.assertEqual(rules[-1]["triggers"], [])
        self.assertFalse(any(rule["isFallback"] for rule in rules[:-1]))

        for rule in rules:
            with self.subTest(rule=rule["id"]):
                self.assertEqual(
                    set(rule),
                    {"id", "name", "description", "triggers", "samplePrompt", "isFallback"},
                )
                self.assertIsInstance(rule["triggers"], list)
                self.assertTrue(rule["samplePrompt"])
                # The full reply text stays on the server until a rule actually matches.
                self.assertNotIn("reply", rule)
                self.assertNotIn(RULES[rule["id"]].reply, response.get_data(as_text=True))

    # ------------------------------------------------------------------ chat

    def test_chat_returns_rule_reply_trace_and_suggestions(self):
        response = self._post_json({"message": "  What is the fee for CSE?  "})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.is_json)
        data = response.get_json()

        self.assertEqual(
            set(data),
            {"reply", "rule", "trace", "suggestions", "isFallback"},
        )
        self.assertFalse(data["isFallback"])
        self.assertIn("₹1,20,000", data["reply"])
        self.assertEqual(
            data["rule"],
            {
                "id": "R07",
                "name": "Fees & Payment",
                "type": "keyword",
                "matchedOn": "fee",
                "checked": 7,
                "totalRules": 17,
            },
        )
        self.assertEqual(data["trace"]["rawInput"], "What is the fee for CSE?")
        self.assertEqual(data["trace"]["normalizedInput"], "what is the fee for cse")
        self.assertIsInstance(data["trace"]["latencyMs"], float)
        self.assertGreaterEqual(data["trace"]["latencyMs"], 0.0)
        self.assertIn('keyword "fee"', data["trace"]["why"])
        self.assertIn("Fees & Payment", data["trace"]["why"])
        self.assertEqual(
            data["suggestions"],
            ["Get scholarships", "Hostel fee details", "Admission process", "Contact details"],
        )

    def test_chat_keeps_unicode_readable_in_raw_json(self):
        response = self._post_json({"message": "What is the hostel fee? ₹"})
        self.assertEqual(response.status_code, 200)
        raw = response.get_data(as_text=True)
        self.assertIn("₹65,000", raw)
        self.assertNotIn("\\u20b9", raw)
        data = json.loads(raw)
        self.assertEqual(data["rule"]["id"], "R02")

    def test_chat_fallback_is_explicit(self):
        response = self._post_json({"message": "Who won the football match yesterday?"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["isFallback"])
        self.assertEqual(
            data["rule"],
            {
                "id": FALLBACK_RULE_ID,
                "name": "Fallback",
                "type": "fallback",
                "matchedOn": None,
                "checked": 17,
                "totalRules": 17,
            },
        )
        self.assertIn("don't have a rule", data["reply"])
        self.assertIn("All 17 rules were checked", data["trace"]["why"])
        self.assertEqual(data["suggestions"], list(RULES[FALLBACK_RULE_ID].suggestions))

    def test_chat_whole_word_guard_for_coffee(self):
        data = self._post_json({"message": "coffee"}).get_json()
        self.assertTrue(data["isFallback"])
        self.assertEqual(data["rule"]["id"], FALLBACK_RULE_ID)

    def test_chat_accepts_exactly_the_maximum_length(self):
        message = "a" * MAX_INPUT_LENGTH
        response = self._post_json({"message": message})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["trace"]["rawInput"], message)
        self.assertEqual(len(message.strip()), 500)

    def test_chat_trims_surrounding_spaces_before_length_check(self):
        message = "  " + ("a" * MAX_INPUT_LENGTH) + "  "
        response = self._post_json({"message": message})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["trace"]["rawInput"]), MAX_INPUT_LENGTH)

    def test_chat_rejects_oversized_message(self):
        response = self._post_json({"message": "a" * (MAX_INPUT_LENGTH + 1)})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.get_json(),
            {"error": "Messages can be at most 500 characters."},
        )

    def test_chat_rejects_empty_and_whitespace_messages(self):
        for message in ("", "   ", "\n\t "):
            with self.subTest(message=message):
                response = self._post_json({"message": message})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.get_json(), {"error": "Type a question first."})

    def test_chat_rejects_missing_or_non_string_message(self):
        for payload in ({}, {"message": None}, {"message": 42}, {"message": ["fee"]}, {"message": {"text": "fee"}}, ["fee"]):
            with self.subTest(payload=payload):
                response = self._post_json(payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(
                    response.get_json(),
                    {"error": 'Send a JSON body like {"message": "What is the fee?"}.'},
                )

    def test_chat_rejects_invalid_or_missing_json(self):
        for body, content_type in (
            ("{not valid json", "application/json"),
            ("What is the fee?", "application/json"),
            ("", "application/json"),
            (json.dumps({"message": "What is the fee?"}), "text/plain"),
        ):
            with self.subTest(body=body, content_type=content_type):
                response = self.client.post("/api/chat", data=body, content_type=content_type)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    # -------------------------------------------------------------- errors

    def test_unknown_route_returns_json_404(self):
        response = self.client.get("/api/does-not-exist")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(response.is_json)
        self.assertEqual(response.get_json(), {"error": "Not found."})

    def test_wrong_methods_return_json_405(self):
        for method, path in (
            ("get", "/api/chat"),
            ("post", "/api/health"),
            ("post", "/api/rules"),
            ("delete", "/api/chat"),
        ):
            with self.subTest(method=method, path=path):
                response = getattr(self.client, method)(path)
                self.assertEqual(response.status_code, 405)
                self.assertTrue(response.is_json)
                self.assertEqual(response.get_json(), {"error": "Method not allowed."})

    def test_app_factory_creates_independent_instances(self):
        other = create_app()
        self.assertIsNot(other, self.app)
        self.assertEqual(other.test_client().get("/api/health").status_code, 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)

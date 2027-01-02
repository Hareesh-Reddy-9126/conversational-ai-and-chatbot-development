#!/usr/bin/env python3
"""
Flask API tests for CampusMate v2 (Skill 02).

Covers all endpoints: GET /, GET /api/health, GET /api/intents, POST /api/chat
and error paths: 400, 404, 405.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


class FlaskAPITests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    # ---- GET / ----
    def test_index_returns_html(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("text/html", resp.content_type)
        self.assertIn(b"CampusMate v2", resp.data)
        self.assertIn(b"Keyword Matching", resp.data)

    # ---- GET /api/health ----
    def test_health_endpoint(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["engine"], "keyword-matching")
        self.assertEqual(data["version"], "2.0.0")
        self.assertIn("totalIntents", data)
        self.assertIn("activeIntents", data)
        self.assertIn("rulesFile", data)

    # ---- GET /api/intents ----
    def test_intents_endpoint(self):
        resp = self.client.get("/api/intents")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("intents", data)
        self.assertIsInstance(data["intents"], list)
        self.assertGreater(len(data["intents"]), 10)
        self.assertEqual(data["totalActive"], len(data["intents"]) - 1)  # exclude fallback
        self.assertEqual(data["total"], len(data["intents"]))

        # Check structure of first intent
        intent = data["intents"][0]
        self.assertIn("id", intent)
        self.assertIn("name", intent)
        self.assertIn("description", intent)
        self.assertIn("keywords", intent)
        self.assertIn("priority", intent)
        self.assertIn("confidence", intent)
        self.assertIn("suggestions", intent)
        # Response should NOT be in metadata
        self.assertNotIn("response", intent)

    def test_fallback_in_intents_list(self):
        resp = self.client.get("/api/intents")
        data = json.loads(resp.data)
        fallback = next((i for i in data["intents"] if i["id"] == "fallback"), None)
        self.assertIsNotNone(fallback)
        self.assertEqual(fallback["priority"], -1)
        self.assertEqual(fallback["confidence"], 0.0)
        self.assertEqual(fallback["keywords"], [])

    # ---- POST /api/chat ----
    def test_chat_fee_matches_fees_intent(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "What is the fee for CSE?"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["intent"]["id"], "fees")
        self.assertEqual(data["intent"]["matchedOn"], "fee")
        self.assertFalse(data["isFallback"])
        self.assertEqual(data["trace"]["matchedKeyword"], "fee")
        self.assertGreater(data["trace"]["latencyMs"], 0)

    def test_chat_hostel_fee_matches_hostel_intent(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "What is the HOSTEL fee?!"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["intent"]["id"], "hostel")
        self.assertEqual(data["intent"]["matchedOn"], "hostel")
        self.assertFalse(data["isFallback"])

    def test_chat_admission_matches_admissions(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "How do I apply for admission?"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["intent"]["id"], "admissions")
        self.assertFalse(data["isFallback"])

    def test_chat_greeting(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "Hello!"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["intent"]["id"], "greeting")
        self.assertFalse(data["isFallback"])

    def test_chat_fallback_coffee(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "coffee"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["isFallback"])
        self.assertIsNone(data["intent"])
        self.assertEqual(data["trace"]["matchedKeyword"], None)
        self.assertEqual(data["trace"]["intentsChecked"], data["trace"]["totalIntents"])

    def test_chat_fallback_empty_normalized(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "???"}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["isFallback"])
        self.assertEqual(data["trace"]["intentsChecked"], 0)

    def test_chat_response_structure(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "What is the fee?"}),
            content_type="application/json",
        )
        data = json.loads(resp.data)
        # Required fields
        self.assertIn("reply", data)
        self.assertIn("intent", data)
        self.assertIn("trace", data)
        self.assertIn("suggestions", data)
        self.assertIn("isFallback", data)
        # Trace fields
        t = data["trace"]
        self.assertIn("rawInput", t)
        self.assertIn("normalizedInput", t)
        self.assertIn("latencyMs", t)
        self.assertIn("why", t)
        self.assertIn("confidence", t)

    def test_chat_suggestions_not_fallback(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "What is the fee?"}),
            content_type="application/json",
        )
        data = json.loads(resp.data)
        for s in data["suggestions"]:
            # Each suggestion should not trigger fallback
            r2 = self.client.post(
                "/api/chat",
                data=json.dumps({"message": s}),
                content_type="application/json",
            )
            d2 = json.loads(r2.data)
            self.assertFalse(d2["isFallback"], f"Suggestion '{s}' fell back")

    # ---- Validation / Error paths ----
    def test_chat_missing_json(self):
        resp = self.client.post("/api/chat", data="not json", content_type="text/plain")
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_chat_missing_message_field(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_chat_empty_message(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": "   "}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_chat_non_string_message(self):
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": 123}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_chat_message_too_long(self):
        long_msg = "x" * 600
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": long_msg}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_chat_max_length_ok(self):
        max_msg = "What is the fee? " + "x" * 480  # ~500 chars
        resp = self.client.post(
            "/api/chat",
            data=json.dumps({"message": max_msg}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 200)

    # ---- 404 / 405 ----
    def test_404_json(self):
        resp = self.client.get("/nope")
        self.assertEqual(resp.status_code, 404)
        data = json.loads(resp.data)
        self.assertEqual(data["error"], "Not found.")

    def test_405_json(self):
        resp = self.client.put("/api/chat")
        self.assertEqual(resp.status_code, 405)
        data = json.loads(resp.data)
        self.assertEqual(data["error"], "Method not allowed.")

    def test_405_on_index(self):
        resp = self.client.post("/")
        self.assertEqual(resp.status_code, 405)


if __name__ == "__main__":
    unittest.main(verbosity=2)
#!/usr/bin/env python3
"""
Flask web showcase for CampusMate v2 (Skill 02 — Keyword Matching).

Endpoints:
- GET  /                    → HTML showcase page
- GET  /api/health          → Engine status + version
- GET  /api/intents         → Intent metadata (no responses)
- POST /api/chat            → Reply + trace (keyword-matched)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Ensure we load the exp2 chatbot module, not any other chatbot.py on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from flask import Flask, jsonify, render_template, request

from chatbot_v2 import __version__, get_bot, get_response

MAX_INPUT_LENGTH = 500


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        bot = get_bot()
        return jsonify(
            status="ok",
            version=__version__,
            engine="keyword-matching",
            totalIntents=len(bot.intents) + 1,  # + fallback
            activeIntents=len(bot.intents),
            rulesFile=str(bot.rules_path.name),
        )

    @app.get("/api/intents")
    def intents():
        bot = get_bot()
        return jsonify(
            intents=bot.get_intents_metadata(),
            total=len(bot.intents) + 1,  # + fallback
            totalActive=len(bot.intents),
        )

    @app.post("/api/chat")
    def chat():
        # Validate JSON
        if not request.is_json:
            return jsonify(error='Send a JSON body like {"message": "What is the fee?"}.'), 400
        data = request.get_json(silent=True) or {}
        message = data.get("message")

        if not isinstance(message, str):
            return jsonify(error="Field 'message' must be a string."), 400

        message = message.strip()
        if not message:
            return jsonify(error="Type a question first."), 400

        if len(message) > MAX_INPUT_LENGTH:
            return jsonify(error=f"Message too long (max {MAX_INPUT_LENGTH} characters)."), 400

        resp = get_response(message)

        # Build JSON response
        intent_info = None
        if resp.intent:
            intent_info = {
                "id": resp.intent.id,
                "name": resp.intent.name,
                "type": "keyword",
                "matchedOn": resp.trace.matched_keyword,
                "checked": resp.trace.intents_checked,
                "totalIntents": resp.trace.total_intents,
                "priority": resp.intent.priority,
                "confidence": resp.trace.confidence,
            }

        trace_info = {
            "rawInput": resp.trace.raw_input,
            "normalizedInput": resp.trace.normalized_input,
            "matchedKeyword": resp.trace.matched_keyword,
            "intentsChecked": resp.trace.intents_checked,
            "totalIntents": resp.trace.total_intents,
            "latencyMs": resp.trace.latency_ms,
            "why": resp.trace.why,
            "confidence": resp.trace.confidence,
        }

        return jsonify(
            reply=resp.reply,
            intent=intent_info,
            trace=trace_info,
            suggestions=resp.suggestions,
            isFallback=resp.is_fallback,
        )

    @app.errorhandler(404)
    def not_found(_):
        return jsonify(error="Not found."), 404

    @app.errorhandler(405)
    def method_not_allowed(_):
        return jsonify(error="Method not allowed."), 405

    return app


app = create_app()

if __name__ == "__main__":
    # Respect PORT env var (for CI), default 5000
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
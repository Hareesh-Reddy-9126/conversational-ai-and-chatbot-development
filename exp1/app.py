"""
CampusMate web showcase (Flask).

The browser UI is only a presentation layer: every reply still comes from
the explicit if / elif rules in chatbot.py.

Run:
    python app.py
Then open http://127.0.0.1:5000
"""

from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from chatbot import (
    MAX_INPUT_LENGTH,
    RULE_ORDER,
    RULES,
    __version__,
    get_response,
    list_rules,
)


def create_app() -> Flask:
    app = Flask(__name__)
    try:
        app.json.ensure_ascii = False
    except AttributeError:  # pragma: no cover - older Flask fallback
        app.config["JSON_AS_ASCII"] = False

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            status="ok",
            engine="rule-based",
            version=__version__,
            activeRules=len(RULE_ORDER),
            totalRules=len(RULES),
        )

    @app.get("/api/rules")
    def rules():
        return jsonify(
            rules=list_rules(),
            totalActive=len(RULE_ORDER),
            total=len(RULES),
            version=__version__,
            disclaimer="Campus details are sample data for classroom demonstration.",
        )

    @app.post("/api/chat")
    def chat():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("message"), str):
            return (
                jsonify(error='Send a JSON body like {"message": "What is the fee?"}.'),
                400,
            )

        message = payload["message"].strip()
        if not message:
            return jsonify(error="Type a question first."), 400
        if len(message) > MAX_INPUT_LENGTH:
            return (
                jsonify(error=f"Messages can be at most {MAX_INPUT_LENGTH} characters."),
                400,
            )

        return jsonify(get_response(message).to_dict())

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error="Not found."), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify(error="Method not allowed."), 405

    return app


app = create_app()


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    print(f"CampusMate is running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    app.run(host=host, port=port, debug=debug)

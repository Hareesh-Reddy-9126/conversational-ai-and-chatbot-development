# Security Policy

## Supported versions

This repository contains coursework experiments that are actively maintained on the `main` branch.

| Version | Experiment | Supported |
|---|---|---|
| `1.0.x` | `exp1/` — CampusMate rule-based chatbot | ✅ Yes |
| `< 1.0` | Pre-release development snapshots | ❌ No |

## What is in scope

CampusMate (`exp1/`) is a teaching project, but it is still reviewed with real security hygiene in mind. Reports about the following are welcome:

- Cross-site scripting (XSS) or HTML injection through chat messages, trace data, rulebook fields or API responses.
- Input-validation bypasses in `POST /api/chat` (for example payloads that crash the engine or break the 500-character limit).
- Denial-of-service issues caused by a single small request (catastrophic regex backtracking, unbounded resource use, etc.).
- Exposure of secrets, credentials or personal data in the repository or its git history.
- Vulnerable pinned dependencies in `exp1/requirements.txt` or `exp1/requirements-dev.txt`.
- CI workflow weaknesses, such as script injection through pull-request titles or branches.

## What is out of scope

- **Deployment hardening of `python app.py`.** The built-in Flask development server is for local demos only; running it directly on the public internet without a production WSGI server and reverse proxy is not a supported configuration.
- **The factual accuracy of campus details.** All fees, phone numbers, addresses and statistics in CampusMate are **fictional sample data** for classroom demonstration, not a live college system.
- **Missing HTTP security headers on the demo server** unless they enable a concrete attack that is otherwise in scope.
- **Automated scanner output without a proof of concept** (for example a report that only lists a banner or a missing header).
- **Social engineering, physical attacks, or spam against maintainers.**

## How to report a vulnerability

Please **do not** open a public GitHub issue for security problems.

1. Use GitHub's private vulnerability reporting:
   **https://github.com/Hareesh-Reddy-9126/conversational-ai-and-chatbot-development/security/advisories/new**
2. Include a clear description, the affected file or endpoint, reproduction steps or a proof-of-concept request, and the impact you believe it has.
3. If the report involves a dependency, include the package name, installed version and advisory identifier if one exists.

Please give the maintainer a reasonable amount of time to investigate and release a fix before any public disclosure. You are welcome to open a draft security advisory to coordinate the disclosure.

## What to expect

- **Acknowledgement** of your report within a few days.
- An assessment of validity, severity and impact.
- A fix on `main` with a regression test where practical, and credit in `CHANGELOG.md` if you would like to be named.

This is a student-maintained course repository, so responses are best-effort — thank you for helping keep it safe.

## Security practices in this repository

- The chat UI inserts every dynamic value with `textContent`, never `innerHTML`.
- `POST /api/chat` validates JSON shape, type, emptiness and a 500-character limit, and returns JSON errors for 400, 404 and 405 responses.
- `chatbot.py` uses only the Python standard library, with escaped, cached regex patterns for keyword matching.
- No secrets, API keys or `.env` files are committed; `.gitignore` blocks common secret and environment files.
- CI runs with least-privilege `contents: read` permissions and pinned major versions of official GitHub actions.

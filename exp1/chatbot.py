"""
CampusMate - a rule-based college helpdesk chatbot.

Skill 1: Build a Rule-Based Chatbot Using Python
No machine learning, no NLP libraries, no external AI APIs - only explicit
Python if / elif rules, deterministic replies, and a trace you can explain.

Run the web demo:   python app.py
Run the CLI chat:   python chatbot.py
Run the CLI demo:   python chatbot.py --demo
See all rules:      python chatbot.py --rules
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import cache

__version__ = "1.0.0"
MAX_INPUT_LENGTH = 500
FALLBACK_RULE_ID = "R99"

FALLBACK_EMPTY_REPLY = (
    "Please type a question with a few words so I can match a rule.\n"
    'Try "What is the fee?" or type "help" to see all topics.'
)


# ---------------------------------------------------------------------------
# Rule definitions
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RuleInfo:
    """Everything the chatbot knows about one rule."""

    id: str
    name: str
    description: str
    triggers: tuple[str, ...]
    sample_prompt: str
    reply: str
    suggestions: tuple[str, ...]


def _rule(
    rule_id: str,
    name: str,
    description: str,
    triggers: Sequence[str],
    sample_prompt: str,
    reply: str,
    suggestions: Sequence[str],
) -> RuleInfo:
    return RuleInfo(
        id=rule_id,
        name=name,
        description=description,
        triggers=tuple(triggers),
        sample_prompt=sample_prompt,
        reply=reply.strip(),
        suggestions=tuple(suggestions),
    )


# The order of this dictionary is the order in which rules are checked.
# The first matching rule wins. Specific campus topics come first so that
# "hostel fee" reaches the hostel rule, while "exam fee" reaches the fee rule.
RULES: dict[str, RuleInfo] = {
    "R01": _rule(
        "R01",
        "Scholarships",
        "Merit, need-based, and special-category scholarship details.",
        (
            "scholarship", "scholarships", "concession", "financial aid",
            "freeship", "merit scholarship", "scholarship cell",
        ),
        "What scholarships are available?",
        """
Scholarships at a glance:
• Merit scholarship — up to 50% tuition waiver for 90%+ in 10+2
• Need-based aid — up to 25% for eligible families
• Sports & cultural quota — up to 30% for state or national achievers

Apply at the Scholarship Cell before 31 July with income and achievement certificates.
""",
        ("Fee structure", "Admission process", "Hostel facilities", "Contact details"),
    ),
    "R02": _rule(
        "R02",
        "Hostel",
        "Rooms, mess, fee range, and the warden office.",
        (
            "hostel", "hostels", "accommodation", "dorm", "dormitory",
            "hostel room", "hostel rooms", "mess", "warden",
        ),
        "Tell me about the hostel facilities.",
        """
On-campus hostels (separate for boys and girls):
• Rooms — 2-sharing and 3-sharing, with Wi-Fi and study desks
• Mess — veg and non-veg meals, 7 AM to 9 PM
• Hostel fee — ₹65,000 to ₹85,000 per year, including mess
• Warden office — Block A, ground floor, 9 AM to 5 PM
""",
        ("Hostel fee details", "Transport routes", "Library timings", "Contact details"),
    ),
    "R03": _rule(
        "R03",
        "Transport",
        "Bus routes, pickup times, and the annual pass.",
        (
            "bus", "buses", "transport", "shuttle", "route", "routes",
            "bus pass", "bus stop", "van", "cab",
        ),
        "What bus routes are available?",
        """
College transport:
• 14 buses cover the city, railway station, and nearby towns
• Pickup — 7:00 to 8:15 AM · Drop — 4:45 to 6:00 PM
• Annual bus pass — ₹12,000 from the Transport Office
• Live route list is posted near Gate 2
""",
        ("Bus pass details", "Hostel facilities", "Campus location", "Office hours"),
    ),
    "R04": _rule(
        "R04",
        "Library",
        "Hours, borrowing limits, and digital resources.",
        (
            "library", "librarian", "book", "books", "borrow", "reading room",
            "journals", "library card",
        ),
        "What are the library timings?",
        """
Central Library:
• Open 8 AM to 8 PM (Mon–Sat) and 10 AM to 4 PM (Sun)
• Borrow up to 4 books for 14 days
• Digital access to IEEE, Springer, and NPTEL on campus Wi-Fi
• 250-seat reading hall on the first floor
""",
        ("Library timings", "Exam timetable", "Check results", "Contact details"),
    ),
    "R05": _rule(
        "R05",
        "Placements",
        "Batch statistics, recruiters, and internships.",
        (
            "placement", "placements", "job", "jobs", "internship",
            "internships", "intern", "company", "companies", "package",
            "salary", "recruiter", "recruiters", "recruitment", "career",
        ),
        "How are the placement records?",
        """
Training & Placement Cell:
• 2025 batch — 86% placed; highest package ₹18 LPA, average ₹6.2 LPA
• 60+ recruiters from product, IT services, and core companies
• 6-week summer internships with 40+ partner companies
• Registration opens in the 5th semester for B.Tech students
""",
        ("Internship details", "Courses offered", "Fee structure", "Contact details"),
    ),
    "R06": _rule(
        "R06",
        "Events & Clubs",
        "Fests, student clubs, and sports.",
        (
            "event", "events", "fest", "fests", "festival", "club", "clubs",
            "sports", "cultural", "technical fest", "extracurricular",
        ),
        "What events and clubs are there on campus?",
        """
Life beyond classes:
• TechnoVerse (technical fest) — February
• Aarambh (cultural fest) — October
• 20+ clubs — coding, robotics, debate, music, dance, photography, NSS
• Sports — cricket, football, basketball, badminton, and athletics

Club registrations open in the first week of each semester.
""",
        ("Student clubs", "Campus events", "Sports facilities", "Contact details"),
    ),
    "R07": _rule(
        "R07",
        "Fees & Payment",
        "Program-wise tuition and instalment options.",
        (
            "fee", "fees", "tuition", "cost", "payment", "pay", "instalment",
            "instalments", "installment", "installments", "fee structure",
            "how much", "fee payment",
        ),
        "What is the fee structure for CSE?",
        """
Annual tuition (sample data):
• B.Tech CSE / CSE (AI & ML) — ₹1,20,000
• B.Tech ECE / EEE / Mechanical — ₹95,000
• M.Tech / MBA — ₹80,000

Pay in two instalments. Scholarships and education loans are available.
""",
        ("Get scholarships", "Hostel fee details", "Admission process", "Contact details"),
    ),
    "R08": _rule(
        "R08",
        "Contact & Location",
        "Address, phone, email, and the front desk.",
        (
            "contact", "phone", "phone number", "email", "email address",
            "address", "location", "located", "directions", "how to reach",
            "reach the campus", "where is the campus", "where is the college",
            "where is the institute", "campus map", "helpline",
        ),
        "Where is the campus located?",
        """
Reach CampusMate Institute:
• Address — Knowledge Park Road, Vijayawada 520008
• Phone — +91 866 000 1234
• Email — hello@campusmate.example
• Front desk — Administrative Block, 9 AM to 5 PM (Mon–Sat)
""",
        ("Admission process", "Office hours", "Campus location", "Courses offered"),
    ),
    "R09": _rule(
        "R09",
        "Admissions",
        "Eligibility, process, documents, and help desk.",
        (
            "admission", "admissions", "apply", "application", "eligibility",
            "eligible", "enroll", "enrollment", "enrol", "join", "joining",
            "documents",
        ),
        "What is the admission process?",
        """
Admissions for 2026–27:
• Eligibility — 10+2 with PCM and 60% aggregate for B.Tech
• Process — online application → entrance test → counselling → fee payment
• Documents — marksheets, ID proof, transfer certificate, passport photos
• Help desk — Administrative Block, Mon–Sat, 9 AM to 4 PM
""",
        ("Fee structure", "Courses offered", "Check eligibility", "Get scholarships"),
    ),
    "R10": _rule(
        "R10",
        "Courses & Departments",
        "B.Tech streams and postgraduate programs.",
        (
            "course", "courses", "branch", "branches", "department",
            "departments", "program", "programs", "programme", "programmes",
            "degree", "degrees", "b tech", "btech", "m tech", "mtech", "mba",
            "mca", "stream", "streams", "cse", "ece", "eee", "mechanical",
            "civil", "ai ml",
        ),
        "Which courses are offered?",
        """
Programs offered:
• B.Tech (4 years) — CSE, CSE (AI & ML), ECE, EEE, Mechanical
• PG (2 years) — M.Tech (CSE) and MBA
• Every semester includes lab work and a project-based component
• CSE and CSE (AI & ML) are the most popular streams
""",
        ("Fee structure", "Admission process", "Placement records", "Campus events"),
    ),
    "R11": _rule(
        "R11",
        "Results",
        "Result portal, revaluation, and transcripts.",
        (
            "result", "results", "marks", "mark", "grade", "grades", "cgpa",
            "gpa", "transcript", "transcripts", "marksheet", "marksheets",
            "revaluation", "revaluate",
        ),
        "When are the results announced?",
        """
Results and transcripts:
• Results are published on the student portal within 15 days of the last exam
• Check — Student Portal → Examination → Results
• Revaluation window — 7 days from the result date
• Transcript requests — Examination Cell, Admin Block, Room 104
""",
        ("Exam timetable", "Revaluation process", "Exam cell contact", "Library timings"),
    ),
    "R12": _rule(
        "R12",
        "Exams & Timetable",
        "Exam weeks, timetable, and hall tickets.",
        (
            "exam", "exams", "examination", "examinations", "timetable",
            "time table", "schedule", "datesheet", "date sheet", "midterm",
            "midterms", "internal", "internals", "hall ticket", "exam cell",
        ),
        "When is the exam timetable released?",
        """
Exam cell updates:
• Mid-semester exams — weeks 7 and 8 of each semester
• End-semester exams — weeks 15 and 16
• Timetable — posted on the notice board and portal 10 days before exams
• Carry your hall ticket and college ID to every exam
• Exam Cell — Administrative Block, Room 104 (Mon–Sat, 9 AM to 5 PM)
""",
        ("Exam timetable", "Check results", "Exam cell contact", "Library timings"),
    ),
    "R13": _rule(
        "R13",
        "Office Hours",
        "Office, class, and holiday timings.",
        (
            "office hours", "working hours", "hours", "hour", "timings",
            "timing", "open", "opens", "close", "closes", "closed", "holiday",
            "holidays", "what time",
        ),
        "What are the office hours?",
        """
Office and campus hours:
• Administrative offices — Mon–Fri 9 AM to 5 PM, Sat 9 AM to 1 PM
• Sunday and public holidays — closed
• Department offices and the Exam Cell follow the same schedule
• Classes — Mon–Fri, 9 AM to 4 PM
""",
        ("Contact details", "Admission process", "Exam timetable", "Library timings"),
    ),
    "R14": _rule(
        "R14",
        "Thanks",
        "A friendly acknowledgement.",
        (
            "thank you", "thank u", "thanks", "thank", "thx", "tysm",
            "appreciate it", "appreciate", "that helped", "very helpful",
            "helpful", "great job", "well done",
        ),
        "Thanks, that was helpful!",
        """
You're welcome! 😊 Ask me anything else about courses, fees, hostel, exams, or placements.
""",
        ("Courses offered", "Fee structure", "Hostel facilities", "Contact details"),
    ),
    "R15": _rule(
        "R15",
        "Help & Menu",
        "The full list of supported topics.",
        (
            "help", "menu", "options", "option", "what can you do",
            "what do you do", "how can you help", "topics", "features",
            "services", "show me options", "guide",
        ),
        "What can you do?",
        """
I can help with 17 campus topics:
• Scholarships, hostel, transport, library & placements
• Fees, admissions, courses, results & exams
• Contact details, office hours & campus events
• Greetings, thanks & goodbyes

Just ask in your own words — for example, "What is the fee for CSE?"
""",
        ("Admission process", "Fee structure", "Exam timetable", "Placement records"),
    ),
    "R16": _rule(
        "R16",
        "Greeting",
        "A warm hello and a quick tour of topics.",
        (
            "hi", "hii", "hiii", "hello", "helo", "hey", "heyy", "hi there",
            "hello there", "hey there", "good morning", "good afternoon",
            "good evening", "namaste", "vanakkam", "greetings", "yo",
        ),
        "Hello!",
        """
Hello! 👋 I'm CampusMate, your rule-based campus assistant.

Ask me about admissions, courses, fees, exams, hostel, placements, or type "help" to see every topic I can handle.
""",
        ("What can you do?", "Courses offered", "Fee structure", "Hostel facilities"),
    ),
    "R17": _rule(
        "R17",
        "Goodbye",
        "Ends the chat politely.",
        (
            "bye", "bye bye", "goodbye", "good bye", "see you", "see ya",
            "exit", "quit", "end chat", "close chat", "talk later",
            "good night",
        ),
        "Goodbye!",
        """
Goodbye and all the best! 👋 Type "hi" or refresh the page whenever you want to chat again.
""",
        ("What can you do?", "Courses offered", "Fee structure", "Contact details"),
    ),
    "R99": _rule(
        "R99",
        "Fallback",
        "Safe default when no rule matches.",
        (),
        "Who won the football match yesterday?",
        (
            "\nI don't have a rule for that yet. 🤔\n"
            "I'm rule-based, so I only answer topics I have been explicitly taught. "
            'Try one of the suggestions below or type "help" to see all 17 topics.\n'
        ),
        ("What can you do?", "Fee structure", "Hostel facilities", "Placement records"),
    ),
}

# Active rules, in the exact order they are evaluated by match_rule().
RULE_ORDER: tuple[str, ...] = tuple(rule_id for rule_id in RULES if rule_id != FALLBACK_RULE_ID)


# ---------------------------------------------------------------------------
# Text normalization and deterministic rule matching
# ---------------------------------------------------------------------------

_PUNCTUATION_RE = re.compile(r"[^\w\s]", flags=re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Lowercase text, remove punctuation, and collapse extra spaces.

    "  Where is the LIBRARY?! "  ->  "where is the library"
    """
    if not isinstance(text, str):
        return ""
    cleaned = unicodedata.normalize("NFKC", text).lower()
    cleaned = _PUNCTUATION_RE.sub(" ", cleaned)
    return _WHITESPACE_RE.sub(" ", cleaned).strip()


@cache
def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    # (?<!\w) and (?!\w) are whole-word boundaries. They stop "fee" from
    # matching inside "coffee", and "bus" from matching inside "business".
    return re.compile(rf"(?<!\w){re.escape(keyword)}(?!\w)")


def find_keyword(text: str, keywords: Iterable[str]) -> str | None:
    """Return the first whole-word/phrase keyword found in normalized text."""
    for keyword in keywords:
        if _keyword_pattern(keyword).search(text):
            return keyword
    return None


def match_rule(normalized: str) -> tuple[str, str | None]:
    """Pick one rule with an explicit if / elif / else chain.

    Rules are checked top to bottom and the first match wins. The walrus
    operator (:=) stores the matched keyword in `hit` so the trace can show it.
    """
    if (hit := find_keyword(normalized, RULES["R01"].triggers)) is not None:
        rule_id, matched_on = "R01", hit
    elif (hit := find_keyword(normalized, RULES["R02"].triggers)) is not None:
        rule_id, matched_on = "R02", hit
    elif (hit := find_keyword(normalized, RULES["R03"].triggers)) is not None:
        rule_id, matched_on = "R03", hit
    elif (hit := find_keyword(normalized, RULES["R04"].triggers)) is not None:
        rule_id, matched_on = "R04", hit
    elif (hit := find_keyword(normalized, RULES["R05"].triggers)) is not None:
        rule_id, matched_on = "R05", hit
    elif (hit := find_keyword(normalized, RULES["R06"].triggers)) is not None:
        rule_id, matched_on = "R06", hit
    elif (hit := find_keyword(normalized, RULES["R07"].triggers)) is not None:
        rule_id, matched_on = "R07", hit
    elif (hit := find_keyword(normalized, RULES["R08"].triggers)) is not None:
        rule_id, matched_on = "R08", hit
    elif (hit := find_keyword(normalized, RULES["R09"].triggers)) is not None:
        rule_id, matched_on = "R09", hit
    elif (hit := find_keyword(normalized, RULES["R10"].triggers)) is not None:
        rule_id, matched_on = "R10", hit
    elif (hit := find_keyword(normalized, RULES["R11"].triggers)) is not None:
        rule_id, matched_on = "R11", hit
    elif (hit := find_keyword(normalized, RULES["R12"].triggers)) is not None:
        rule_id, matched_on = "R12", hit
    elif (hit := find_keyword(normalized, RULES["R13"].triggers)) is not None:
        rule_id, matched_on = "R13", hit
    elif (hit := find_keyword(normalized, RULES["R14"].triggers)) is not None:
        rule_id, matched_on = "R14", hit
    elif (hit := find_keyword(normalized, RULES["R15"].triggers)) is not None:
        rule_id, matched_on = "R15", hit
    elif (hit := find_keyword(normalized, RULES["R16"].triggers)) is not None:
        rule_id, matched_on = "R16", hit
    elif (hit := find_keyword(normalized, RULES["R17"].triggers)) is not None:
        rule_id, matched_on = "R17", hit
    else:
        rule_id, matched_on = FALLBACK_RULE_ID, None

    return rule_id, matched_on


# ---------------------------------------------------------------------------
# Response model and public API
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RuleTrace:
    """A transparent record of how one reply was chosen."""

    raw_input: str
    normalized_input: str
    matched_on: str | None
    rules_checked: int
    total_rules: int
    why: str
    latency_ms: float


@dataclass(frozen=True)
class BotResponse:
    """The reply plus the evidence for why it was selected."""

    reply: str
    rule_id: str
    rule_name: str
    match_type: str
    matched_on: str | None
    suggestions: tuple[str, ...]
    is_fallback: bool
    trace: RuleTrace

    def to_dict(self) -> dict:
        """Convert to a JSON-friendly structure for the Flask API."""
        return {
            "reply": self.reply,
            "rule": {
                "id": self.rule_id,
                "name": self.rule_name,
                "type": self.match_type,
                "matchedOn": self.matched_on,
                "checked": self.trace.rules_checked,
                "totalRules": self.trace.total_rules,
            },
            "trace": {
                "rawInput": self.trace.raw_input,
                "normalizedInput": self.trace.normalized_input,
                "latencyMs": round(self.trace.latency_ms, 3),
                "why": self.trace.why,
            },
            "suggestions": list(self.suggestions),
            "isFallback": self.is_fallback,
        }


def get_response(user_input: str) -> BotResponse:
    """Return a deterministic rule-based reply for one user message."""
    raw = user_input if isinstance(user_input, str) else ""
    started = time.perf_counter()
    normalized = normalize(raw)
    total_rules = len(RULE_ORDER)

    if not normalized:
        rule_id = FALLBACK_RULE_ID
        matched_on = None
        reply = FALLBACK_EMPTY_REPLY
        checked = total_rules
        why = (
            "The input was empty after normalization, so there was nothing to match. "
            "CampusMate asks for a question instead of guessing."
        )
    else:
        rule_id, matched_on = match_rule(normalized)
        reply = RULES[rule_id].reply
        if rule_id == FALLBACK_RULE_ID:
            checked = total_rules
            why = (
                f"All {total_rules} rules were checked from top to bottom, but none matched. "
                "The fallback rule returns a safe reply instead of guessing."
            )
        else:
            checked = RULE_ORDER.index(rule_id) + 1
            why = (
                f'The normalized input contains the whole-word keyword "{matched_on}". '
                f"Rules are checked top to bottom, so {RULES[rule_id].name} fires "
                "before any later rule is checked."
            )

    latency_ms = (time.perf_counter() - started) * 1000
    rule = RULES[rule_id]
    trace = RuleTrace(
        raw_input=raw.strip(),
        normalized_input=normalized,
        matched_on=matched_on,
        rules_checked=checked,
        total_rules=total_rules,
        why=why,
        latency_ms=latency_ms,
    )
    return BotResponse(
        reply=reply,
        rule_id=rule.id,
        rule_name=rule.name,
        match_type="keyword" if matched_on is not None else "fallback",
        matched_on=matched_on,
        suggestions=rule.suggestions,
        is_fallback=rule_id == FALLBACK_RULE_ID,
        trace=trace,
    )


def list_rules() -> list[dict]:
    """Return rulebook metadata for the inspector / API."""
    ordered_ids = [*RULE_ORDER, FALLBACK_RULE_ID]
    return [
        {
            "id": RULES[rule_id].id,
            "name": RULES[rule_id].name,
            "description": RULES[rule_id].description,
            "triggers": list(RULES[rule_id].triggers),
            "samplePrompt": RULES[rule_id].sample_prompt,
            "isFallback": rule_id == FALLBACK_RULE_ID,
        }
        for rule_id in ordered_ids
    ]


# ---------------------------------------------------------------------------
# Command-line interface (no third-party packages required)
# ---------------------------------------------------------------------------

DEMO_SCRIPT: tuple[str, ...] = (
    "Hello!",
    "What scholarships are available?",
    "Tell me about the hostel facilities.",
    "What is the fee structure for CSE?",
    "When are the results announced?",
    "coffee",
    "Thanks, that was helpful!",
    "Goodbye!",
)

CLI_BANNER = """
============================================================
  CampusMate - Rule-Based Chatbot (Skill 1)
  Python if / elif logic - no ML, no external AI APIs
============================================================
Type a question and press Enter.
Commands: "rules" shows the rulebook, "exit" quits.
"""


def _configure_console() -> None:
    """Make Unicode output (rupee sign, emojis) safe on Windows consoles."""
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if hasattr(stream, "reconfigure") and encoding != "utf8":
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
            except (OSError, ValueError):
                pass


def _print_bot(response: BotResponse) -> None:
    print(f"\nCampusMate  [{response.rule_id} · {response.rule_name}]")
    for line in response.reply.splitlines():
        print(f"  {line}" if line else "")
    matched = f'keyword "{response.matched_on}"' if response.matched_on else "no match (fallback)"
    print(
        f"  └─ {matched} · checked {response.trace.rules_checked}/{response.trace.total_rules} rules"
        f" · {response.trace.latency_ms:.3f} ms"
    )
    if response.suggestions:
        print(f"  Try: {' | '.join(response.suggestions[:3])}")


def _print_rulebook() -> None:
    print("\nCampusMate rulebook (checked top to bottom; first match wins)")
    print("-" * 72)
    for rule in list_rules():
        kind = "default (fallback)" if rule["isFallback"] else "keyword rule"
        print(f"{rule['id']}  {rule['name']}  ({kind})")
        if rule["triggers"]:
            print(f"     triggers: {', '.join(rule['triggers'])}")
        print(f'     sample:   "{rule["samplePrompt"]}"')
    print("-" * 72)


def _run_demo() -> int:
    print("\nCampusMate guided demo -", len(DEMO_SCRIPT), "scripted messages")
    matched = 0
    fallbacks = 0
    for message in DEMO_SCRIPT:
        print(f"\nYou > {message}")
        response = get_response(message)
        _print_bot(response)
        if response.is_fallback:
            fallbacks += 1
        else:
            matched += 1
    print(f"\nDemo complete: {matched} rule matches, {fallbacks} fallback hit(s).")
    return 0


def _run_cli() -> int:
    print(CLI_BANNER)
    while True:
        try:
            message = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return 0

        if not message:
            print("  (Please type a message.)")
            continue
        if message.lower() == "rules":
            _print_rulebook()
            continue

        response = get_response(message)
        _print_bot(response)
        if response.rule_id == "R17":
            return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chatbot.py",
        description="CampusMate - a rule-based college helpdesk chatbot (Skill 1).",
    )
    parser.add_argument("--demo", action="store_true", help="run a scripted showcase conversation and exit")
    parser.add_argument("--rules", action="store_true", help="print every rule and exit")
    parser.add_argument("--version", action="version", version=f"CampusMate {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    _configure_console()
    args = build_parser().parse_args(argv)
    if args.rules:
        _print_rulebook()
        return 0
    if args.demo:
        return _run_demo()
    return _run_cli()


if __name__ == "__main__":
    raise SystemExit(main())


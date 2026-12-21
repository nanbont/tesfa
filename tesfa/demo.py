"""Scripted replies for demo mode (provider "mock"), so Tesfa runs with no API key.

Demo mode shows the interface and runs the tests. It does not judge for real:
the scores are fixed and only the quotes come from what you said.
"""

import json

from .partner import END_TOKEN


def partner_replies(scenario: dict) -> list[str]:
    qs = scenario["questions"]
    replies = [f"Hello, I'm {scenario['partner']['name']}. Thanks for coming. {qs[0]}"]
    replies += qs[1:]
    replies.append(f"Thank you, that's everything from my side. {END_TOKEN}")
    return replies


def prep_reply(scenario: dict) -> str:
    p = scenario["partner"]
    interview = scenario.get("kind") == "interview"
    return json.dumps({
        "context": {
            "who": f"{p['name']}: {p['role']}. {p['mood']}",
            "where": "A job interview: they want evidence that you can do the role." if interview
                     else "A short, formal conversation where time is limited.",
            "what_else": "Demo mode: with a model connected, this reads your CV and the job ad." if interview
                         else "Demo mode: with a model connected, this reads your situation.",
        },
        "likely_questions": scenario["questions"][:5],
        "talking_points": ["Lead with your main point, then one example.",
                           "Use one concrete project or fact from your own experience.",
                           "Link what you say to what the other person needs.",
                           "End with a clear next step or question."],
        "watch_out": ["Long introductions before the main point.", "General claims with no example.",
                      "Apologising more than once."],
        "prepare_with": ["Say your two main stories out loud and time them (about 1 minute each).",
                         "Practise this conversation here twice and compare the two attempts."],
    })


def custom_reply(situation: str, other_person: str, goal: str) -> str:
    return json.dumps({
        "title": "My conversation",
        "partner": {"name": "Alex", "gender": "male", "role": other_person or "The other person", "mood": "Polite but busy."},
        "user_role": "the person who described the situation",
        "questions": ["Hello, what can I do for you?", "Why is this important to you?",
                      "What exactly are you asking me for?", "What will you do differently next time?"],
    })


def judge_reply(scenario: dict, transcript: list[dict]) -> str:
    said = [t["text"] for t in transcript if t["speaker"] == "user"] or [""]
    scores = [{"criterion": c["id"], "score": 3, "quote": " ".join(said[i % len(said)].split()[:12]),
               "label": "general_rule" if i % 2 == 0 else "depends_on_context",
               "tip": "Demo mode: connect a model to get real feedback on this criterion.",
               "source": (c.get("sources") or [""])[0]}
              for i, c in enumerate(scenario["rubric"])]
    return json.dumps({"scores": scores, "phrases": ["My part was to..., and as a result...",
                                                     "What matters most for you here is..., so I suggest..."]})

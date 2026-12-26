"""Scenarios: who the other person is, what they will ask, and how you are scored.

Interview scenarios are fixed JSON files in scenarios/. A custom scenario is
built from the user's own description ("a meeting with my professor") and has
the same shape, so the rest of the app treats both the same way.
"""

import json
from pathlib import Path

from . import languages
from .llm import ChatModel, ModelUnavailable, chat_json

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios"
REQUIRED_KEYS = {"id", "title", "partner", "goal", "questions", "rubric"}

# Rubric for scenarios people create themselves. "Fits the person" is the one
# that depends most on context, which is the point of practising it.
CUSTOM_RUBRIC = [
    {"id": "goal", "name": "Works toward your goal", "description": "1: the goal is lost. 3: the goal is mentioned but not pursued. 5: every turn moves toward the goal."},
    {"id": "clear", "name": "Clear and structured", "description": "1: hard to follow. 3: understandable with some effort. 5: easy to follow, main point first."},
    {"id": "fits_person", "name": "Fits the person and the situation", "description": "1: tone or content wrong for this person. 3: acceptable but generic. 5: clearly adapted to who they are and the situation."},
    {"id": "specific", "name": "Specific and concrete", "description": "1: only general statements. 3: one concrete detail or proposal. 5: concrete details, examples or next steps."},
]


def check(data: dict, name: str = "scenario") -> dict:
    missing = REQUIRED_KEYS - data.keys()
    if missing:
        raise ValueError(f"{name} is missing: {', '.join(sorted(missing))}")
    if not data["questions"]:
        raise ValueError(f"{name} has no questions")
    ids = [c["id"] for c in data["rubric"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{name} has duplicate rubric ids")
    return data


def load_interviews(folder: Path = SCENARIO_DIR) -> dict[str, dict]:
    """The ready-made interview types, keyed by id, in a fixed order."""
    order = ["hr_screening", "behavioural", "classic_questions", "one_way_ai"]
    items = [check(json.loads(p.read_text(encoding="utf-8")), p.name) for p in Path(folder).glob("*.json")]
    items.sort(key=lambda s: order.index(s["id"]) if s["id"] in order else 99)
    return {s["id"]: s for s in items}


def with_context(scenario: dict, cv: str = "", job_ad: str = "", language: str = "en") -> dict:
    """Attach the user's CV, job ad and conversation language to an interview scenario (a copy)."""
    return {**scenario, "cv": cv.strip(), "job_ad": job_ad.strip(), "language": language}


def build_custom(situation: str, other_person: str, goal: str, feeling: str, model: ChatModel,
                 language: str = "en") -> dict:
    """Turn the user's description into a scenario the partner can play."""
    prompt = f"""A user wants to practise a real conversation. Design the practice scenario.

The user wrote this in the first person: "I", "me" and "my" mean the USER.
Situation: {situation}
The other person: {other_person}
The user's goal: {goal}
How the user feels about it: {feeling or "not said"}

An AI will play THE OTHER PERSON, not the user. The user starts the topic and wants the goal above.
The user's feeling is private: the other person does not know it, so never let them mention or guess it
("you seem worried", "you seemed to have something on your mind"). Use it only to choose a fair level of difficulty.
{languages.rule(language, "the title, the role, the mood, the user_role and the questions")}

Return ONLY JSON:
{{"title": "<short title>",
  "partner": {{"name": "<a first name>", "gender": "male" or "female", "role": "<who the OTHER person is, one line>", "mood": "<how they behave, realistic, one line>"}},
  "user_role": "<who the user is in this conversation, one line, e.g. a student who missed a deadline>",
  "questions": ["<4 things THE OTHER PERSON would realistically say or ask in reaction to the user, in order, each one sentence. Never the user's own request. The first one only greets the user or asks what they need.>"]}}"""
    data, _ = chat_json(model, [{"role": "user", "content": prompt}])
    partner = data.get("partner") or {}
    if not data.get("questions") or not all(partner.get(k) for k in ("name", "role", "mood")):
        raise ModelUnavailable("The model returned an incomplete scenario.")
    if partner.get("gender") not in ("male", "female"):
        partner["gender"] = "neutral"
    partner["avatar"] = partner["gender"] if partner["gender"] != "neutral" else "system"
    scenario = {
        "id": "custom",
        "kind": "custom",
        "title": data.get("title") or "My scenario",
        "tag": "My scenario",
        "description": situation,
        "partner": partner,
        "goal": goal,
        "situation": situation,
        "user_role": str(data.get("user_role") or "the person who described the situation"),
        "questions": data["questions"][:6],
        "rubric": CUSTOM_RUBRIC,
        "language": language,
    }
    return check(scenario, "custom scenario")

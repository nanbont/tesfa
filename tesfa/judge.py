"""The judge: scores the user's side of a finished conversation on a fixed rubric.

A separate model call from the partner, at temperature 0, so the partner can
stay in role and the scores stay consistent. Every score must quote the
user's own words; quotes not found in the transcript are flagged.
Each tip is labelled "general rule" or "depends on context".
"""

import re

from .llm import ChatModel, extract_json

LABELS = {"general_rule", "depends_on_context"}

RULES = """Scoring rules:
- Score only what the user said. Do not reward what you think they meant.
- An empty, "I don't know" or off-topic answer scores 1 on every criterion.
- Order does not matter. Score whether something is present and clear.
- Do NOT score grammar, spelling, accent or fluency, unless it stops the meaning from being understood. Many users speak a second language.
- Score each criterion on its own."""


def build_prompt(scenario: dict, transcript: list[dict]) -> list[dict]:
    rubric = "\n".join(f"- {c['id']} ({c['name']}): {c['description']}" for c in scenario["rubric"])
    context = ""
    if scenario.get("cv"):
        context += f"\nUSER'S CV:\n{scenario['cv']}\n"
    if scenario.get("job_ad"):
        context += f"\nJOB AD:\n{scenario['job_ad']}\n"
    if scenario.get("situation"):
        context += f"\nSITUATION:\n{scenario['situation']}\n"
    convo = "\n".join(f"{'PARTNER' if t['speaker'] == 'partner' else 'USER'}: {t['text']}" for t in transcript)
    system = f"""You are a strict, fair communication coach. You score the USER only.
Conversation: {scenario['title']}. The user's goal: {scenario['goal']}
{context}
Rubric (1 = poor, 5 = excellent; 2 and 4 sit between):
{rubric}

{RULES}

Return ONLY JSON:
{{"scores": [{{"criterion": "<rubric id>", "score": <1-5>, "quote": "<words copied exactly from a USER turn>",
              "label": "general_rule" or "depends_on_context", "tip": "<one concrete, short improvement>"}}],
  "phrases": ["<up to 3 short phrases the user could say next time>"]}}

- One entry per rubric id. "quote" must be copied word for word from the user.
- label "general_rule" when the tip holds almost everywhere; "depends_on_context" when it depends on the person, culture, company or situation."""
    return [{"role": "system", "content": system}, {"role": "user", "content": f"Transcript:\n{convo}"}]


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", s.lower())).strip()


def validate(result: dict, scenario: dict, transcript: list[dict]) -> dict:
    """Check the judge's output against the rubric and the transcript."""
    by_id = {s.get("criterion"): s for s in result.get("scores", [])}
    said = _norm(" ".join(t["text"] for t in transcript if t["speaker"] == "user"))
    scores, problems = [], []
    for c in scenario["rubric"]:
        s = by_id.get(c["id"])
        if s is None:
            problems.append(f"missing criterion {c['id']}")
            continue
        try:
            score = int(s.get("score", 0))
        except (TypeError, ValueError):
            score = 0
        if not 1 <= score <= 5:
            problems.append(f"{c['id']}: score {score} out of range")
            score = max(1, min(5, score))
        quote = str(s.get("quote", "")).strip().strip('"“”')
        found = bool(quote) and _norm(quote) in said
        if not found:
            problems.append(f"{c['id']}: quote not found in transcript")
        scores.append({"criterion": c["id"], "name": c["name"], "score": score, "quote": quote, "quote_found": found,
                       "label": s.get("label") if s.get("label") in LABELS else "general_rule",
                       "tip": str(s.get("tip", "")).strip()})
    return {"scores": scores, "phrases": [str(p) for p in result.get("phrases", [])][:3], "problems": problems}


def judge(scenario: dict, transcript: list[dict], model: ChatModel) -> dict:
    raw = model.chat(build_prompt(scenario, transcript))
    result = validate(extract_json(raw), scenario, transcript)
    result["raw"] = raw
    return result

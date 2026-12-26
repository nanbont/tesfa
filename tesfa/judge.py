"""The judge: scores the user's side of a finished conversation on a fixed rubric.

A separate model call from the partner, at temperature 0, so the partner can
stay in role and the scores stay consistent. Every score must quote the
user's own words; quotes not found in the transcript are flagged.
Each tip is labelled "general rule" or "depends on context".

Fairness: grammar, accent and fluency are not scored, because many users speak
a second language. Filler sounds ("uh", "um") are removed from the user's
answers before the judge sees them, and any tip that still talks about
fluency is flagged, so the evaluation can count how often that happens.

Tips are grounded in the knowledge base (course slides and official career
guides): the judge sees the relevant passages and names the one each tip uses.
"""

import os
import re

from . import languages
from .knowledge import KnowledgeBase, select_for_conversation
from .llm import ChatModel, ModelUnavailable, chat_json

LABELS = {"general_rule", "depends_on_context"}

RULES = """Scoring rules:
- Score only what the user said. Do not reward what you think they meant.
- An empty, "I don't know" or off-topic answer scores 1 on every criterion.
- Order does not matter. Score whether something is present and clear.
- Do NOT score grammar, spelling, accent or fluency, unless it stops the meaning from being understood. Many users speak a second language.
  The answers were spoken and written down by speech recognition: repeated words, false starts and odd words are normal speech
  or recognition errors. Never lower a score for them and never mention them in a tip, also not under "concise".
  "Concise" is about content: staying on the question and not adding unrelated detail.
- Score each criterion on its own, over ALL the user's answers. A weak or vague answer pulls the score down:
  a 5 means every relevant answer meets the criterion, not only the best one. Quote the answer that decided the score.
- The score and the tip must agree. If your tip names something missing or weak for this criterion, the score is at most 4.
  Give 5 only when nothing important is missing; then the tip says what to keep doing.
- Base each tip on one of the COACHING SOURCES when one fits, and give its id in "source". Use "" when none fits.
  Do not invent rules that contradict the sources."""

# Judge v2 (phase 12): the evaluation and a student tester both found v1 too generous
# (it gave 4 to ordinary answers). These anchors make the scale explicit.
STRICT_ANCHORS = """
How to use the scale (follow it strictly):
- 3 is the normal score for an ordinary answer: it answers the question, but stays general.
- 4 needs at least one concrete, checkable detail (a project, a tool, a number, a result) in EVERY relevant answer.
- 5 is rare: every relevant answer is specific, well structured and clearly fits the job or the goal.
- A general claim without an example ("I work hard", "I pay attention to detail") scores at most 3 for details.
- An answer of a few words, a "thank you", or an answer that does not answer the question scores at most 2
  on every criterion it touches. Several such answers score 1."""


def judge_version() -> str:
    return os.getenv("JUDGE_VERSION", "2").strip() or "2"


def rules(version: str | None = None) -> str:
    return RULES + (STRICT_ANCHORS if (version or judge_version()) == "2" else "")


def build_prompt(scenario: dict, transcript: list[dict], sources: str = "", version: str | None = None) -> list[dict]:
    rubric = "\n".join(f"- {c['id']} ({c['name']}): {c['description']}" for c in scenario["rubric"])
    context = ""
    if scenario.get("cv"):
        context += f"\nUSER'S CV:\n{scenario['cv']}\n"
    if scenario.get("job_ad"):
        context += f"\nJOB AD:\n{scenario['job_ad']}\n"
    if scenario.get("situation"):
        if scenario.get("kind") == "custom":
            p = scenario["partner"]
            context += (f"\nSITUATION (written by the user; \"I\" means the USER):\n{scenario['situation']}\n"
                        f"ROLES: the USER is {scenario.get('user_role', 'the person who wrote the situation')}. "
                        f"The PARTNER is {p['name']}, {p['role']}.\n")
        else:
            context += f"\nSITUATION:\n{scenario['situation']}\n"
    convo = "\n".join(f"{'PARTNER' if t['speaker'] == 'partner' else 'USER'}: {t['text']}" for t in transcript)
    system = f"""You are a strict, fair communication coach. You score the USER only.
Conversation: {scenario['title']}. The user's goal: {scenario['goal']}
{context}
Rubric (1 = poor, 5 = excellent; 2 and 4 sit between):
{rubric}

COACHING SOURCES (from the course slides and official career guides):
{sources or "(none)"}

{rules(version)}

Return ONLY JSON:
{{"scores": [{{"criterion": "<rubric id>", "score": <1-5>, "quote": "<words copied exactly from a USER turn>",
              "label": "general_rule" or "depends_on_context", "tip": "<one concrete, short improvement>",
              "source": "<id of the coaching source the tip is based on, or empty>"}}],
  "phrases": ["<up to 3 short phrases the user could say next time, built only from facts the user said or that are in the CV; add no new results or actions>"]}}

- One entry per rubric id. "quote" must be copied word for word from the user.
- {languages.rule(scenario.get("language"), "the tips and the phrases") or "Write the tips and phrases in English."} Quotes stay exactly as the user said them.
- {languages.PLAIN}
- label "general_rule" when the tip holds almost everywhere; "depends_on_context" when it depends on the person, culture, company or situation."""
    return [{"role": "system", "content": system}, {"role": "user", "content": f"Transcript:\n{convo}"}]


FILLERS = re.compile(r"(?<![\w'])(?:u+h+m*|u+m+|e+r+m+|e+h+m*|h+m+)(?![\w'])[,.]?\s*", re.I)
FLUENCY_TIP = re.compile(r"\b(u+h+|u+m+|filler\w*|grammar\w*|accent\w*|pronunciation|fluen\w*|hesitat\w*|stutter\w*)\b", re.I)


def without_fillers(transcript: list[dict]) -> list[dict]:
    """The user's answers without filler sounds, so they cannot affect the scores. The partner's lines stay as they are."""
    cleaned = []
    for t in transcript:
        if t["speaker"] == "user":
            text = re.sub(r"\s{2,}", " ", FILLERS.sub("", t["text"])).strip()
            t = {**t, "text": text[:1].upper() + text[1:] if text else text}
        cleaned.append(t)
    return cleaned


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", s.lower())).strip()


IMPROVE = re.compile(r"\b(add|include|missing|lacks?|could|should|try|next time|instead|make sure|be more|more specific|clearer|consider)\b", re.I)
KEEP = re.compile(r"\b(keep|continue|well done|good job|already)\b", re.I)


def tip_disagrees(score: int, tip: str) -> bool:
    """A 5 with a tip that asks for a change, or a 1-2 with a tip that only praises."""
    if score == 5:
        return bool(IMPROVE.search(tip)) and not KEEP.search(tip)
    if score <= 2:
        return bool(KEEP.search(tip)) and not IMPROVE.search(tip)
    return False


def validate(result: dict, scenario: dict, transcript: list[dict], allowed_sources: set[str] | None = None) -> dict:
    """Check the judge's output against the rubric, the transcript and the coaching sources."""
    by_id = {s.get("criterion"): s for s in result.get("scores", [])}
    said = _norm(" ".join(t["text"] for t in transcript if t["speaker"] == "user"))
    scores, problems = [], []
    for c in scenario["rubric"]:
        s = by_id.get(c["id"])
        if s is None:
            problems.append(f"missing criterion {c['id']}")
            continue
        m = re.search(r"\d+(?:\.\d+)?", str(s.get("score", "")))  # also reads "4/5" or "3.5"
        score = round(float(m.group())) if m else 0
        if not 1 <= score <= 5:
            problems.append(f"{c['id']}: score {score} out of range")
            score = max(1, min(5, score))
        quote = str(s.get("quote", "")).strip().strip('"“”')
        found = bool(quote) and _norm(quote) in said
        if not found:
            problems.append(f"{c['id']}: quote not found in transcript")
        tip = languages.plain(str(s.get("tip", "")).strip())
        source = str(s.get("source", "")).strip().strip("[]")
        if source and allowed_sources is not None and source not in allowed_sources:
            problems.append(f"{c['id']}: unknown source {source}")
            source = ""
        if FLUENCY_TIP.search(tip):
            problems.append(f"{c['id']}: tip talks about fluency or grammar")
        agrees = not tip_disagrees(score, tip)
        model_score = score
        if not agrees:
            problems.append(f"{c['id']}: score {score} does not match the tip")
            if score == 5:  # a 5 cannot come with a request to change something: cap it, and keep the original
                score = 4
        scores.append({"criterion": c["id"], "name": c["name"], "score": score, "model_score": model_score, "quote": quote, "quote_found": found,
                       "label": s.get("label") if s.get("label") in LABELS else "general_rule",
                       "tip": tip, "source": source, "score_tip_agree": agrees,
                       "fluency_tip": bool(FLUENCY_TIP.search(tip))})
    return {"scores": scores, "phrases": [languages.plain(str(p)) for p in languages.as_list(result.get("phrases")) if p][:3], "problems": problems}


def judge(scenario: dict, transcript: list[dict], model: ChatModel, kb: KnowledgeBase | None = None,
          clean_fillers: bool = True, version: str | None = None) -> dict:
    """clean_fillers=False is only for the fairness test, to measure what the cleaning changes."""
    if clean_fillers:
        transcript = without_fillers(transcript)
    passages = select_for_conversation(kb, scenario, transcript) if kb else []
    sources = kb.as_prompt(passages) if kb else ""
    data, raw = chat_json(model, build_prompt(scenario, transcript, sources, version))
    result = validate(data, scenario, transcript, {p["id"] for p in passages} if kb else None)
    if not result["scores"]:  # no criterion could be read: treat it like a busy model, so the user can try again
        raise ModelUnavailable("The judge returned no scores for this rubric.")
    result["sources"] = {p["id"]: kb.source_label(p) for p in passages} if kb else {}
    result["raw"] = raw
    return result

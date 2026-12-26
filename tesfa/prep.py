"""The prep sheet: what to expect and how to handle it, before you practise.

It starts with three questions about the context (who is this person, where
are we, what else is happening). They come from the author's critical review
of a body-language podcast: the same cue can mean different things in
different contexts, so good communication starts by reading the context.
"""

from . import languages
from .knowledge import KnowledgeBase, select_for_conversation
from .llm import ChatModel, ModelUnavailable, chat_json


def build_prompt(scenario: dict, sources: str = "") -> str:
    context = ""
    if scenario.get("cv"):
        context += f"\nCANDIDATE CV:\n{scenario['cv']}\n"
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
    partner = scenario["partner"]
    return f"""You help someone prepare for a real conversation: {scenario['title']}.
The other person: {partner['name']}, {partner['role']}. {partner['mood']}
The user's goal: {scenario['goal']}
{context}
Return ONLY JSON:
{{"context": {{"who": "<who this person is and what they care about, 1-2 sentences>",
               "where": "<the setting and what is expected in it, 1-2 sentences>",
               "what_else": "<pressures or details that change how to communicate, 1-2 sentences>"}},
  "likely_questions": ["<5 things this person will probably ask or say, tailored to the CV, job ad or situation>"],
  "talking_points": ["<4 concrete points the user should make, using ONLY facts that are written in the CV or the situation; where a detail would help but is not given, write (add your own example) instead of inventing it>"],
  "watch_out": ["<3 short warnings: things that would hurt in this context>"],
  "prepare_with": ["<2-4 concrete ways or tools to prepare, e.g. if the job ad suggests a coding interview: practise timed problems on a coding-practice site and explain your thinking out loud; no web links>"]}}

In an interview in Croatian or Italian, write the likely questions the way the interviewer will ask them: formally
(Croatian Vi, Vas, Vam; Italian Lei), as in a real interview. Address the user in the other parts informally.
Base everything on the information given. Do not invent facts about the user: no results, numbers, methods or qualities
that the CV or the situation does not state. The user must be able to say every talking point truthfully.
{languages.rule(scenario.get("language"), "every text value (keep the JSON keys in English)")}
{languages.PLAIN}
Where they fit, follow these COACHING SOURCES (course slides and official career guides):
{sources or "(none)"}"""


def make_prep_sheet(scenario: dict, model: ChatModel, kb: KnowledgeBase | None = None) -> dict:
    passages = select_for_conversation(kb, scenario, k=4)[:4] if kb else []
    sources = kb.as_prompt(passages) if kb else ""
    data, _ = chat_json(model, [{"role": "user", "content": build_prompt(scenario, sources)}])
    if not data.get("likely_questions"):
        raise ModelUnavailable("The prep sheet came back empty.")
    ctx = data.get("context") if isinstance(data.get("context"), dict) else {}
    return {
        "context": {k: languages.plain(str(ctx.get(k, ""))) for k in ("who", "where", "what_else")},
        "likely_questions": [languages.plain(str(x)) for x in languages.as_list(data.get("likely_questions"))][:6],
        "talking_points": [languages.plain(str(x)) for x in languages.as_list(data.get("talking_points"))][:5],
        "watch_out": [languages.plain(str(x)) for x in languages.as_list(data.get("watch_out"))][:4],
        "prepare_with": [languages.plain(str(x)) for x in languages.as_list(data.get("prepare_with"))][:4],
        # shown as they are, so the user can see exactly where the advice comes from
        "guides": [{"id": p["id"], "title": p["title"], "text": p["text"], "kind": p["kind"],
                    "source": kb.source_label(p)} for p in passages[:3]] if kb else [],
    }

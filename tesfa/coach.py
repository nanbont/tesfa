"""Ask the coach: short questions about interviews and CVs, answered from the knowledge base.

This follows the hybrid design from the course material on Streamlit chatbots:
  1. search the knowledge base;
  2. if a passage is relevant enough, the model writes the answer from those
     passages only, and the sources are shown;
  3. if nothing is relevant, the model may give general advice, clearly
     labelled as not coming from the course or official sources.
In demo mode (no model), step 2 shows the passage itself and step 3 says
honestly that the guide has no answer.
"""
import re

from . import languages, ui_text
from .knowledge import KnowledgeBase, is_relevant
from .llm import ChatModel

SCOPE = "job interviews, CVs, LinkedIn, application letters and other workplace conversations"

# Shown when a question is off topic, in the language of the conversation.
REFUSAL = {
    "en": "Tesfa only helps with job interviews, CVs, LinkedIn, application letters and other workplace conversations.",
    "hr": "Tesfa pomaže samo s razgovorima za posao, životopisima, LinkedInom, molbama za posao i drugim razgovorima na poslu.",
    "it": "Tesfa aiuta solo con colloqui di lavoro, CV, LinkedIn, lettere di presentazione e altre conversazioni di lavoro.",
}


def find(kb: KnowledgeBase, question: str, k: int = 3) -> list:
    hits = kb.search(question, k=k)
    if not hits or not is_relevant(hits[0]):
        return []
    # keep the passages that are related in their own right, or at least half as strong a keyword match as the best one
    return [h for h in hits if is_relevant(h) or (hits[0].score and h.score >= hits[0].score / 2)]


def grounded_prompt(question: str, kb: KnowledgeBase, passages: list[dict], language: str = "en") -> list[dict]:
    return [{"role": "system", "content": f"""You are Tesfa's coach for students preparing for {SCOPE}.
Answer ONLY from the SOURCES below. Every sentence and every bullet point must say something that one of the SOURCES says.
Do not add your own advice or general knowledge. In particular, do not add numbers, amounts, tools, websites,
companies, countries or cultural claims that the SOURCES do not mention. You may repeat words from the question
(for example the name of a country or a website), but give no advice about them beyond what the SOURCES say.
If a point is not in the SOURCES, leave it out. A short answer is better than an answer with invented points.
Write 2 to 5 short sentences in plain English, then 2 or 3 bullet points the student can act on.
{languages.PLAIN}
Put the id of the source you used in square brackets after each point, for example [K01]. Use only the id
of the source that really says that point.
If the sources only partly answer the question, say in one sentence what they do not cover.
If the question is clearly not about {SCOPE} at all (for example the weather, sport or a recipe), reply with exactly one word: OUT_OF_SCOPE
{languages.rule(language, "your answer")}

SOURCES:
{kb.as_prompt(passages)}"""},
            {"role": "user", "content": question}]


def general_prompt(question: str, language: str = "en") -> list[dict]:
    return [{"role": "system", "content": f"""You are Tesfa's coach for students preparing for {SCOPE}.
The course sources do not cover this question. If it is about {SCOPE}, give short, practical, general advice
(at most 5 sentences) and do not state facts about specific companies, laws, prices or dates.
If it is about something else, reply with exactly one word: OUT_OF_SCOPE
{languages.rule(language, "any other answer")}"""},
            {"role": "user", "content": question}]


NUMBER_WORDS = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
                "eight": "8", "nine": "9", "ten": "10", "a week": "1 week", "a month": "1 month", "a day": "1 day"}
_AMOUNT = re.compile(r"\b(\d+(?:[.,]\d+)?\s*(?:%|percent|minutes?|hours?|days?|weeks?|months?|years?|pages?|euros?|seconds?)?)\b"
                     r"|\b(?:a|one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:minutes?|hours?|days?|weeks?|months?|years?|pages?)\b",
                     re.IGNORECASE)


def _amounts(text: str) -> set[str]:
    """Numbers and durations in a text, written the same way ("two pages" and "2 pages" both give "2 page")."""
    found = set()
    for m in _AMOUNT.finditer(text):
        a = m.group(0).lower()
        for word, digit in NUMBER_WORDS.items():
            a = re.sub(rf"\b{word}\b", digit, a)
        found.add(re.sub(r"s\b", "", re.sub(r"\s+", " ", a)).strip())
    return found


def without_invented_amounts(text: str, sources: str) -> str:
    """Remove sentences and bullet points with a number or duration that no source (or the question) contains.
    The prompt already forbids this; this check catches what the model adds anyway (for example "wait a week")."""
    allowed = _amounts(sources)
    keep = []
    for line in text.split("\n"):
        parts = re.split(r"(?<=[.!?])\s+", line)
        kept = [x for x in parts if _amounts(re.sub(r"\[[A-Z]?\d+\]|\bK\d+\b", "", x)) <= allowed]
        if line.strip() and not kept:
            continue
        keep.append(" ".join(kept) if len(parts) > 1 or kept else line)
    return "\n".join(keep).strip()


def answer(question: str, kb: KnowledgeBase, model: ChatModel | None, language: str = "en") -> dict:
    """Returns {"mode": "sources" | "general" | "out_of_scope" | "none", "text": str, "passages": [passage, ...]}."""
    hits = find(kb, question)
    passages = [h.passage for h in hits]
    if passages:
        if model is None:
            return {"mode": "sources", "text": passages[0]["text"], "passages": passages}
        text = model.chat(grounded_prompt(question, kb, passages, language))
        if "OUT_OF_SCOPE" in text:  # a common word matched a passage, but the question is about something else
            return {"mode": "out_of_scope", "text": REFUSAL.get(language or "en", REFUSAL["en"]), "passages": []}
        text = without_invented_amounts(text, question + " " + " ".join(p["title"] + " " + p["text"] for p in passages))
        return {"mode": "sources", "text": languages.plain(text), "passages": passages}
    if model is None:
        return {"mode": "none", "text": ui_text.t(language, "nothing_yet"), "passages": []}
    text = model.chat(general_prompt(question, language))
    if "OUT_OF_SCOPE" in text or "only helps with" in text.lower():
        return {"mode": "out_of_scope", "text": REFUSAL.get(language or "en", REFUSAL["en"]), "passages": []}
    return {"mode": "general", "text": languages.plain(text), "passages": []}

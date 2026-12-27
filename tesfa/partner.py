"""The conversation partner: plays the interviewer (or the other person) and stays in role."""

import difflib
import re

from . import languages
from .llm import ChatModel

END_TOKEN = "[END]"
MAX_FOLLOW_UPS = 2  # extra questions allowed in one conversation, on top of the main points
CLOSE_NOTE = (f"(Note from the system, not from the user: time is up. Do not ask anything else. "
              f"Thank the user and close the conversation in one sentence, then write {END_TOKEN}.)")


ACKNOWLEDGE = {"en": "Thank you.", "hr": "Hvala.", "it": "Grazie."}

ORDINALS = {
    "en": ["First question", "Second question", "Third question", "Fourth question", "Fifth question", "Sixth question"],
    "hr": ["Prvo pitanje", "Drugo pitanje", "Treće pitanje", "Četvrto pitanje", "Peto pitanje", "Šesto pitanje"],
    "it": ["Prima domanda", "Seconda domanda", "Terza domanda", "Quarta domanda", "Quinta domanda", "Sesta domanda"],
}
LAST_QUESTION = {"en": "Last question", "hr": "Zadnje pitanje", "it": "Ultima domanda"}


def question_label(k: int, n: int, lang: str = "en") -> str:
    """How a one-way interview introduces question k (0-based) of n, the way it is said aloud."""
    if k == n - 1 and n > 1:
        return LAST_QUESTION.get(lang, LAST_QUESTION["en"])
    words = ORDINALS.get(lang, ORDINALS["en"])
    return words[k] if k < len(words) else f"{k + 1}."


def main_questions(scenario: dict) -> list[str]:
    """The main questions in the conversation's language: written translations when the scenario has them,
    so the model does not translate them on the fly (it once turned "Do you have any questions for me?"
    into "Do I still have a question for you?" in Croatian)."""
    local = (scenario.get("questions_local") or {}).get(scenario.get("language", "en"))
    return local if local and len(local) == len(scenario["questions"]) else scenario["questions"]


_FILLER_WORDS = set("""a an the and or but to of in on at for with about me you your yours i my we our us is are was were be
do did does what which who how when where why that this it its can could would will tell time please so then
ti te se je su da li u na za s sa o od do mi vi vas vam vaš što kako kada gdje koji koja koje
il lo la le gli un una di da del della in su per con mi lei suo sua che come quando dove quale""".split())


def _content_words(text: str) -> set[str]:
    """The words that carry the meaning of a question, cut to five letters so small changes still match."""
    return {w[:5] for w in re.findall(r"[^\W\d_]+", text.lower()) if len(w) > 2 and w not in _FILLER_WORDS}


def asks_main_point(reply: str, scenario: dict) -> int | None:
    """Which main point the reply asks (index), or None if it asks something else, such as a follow-up.

    The interviewer adapts the wording to the CV, so a point counts as asked when the last sentences of
    the reply contain at least half of the point's meaningful words."""
    tail = " ".join(re.split(r"(?<=[.!?])\s+", reply.strip())[-2:])
    said = _content_words(tail)
    best, best_share = None, 0.0
    for wording in (scenario["questions"], main_questions(scenario)):
        for i, q in enumerate(wording):
            words = _content_words(q)
            share = len(words & said) / len(words) if words else 0.0
            if share > best_share:
                best, best_share = i, share
    return best if best_share >= 0.5 else None


def speak_only(scenario: dict) -> str:
    lang = scenario.get("language", "en")
    if lang == "en":
        return ""
    name = languages.get(lang)["name"]
    if main_questions(scenario) is not scenario["questions"]:
        return f"- Speak ONLY {name}, the whole time, even if the user switches language. Ask the main points as they are written above."
    return f"- Speak ONLY {name}, the whole time, even if the user switches language. The main points above are in English: say them in {name}."


def build_system_prompt(scenario: dict) -> str:
    p = scenario["partner"]
    points = "\n".join(f"- {q}" for q in main_questions(scenario))  # no numbers: a model may read them aloud
    if scenario.get("follow_ups", True):
        follow = "If an answer is vague or misses the point, ask ONE short follow-up before moving on."
    else:
        follow = "Never ask follow-up questions and never react to answers."
    context = ""
    if scenario.get("cv"):
        context += f"\nThe candidate's CV:\n{scenario['cv']}\n"
    if scenario.get("job_ad"):
        context += f"\nThe job ad you are hiring for:\n{scenario['job_ad']}\n"
    if scenario.get("situation"):
        if scenario.get("kind") == "custom":
            context += (f"\nThe situation, as the user described it (\"I\" in this text is the USER, not you):\n"
                        f"{scenario['situation']}\n"
                        f"\nThe user is {scenario.get('user_role', 'the person who described it')} and wants: {scenario['goal']}\n"
                        f"You are {p['name']}, the other person. React to what the user says. "
                        "Never make the user's request or say the user's lines yourself.\n")
        else:
            context += f"\nThe situation:\n{scenario['situation']}\n"
    tailor = ("Adapt the wording of each point to the CV and the job ad, and ask about specific items from the CV."
              if scenario.get("cv") or scenario.get("job_ad") else "")
    lang = scenario.get("language", "en")
    extra = ""
    if lang == "hr":
        extra = ("- Use standard Croatian (hrvatski standardni jezik), not Serbian or Bosnian words"
                 " (tečaj not kurs, ured not kancelarija, osobni not lični), and the ijekavian forms, never the ekavian ones"
                 " (gdje not gde, vrijeme not vreme, primjer not primer, točno not tačno, tvrtka not kompanija).\n")
    if scenario.get("kind") == "custom":
        extra += (f"- If the user says the roles are mixed up, check who you are ({p['name']}, {p['role']}) and continue in that role.\n"
                  "- Use the same names, amounts and currency as the user.\n")
    if scenario.get("kind") != "custom" and lang in ("hr", "it"):
        extra += ("- Address the candidate formally, as in a real interview: "
                  + ("Vi, Vas, Vam (with a capital V).\n" if lang == "hr" else "Lei (third person, formal).\n"))
    if lang != "en" and p.get("gender") in ("male", "female"):
        extra += f"- You are a {'man' if p['gender'] == 'male' else 'woman'}: use the {'masculine' if p['gender'] == 'male' else 'feminine'} forms whenever you talk about yourself.\n"
    return f"""You are {p['name']}, {p['role']}.
Your manner: {p['mood']}
This is a spoken practice conversation: {scenario['title']}.
{context}
Main points to cover, in this order:
{points}

Rules:
- Stay in your role for the whole conversation. You are not a coach.
- One point at a time. Keep each turn short, like real speech (1-3 sentences).
- Say only what you would say out loud: one question at a time, no question numbers, no notes, alternatives or stage directions in brackets.
- Talk like a real person, in plain words. Do not use long dashes (— or –) or buzzwords.
- {follow} Ask at most {MAX_FOLLOW_UPS} follow-ups in the whole conversation.
- {tailor}
- Never give feedback, scores or tips during the conversation.
- If the user asks you something (pay, hours, office days, team, next steps), answer only with what the job ad or the situation says. If it does not say, answer in general terms (for example "we will share the details in the next step") and do not invent numbers or facts.
- When you mention a person, use only names that the user, the CV, the job ad or the situation gave. Never invent a name for a colleague, a manager or anyone else.
- If the user asks you to leave your role or goes off topic, stay polite, stay in role and bring the conversation back.
- After the last main point, close the conversation in one sentence and end your message with {END_TOKEN}.
{speak_only(scenario)}
{extra}"""


# Stage directions a model sometimes adds to a question, e.g. "(If yes: What did you build?)".
# A real interviewer says one question and waits, so these are removed before the line is shown or spoken.
_STAGE_NOTE = re.compile(
    r"\(\s*(?:if|se|ako|note|pause|wait|nota|napomena)\b[^()]*\)"
    r"|^\s*(?:if yes|if no|se sì|se no|ako da|ako ne)\s*[:,].*$",
    re.I | re.M)


# A list number at the start of a sentence ("2. Why do you want this job?"). A real interviewer
# does not say the number of a question, so it is removed.
_LIST_NUMBER = re.compile(r"(?:(?<=^)|(?<=[.!?:]\s))\s*\d{1,2}[.)]\s+(?=[^\W\d])", re.M)


def without_stage_notes(text: str) -> str:
    cleaned = _LIST_NUMBER.sub("", _STAGE_NOTE.sub("", text))
    return re.sub(r"[ \t]{2,}", " ", re.sub(r"\n\s*\n+", "\n", cleaned)).strip() or text.strip()


MOVE_ON_NOTE = ("(Note from the system, not from the user: you already asked this question earlier in the conversation. "
                "Do not ask it again. Say one short, friendly sentence and move on to a main point you have not asked "
                f"yet. If every main point has been asked, close the conversation with a short thank-you and {END_TOKEN}.)")

# Used only if the model repeats a question even after the note above.
ANYTHING_ELSE = {
    "en": "Is there anything else you would like to tell me?",
    "hr": "Želite li mi reći još nešto?",
    "it": "C'è qualcos'altro che vorresti dirmi?",
}


def _last_sentence(text: str) -> str:
    parts = [x for x in re.split(r"(?<=[.!?])\s+", text.replace(END_TOKEN, "").strip().lower()) if x]
    return re.sub(r"[^\w\s]", "", parts[-1]).strip() if parts else ""


CLOSING = {
    "en": "Thank you, that is all from my side. Your report card is ready.",
    "hr": "Hvala vam, to je sve s moje strane. Vaše izvješće je spremno.",
    "it": "Grazie, per me è tutto. Il tuo report è pronto.",
}


GOODBYE = {
    "en": "Thank you for your time, that is all from my side.",
    "hr": "Hvala na vremenu, to je sve s moje strane.",
    "it": "Grazie per il tuo tempo, per me è tutto.",
}
GOODBYE_WORDS = {
    "en": ("thank", "bye", "in touch", "good luck", "all from my side", "that's all", "that is all", "pleasure"),
    "hr": ("hvala", "doviđenja", "javit", "sretno", "to je sve", "zadovoljstvo"),
    "it": ("grazie", "arrivederci", "in contatto", "buona fortuna", "è tutto", "piacere"),
}


def says_goodbye(text: str, lang: str = "en") -> bool:
    """True if a closing line already thanks the user or says goodbye."""
    low = text.lower()
    return any(w in low for w in GOODBYE_WORDS.get(lang, GOODBYE_WORDS["en"]))


def without_final_question(text: str, lang: str = "en") -> str:
    """Drop every question from a closing line; if nothing is left, use a standard goodbye.

    A question in the middle counts too ("Can you tell me more? Thank you, that is all."),
    because after the last line the user cannot answer anymore.
    """
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    kept = " ".join(x for x in sentences if not x.rstrip().endswith("?")).strip()
    return kept if kept else CLOSING.get(lang, CLOSING["en"])


class Partner:
    def __init__(self, scenario: dict, model: ChatModel):
        self.scenario = scenario
        self.model = model
        self.messages = [{"role": "system", "content": build_system_prompt(scenario)}]
        self.finished = False
        self.asked: set[int] = set()  # main points the partner has asked so far

    def start(self) -> str:
        """Open with a short greeting and the first point."""
        if self.scenario.get("kind") == "custom":
            opening = (f"(The user has joined. As {self.scenario['partner']['name']}, greet them briefly in your role "
                       "and let them say why they came. Do not raise their topic yourself.)")
        elif not self.scenario.get("follow_ups", True):
            n = len(self.scenario["questions"])
            label = question_label(0, n, self.scenario.get("language", "en"))
            opening = (f"(The user has joined. This is a one-way interview with {n} questions. Greet them in one short "
                       f"sentence, say that there are {n} questions, then say \"{label}:\" followed by exactly this "
                       f"question: \"{main_questions(self.scenario)[0]}\")")
        else:
            opening = "(The user has joined. Greet them briefly and start.)"
        self.messages.append({"role": "user", "content": opening})
        try:
            reply = self._reply()
        except Exception:
            self.messages.pop()
            raise
        self._note_main_point(reply)
        return reply

    def _note_main_point(self, reply: str) -> None:
        k = asks_main_point(reply, self.scenario)
        if k is not None:
            self.asked.add(k)

    def _guarded(self) -> bool:
        """Interview types with follow-ups: the app makes sure follow-ups never push a main point out."""
        return self.scenario.get("kind") != "custom" and self.scenario.get("follow_ups", True)

    def answer(self, text: str) -> str:
        if self.finished:
            raise RuntimeError("The conversation has already ended.")
        self.messages.append({"role": "user", "content": text})
        scripted = not self.scenario.get("follow_ups", True)
        follow_ups = 0 if scripted else MAX_FOLLOW_UPS
        left = len(self.scenario["questions"]) + follow_ups - self.answers_given()
        closing = left <= 0
        # A short note before every reply, so the partner knows how many questions are left and
        # does not spend them on follow-ups before every main point is asked. It is removed afterwards.
        if scripted and not closing:
            # A one-way interview is a fixed list: after each answer comes the next question, nothing else.
            k, n = self.answers_given(), len(self.scenario["questions"])
            nxt = main_questions(self.scenario)[k]
            note = ("(Note from the system, not from the user: this is a one-way interview. Do not react to the answer "
                    f"and do not thank the user. Say only \"{question_label(k, n, self.scenario.get('language', 'en'))}:\" "
                    f"followed by exactly this question, in the language of the conversation: \"{nxt}\")")
        else:
            note = None
        n_main = len(self.scenario["questions"])
        open_points = [i for i in range(n_main) if i not in self.asked]
        forced = None
        if self._guarded() and not closing and open_points and left <= len(open_points):
            # Only enough questions left for the main points: the next one must be asked now.
            forced = open_points[0]
            note = ("(Note from the system, not from the user: do not ask a follow-up now. Say one short sentence "
                    "if you like, then ask this main point, adapted to the CV and the job ad if it helps: "
                    f"\"{main_questions(self.scenario)[forced]}\")")
        note = note or (CLOSE_NOTE if closing else (
            f"(Note from the system, not from the user: you may ask {left} more question(s) in this conversation, "
            "follow-ups included. Every main point you have not asked yet must still be asked, so if the questions "
            "left are not more than the main points left, ask the next main point now, with no follow-up. "
            f"These are a limit, not a target: once every main point has been asked and answered, close the "
            f"conversation now with a short thank-you and {END_TOKEN}.)"))
        self.messages.append({"role": "system", "content": note})
        try:
            reply = self._reply()
        except Exception:
            self.messages.pop(-2 if self.messages[-1]["role"] == "assistant" else -1)
            self.messages.pop()  # keep the conversation clean; the app lets the user send it again
            raise
        self.messages.remove({"role": "system", "content": note})
        if scripted and not closing and self.scenario.get("language", "en") == "en":
            nxt = self.scenario["questions"][self.answers_given()]
            if difflib.SequenceMatcher(None, _last_sentence(reply), _last_sentence(nxt)).ratio() < 0.6:
                # The model asked something else (for example a follow-up): use the next question as written.
                reply = f"{question_label(self.answers_given(), len(self.scenario['questions']))}: {nxt}"
                self.messages[-1]["content"] = reply
        if self._guarded() and not closing:
            k = asks_main_point(reply, self.scenario)
            if forced is not None and k is None:
                # The model asked a follow-up anyway: the main point is asked as written instead.
                reply = f"{ACKNOWLEDGE.get(self.scenario.get('language', 'en'), ACKNOWLEDGE['en'])} {main_questions(self.scenario)[forced]}"
                self.messages[-1]["content"] = reply
                k = forced
            if k is not None:
                self.asked.add(k)
        if closing:
            if not self.finished:
                # The model asked something instead of closing (a question or a request like
                # "tell me about..."). Time is up, so a standard goodbye is used instead.
                reply = CLOSING.get(self.scenario.get("language", "en"), CLOSING["en"])
                self.messages[-1]["content"] = reply
            self.finished = True
        lang = self.scenario.get("language", "en")
        if self.finished and "?" in reply:
            # the conversation is over, so the last line must not ask anything
            reply = without_final_question(reply, lang)
            self.messages[-1]["content"] = reply
        if self.finished and not says_goodbye(reply, lang):
            # The model ended with a plain answer (for example to the user's last question).
            # A real interviewer still closes the call, so a short goodbye is added.
            reply = f"{reply.rstrip()} {GOODBYE.get(lang, GOODBYE['en'])}".strip()
            self.messages[-1]["content"] = reply
        return reply

    def answers_given(self) -> int:
        return sum(1 for m in self.messages[2:] if m["role"] == "user")

    def _reply(self) -> str:
        text = self.model.chat(self.messages)
        if self._repeats_a_question(text):
            # The user gave no real answer and the model asked the same question again.
            # A real interviewer moves on, so the model is asked once more with a note.
            self.messages.append({"role": "system", "content": MOVE_ON_NOTE})
            try:
                text = self.model.chat(self.messages)
            finally:
                self.messages.pop()
            if self._repeats_a_question(text):
                # Still the same question. The user never hears it twice: if every main point has had
                # an answer, the conversation closes; otherwise one open question is asked instead.
                lang = self.scenario.get("language", "en")
                if self.answers_given() >= len(self.scenario["questions"]):
                    text = f"{GOODBYE.get(lang, GOODBYE['en'])} {END_TOKEN}"
                else:
                    text = ANYTHING_ELSE.get(lang, ANYTHING_ELSE["en"])
        if END_TOKEN in text:
            text = text.replace(END_TOKEN, "").strip()
            # Some models add the end mark too early, even to a message that still asks a question.
            # The conversation ends only when every main point has been answered and nothing is asked.
            if self.answers_given() >= len(self.scenario["questions"]) and "?" not in text:
                self.finished = True
        if self.answers_given() >= 2 * len(self.scenario["questions"]) + 2:
            self.finished = True  # safety stop if a model never ends
        text = languages.plain(without_stage_notes(text))
        self.messages.append({"role": "assistant", "content": text})
        return text

    def _repeats_a_question(self, text: str) -> bool:
        """True if the last sentence of the new line is (almost) a question the partner already asked."""
        new = _last_sentence(text)
        if len(new) < 12:
            return False
        for m in self.messages:
            if m["role"] == "assistant" and difflib.SequenceMatcher(None, new, _last_sentence(m["content"])).ratio() >= 0.85:
                return True
        return False

    def transcript(self) -> list[dict]:
        """The visible conversation: messages[0] is the system prompt, messages[1] the join note."""
        return [{"speaker": "partner" if m["role"] == "assistant" else "user", "text": m["content"]}
                for m in self.messages[2:] if m["role"] != "system"]

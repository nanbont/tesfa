"""Languages a conversation can be practised in.

The interface language is chosen on the start pages (start_text.py). The conversation itself
(the partner, the prep sheet, the feedback and the coach's answers) and the labels from the
prep sheet to the report card (tesfa/ui_text.py) use the chosen language. Croatian
is there for students in Rijeka; Italian is an exploratory extra.
"""

import re

LANGUAGES = {
    "en": {"name": "English", "native": "English", "speech": "en-US", "tts": "en"},
    "hr": {"name": "Croatian", "native": "Hrvatski", "speech": "hr-HR", "tts": "hr"},
    "it": {"name": "Italian", "native": "Italiano", "speech": "it-IT", "tts": "it"},
}


def get(code: str | None) -> dict:
    return LANGUAGES.get(code or "en", LANGUAGES["en"])


def rule(code: str | None, what: str) -> str:
    """One prompt line that keeps the model in the chosen language (empty for English)."""
    lang = get(code)
    if lang["name"] == "English":
        return ""
    line = f"Write {what} in {lang['name']} ({lang['native']}), in natural, everyday {lang['name']}."
    if code == "hr":
        line += (" Use standard Croatian (hrvatski standardni jezik), not Serbian or Bosnian words:"
                 " for example tečaj not kurs, ured not kancelarija, osobni not lični, perfekcionist not perfekcionista."
                 " Use the ijekavian forms of Croatian, never the ekavian forms of Serbian:"
                 " gdje not gde, vrijeme not vreme, primjer not primer, savjet not savet, provjera not provera,"
                 " točno not tačno, tvrtka not kompanija, opće not opšte, vidio not video, tko not ko, što not šta."
                 " Also plaća not plata, tisuća not hiljada, tjedan not sedmica, kava not kafa, sveučilište not univerzitet,"
                 " direktan not direktni after the verb biti (\"on je direktan\"), and \"20 sati tjedno\" not \"20 na tjedan\"."
                 " Keep the grammatical gender of the speaker the same in every sentence.")
    return line


PLAIN = ("Write the way a person talks to a student: short, plain sentences. Do not use long dashes (— or –) between"
         " parts of a sentence; use a full stop or a comma. Avoid buzzwords such as crucial, leverage, showcase, ensure,"
         " delve, seamless or robust.")


def plain(text: str) -> str:
    """Model text without long dashes, which make the answers sound machine-written. Number ranges such as 40–60 stay."""
    if not isinstance(text, str):
        return text
    text = re.sub(r"\s*—\s*", ", ", text)
    text = re.sub(r"\s+–\s+", ", ", text)
    text = re.sub(r"([.!?:;]),\s*", r"\1 ", text)
    text = re.sub(r",\s*([,.!?;:])", r"\1", text)
    return re.sub(r"^,\s*", "", text.strip())



def as_list(value) -> list:
    """A model sometimes returns one string where a list is expected; never split it into letters."""
    if isinstance(value, list):
        return [v for v in value if v is not None]
    return [value] if value else []

"""Languages a conversation can be practised in.

The start pages stay in English, where the language is chosen. The conversation itself
(the partner, the prep sheet, the feedback and the coach's answers) and the labels from the
prep sheet to the report card (tesfa/ui_text.py) use the chosen language. Croatian
is there for students in Rijeka; Italian is an exploratory extra.
"""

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
                 " Keep the grammatical gender of the speaker the same in every sentence.")
    return line

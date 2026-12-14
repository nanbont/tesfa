"""Languages a conversation can be practised in.

The interface stays in English; the conversation itself (the partner, the prep
sheet, the feedback and the coach's answers) uses the chosen language. Croatian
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
    return f"Write {what} in {lang['name']} ({lang['native']}), in natural, everyday {lang['name']}."

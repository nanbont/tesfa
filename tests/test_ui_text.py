import re
import string

from tesfa import ui_text
from tesfa.scenarios import CUSTOM_RUBRIC, load_interviews


def _fields(text):
    return {f for _, f, _, _ in string.Formatter().parse(text) if f}


def test_every_screen_text_exists_in_croatian_and_italian_with_the_same_placeholders():
    for lang in ("hr", "it"):
        for key, english in ui_text.TEXT["en"].items():
            assert key in ui_text.TEXT[lang], (lang, key)
            if isinstance(english, str):
                own = _fields(ui_text.TEXT[lang][key])
                assert own <= _fields(english), (lang, key)  # never a placeholder English does not fill
                assert not re.search(r"\b(the|your|and|you)\b", ui_text.TEXT[lang][key]), (lang, key)


def test_every_criterion_has_a_croatian_and_italian_name():
    ids = {c["id"] for s in load_interviews().values() for c in s["rubric"]} | {c["id"] for c in CUSTOM_RUBRIC}
    for lang in ("hr", "it"):
        assert ids <= set(ui_text.CRITERIA[lang]), (lang, ids - set(ui_text.CRITERIA[lang]))


def test_interview_titles_follow_the_language_and_english_stays_as_written():
    s = load_interviews()["hr_screening"]
    assert ui_text.shown({**s, "language": "hr"})[0] == "Uvodni razgovor s HR-om"
    assert ui_text.shown({**s, "language": "en"}) == (s["title"], s["partner"]["name"], s["partner"]["role"])
    assert ui_text.t("hr", "question_of", asked=2, most=6) == "Pitanje 2 · najviše 6"
    assert ui_text.t(None, "you") == "You"


def test_a_missing_or_broken_label_never_stops_the_page():
    assert ui_text.t("hr", "no_such_label") == ""
    assert ui_text.t("hr", "tap_to_hear") .startswith("Dodirni")
    assert ui_text.t("en", "tap_to_hear", wrong=1) == "Tap to hear {name}"


def test_every_start_page_text_exists_in_croatian_and_italian_with_the_same_shape():
    from tesfa import start_text
    en = start_text.START["en"]
    for lang in ("hr", "it"):
        own = start_text.START[lang]
        assert set(own) == set(en), (lang, set(en) ^ set(own))
        for key, english in en.items():
            assert type(own[key]) is type(english), (lang, key)
            if isinstance(english, str):
                assert _fields(own[key]) == _fields(english), (lang, key)
                assert not re.search(r"\b(the|your|and|you)\b", own[key]), (lang, key)
            elif isinstance(english, list):
                assert len(own[key]) == len(english), (lang, key)
            elif isinstance(english, dict):
                assert set(own[key]) == set(english), (lang, key)
    assert set(en["desc"]) == set(load_interviews())
    assert start_text.s("hr", "coach_sub", n=103).startswith("Odgovori dolaze iz 103 ")
    assert start_text.s("it", "no_such_text") == ""

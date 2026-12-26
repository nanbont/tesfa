"""The chosen language reaches every model prompt (no API key needed)."""

from tesfa import coach, demo, examples
from tesfa.judge import build_prompt as judge_prompt
from tesfa.knowledge import KnowledgeBase
from tesfa.partner import build_system_prompt
from tesfa.prep import build_prompt as prep_prompt
from tesfa.scenarios import load_interviews, with_context

S = load_interviews()["hr_screening"]


def test_croatian_reaches_partner_prep_and_judge():
    s = with_context(S, examples.EXAMPLE_CV, examples.EXAMPLE_JOB_AD, "hr")
    assert "Speak ONLY Croatian" in build_system_prompt(s)
    assert "Croatian (Hrvatski)" in prep_prompt(s)
    assert "Croatian (Hrvatski)" in judge_prompt(s, [{"speaker": "user", "text": "Bok"}])[0]["content"]


def test_english_adds_no_language_rule():
    s = with_context(S, "cv", "ad", "en")
    assert "Speak ONLY" not in build_system_prompt(s)


def test_coach_answers_in_the_chosen_language():
    kb = KnowledgeBase.load()
    passages = [h.passage for h in coach.find(kb, "perfectionist weakness")]
    assert "Italian (Italiano)" in coach.grounded_prompt("q", kb, passages, "it")[0]["content"]


def test_off_topic_refusal_is_in_the_chosen_language():
    from tesfa.llm import ChatModel, ModelConfig
    kb = KnowledgeBase.load()
    m = ChatModel(ModelConfig("mock", "mock-model"), mock_replies=["OUT_OF_SCOPE"])
    a = coach.answer("Kako napraviti palačinke?", kb, m, "hr")
    assert a["mode"] == "out_of_scope" and a["text"] == coach.REFUSAL["hr"]


def test_croatian_prompts_ask_for_standard_croatian_and_one_gender():
    s = with_context(load_interviews()["classic_questions"], "cv", "ad", "hr")
    prompt = build_system_prompt(s)
    assert "standard Croatian" in prompt and "You are a woman" in prompt
    assert "standard Croatian" not in build_system_prompt(with_context(S, "cv", "ad", "it"))


def test_croatian_prompts_ask_for_ijekavian_croatian_not_serbian():
    from tesfa import languages
    line = languages.rule("hr", "your answer")
    for croatian, serbian in [("gdje", "gde"), ("vrijeme", "vreme"), ("točno", "tačno"), ("tvrtka", "kompanija")]:
        assert f"{croatian} not {serbian}" in line
    assert languages.rule("it", "your answer").count(" not ") == 0


def test_model_text_loses_long_dashes_but_keeps_number_ranges():
    from tesfa.languages import plain
    assert plain("Perfect, we're all set—thanks!") == "Perfect, we're all set, thanks!"
    assert plain("Rent is 40–60 euro — not more.") == "Rent is 40–60 euro, not more."
    assert plain("Really?—Yes.") == "Really? Yes."
    assert plain("") == ""


def test_croatian_partner_is_told_to_use_croatian_forms():
    from tesfa.partner import build_system_prompt
    from tesfa.scenarios import load_interviews
    sc = dict(load_interviews()["hr_screening"], language="hr")
    assert "gdje not gde" in build_system_prompt(sc)


def test_off_topic_question_that_matches_a_word_is_still_refused():
    from tesfa.llm import ChatModel, ModelConfig
    kb = KnowledgeBase.load()
    m = ChatModel(ModelConfig("mock", "mock-model"), mock_replies=["OUT_OF_SCOPE"])
    a = coach.answer("Who won the football world cup in the final negotiation round?", kb, m, "en")
    assert a["mode"] == "out_of_scope" and a["passages"] == []


def test_the_coach_says_it_has_nothing_in_the_chosen_language():
    kb = KnowledgeBase.load()
    a = coach.answer("xyzzy qwerty", kb, None, "it")
    assert a["mode"] == "none" and a["text"] == "La mia guida per ora non ha niente su questo."


def test_the_coach_is_told_not_to_add_points_that_are_not_in_the_sources():
    kb = KnowledgeBase.load()
    passages = [h.passage for h in coach.find(kb, "technical coding interview")]
    prompt = coach.grounded_prompt("How do I prepare for a coding interview on LeetCode?", kb, passages, "en")[0]["content"]
    assert "do not add numbers" in prompt and "leave it out" in prompt and "really says that point" in prompt


def test_the_coach_drops_a_number_that_its_sources_do_not_give():
    src = "If you do not know when you will hear back, it is fine to follow up politely. Keep it to two pages."
    text = ("It is okay to follow up politely [K107]. Wait at least a week after the expected date before writing.\n"
            "- Keep your CV to 2 pages [K116].\n- Follow up within 48 hours.")
    out = coach.without_invented_amounts(text, src)
    assert "follow up politely" in out and "2 pages" in out
    assert "a week" not in out and "48 hours" not in out


def test_croatian_and_italian_interviews_use_written_questions_and_formal_address():
    from tesfa.partner import build_system_prompt, main_questions
    from tesfa.scenarios import load_interviews, with_context
    for s in load_interviews().values():
        for lang in ("hr", "it"):
            assert len(s["questions_local"][lang]) == len(s["questions"])
    hr = with_context(load_interviews()["hr_screening"], "cv", "ad", "hr")
    prompt = build_system_prompt(hr)
    assert "Imate li kakvih pitanja za mene?" in prompt and "Vi, Vas, Vam" in prompt
    assert main_questions(with_context(load_interviews()["hr_screening"], "cv", "ad", "en"))[0] == "Tell me about yourself."
    from tesfa import languages as lg
    assert "plaća not plata" in lg.rule("hr", "x")


def test_prep_sheet_in_english_names_english_and_never_croatian():
    from tesfa.prep import language_line
    line = language_line({"language": "en"})
    assert "English" in line and "Croatian" not in line and "Vi," not in line
    assert "Vi, Vas, Vam" in language_line({"language": "hr"})
    assert "Lei" in language_line({"language": "it"})
    assert "formally" not in language_line({"language": "it", "kind": "custom"})

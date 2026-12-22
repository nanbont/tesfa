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

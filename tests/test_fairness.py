"""Fairness: fillers, grammar and fluency must not change the score (many users speak a second language)."""

import json

from tesfa.judge import build_prompt, judge, validate, without_fillers
from tesfa.llm import ChatModel, ModelConfig
from tesfa.scenarios import load_interviews

S = load_interviews()["hr_screening"]


def test_fillers_are_removed_from_the_users_answers_only():
    t = [{"speaker": "partner", "text": "Uh, tell me about you."},
         {"speaker": "user", "text": "Uh I use JavaScript, um, for the back end, uhm and I like umbrellas"}]
    clean = without_fillers(t)
    assert clean[0]["text"] == "Uh, tell me about you."  # the partner's line is not touched
    assert clean[1]["text"] == "I use JavaScript, for the back end, and I like umbrellas"  # real words with "um" inside stay


def test_the_judge_never_sees_the_fillers():
    t = [{"speaker": "partner", "text": "Why this job?"}, {"speaker": "user", "text": "Um I want to, uh, build booking tools"}]
    seen = build_prompt(S, without_fillers(t))[1]["content"]
    assert "Um" not in seen and "uh" not in seen


def test_a_tip_about_fluency_is_flagged():
    result = {"scores": [{"criterion": c["id"], "score": 4, "quote": "booking tools", "label": "general_rule",
                          "tip": "Drop the 'uh' and fillers." if i == 0 else "Name one concrete project."}
                         for i, c in enumerate(S["rubric"])]}
    t = [{"speaker": "user", "text": "I want to build booking tools"}]
    out = validate(result, S, t)
    assert out["scores"][0]["fluency_tip"] and not out["scores"][1]["fluency_tip"]
    assert any("fluency" in p for p in out["problems"])


def test_quotes_still_match_after_cleaning():
    t = [{"speaker": "partner", "text": "Why this job?"}, {"speaker": "user", "text": "Um I want to, uh, build booking tools"}]
    reply = {"scores": [{"criterion": c["id"], "score": 4, "quote": "I want to, build booking tools",
                         "label": "general_rule", "tip": "Name the company."} for c in S["rubric"]], "phrases": []}
    fb = judge(S, t, ChatModel(ModelConfig("mock", "m"), mock_replies=[json.dumps(reply)]))
    assert all(x["quote_found"] for x in fb["scores"])

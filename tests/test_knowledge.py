"""Tests for the knowledge base, the search and the grounded feedback (no API key needed)."""

import json

import pytest

from tesfa import coach, demo, examples
from tesfa.judge import judge, tip_disagrees, validate
from tesfa.knowledge import KB_PATH, KnowledgeBase, select_for_conversation, tokenize
from tesfa.llm import ChatModel, ModelConfig
from tesfa.prep import make_prep_sheet
from tesfa.scenarios import load_interviews, with_context

MOCK = ModelConfig("mock", "mock-model")
KB = KnowledgeBase.load()
INTERVIEWS = load_interviews()


def test_every_passage_is_complete_and_has_a_real_source():
    data = json.loads(KB_PATH.read_text(encoding="utf-8"))
    ids = [p["id"] for p in data["passages"]]
    assert len(ids) == len(set(ids)) and len(ids) >= 30
    for p in data["passages"]:
        assert p["source"] in KB.sources, p["id"]
        assert p["kind"] in {"general_rule", "depends_on_context"}, p["id"]
        assert p["title"] and p["where"] and len(p["text"]) > 80, p["id"]
    for s in data["sources"]:
        assert s["citation"] and (s["url"] or s["type"] in {"course", "own"})


def test_every_rubric_source_exists():
    for s in INTERVIEWS.values():
        for c in s["rubric"]:
            for pid in c.get("sources", []):
                assert pid in KB.by_id, f"{s['id']}/{c['id']} names unknown {pid}"


def test_accents_and_plurals_are_folded():
    assert tokenize("Životopis") == tokenize("zivotopis")
    assert tokenize("interviews skills") == ["interview", "skill"]


@pytest.mark.parametrize("question, expected", [
    ("How do I answer: where do you see yourself in five years?", "K08"),
    ("Gdje se vidite za pet godina?", "K08"),
    ("Can I say I am a perfectionist when they ask about my weakness?", "K11"),
    ("How should I structure a 'tell me about a time when' answer?", "K50"),
    ("How long should my video CV be?", "K28"),
    ("Why should we hire you over the other candidates?", "K12"),
    ("Do you have any questions for me?", "K63"),
])
def test_search_finds_the_right_passage(question, expected):
    assert KB.search(question, k=1)[0].passage["id"] == expected


@pytest.mark.parametrize("question", ["What is the capital of France?", "How much is a bus ticket in Rijeka?"])
def test_off_topic_questions_find_nothing(question):
    assert coach.find(KB, question) == []


def test_coach_in_demo_mode_answers_from_sources_or_says_it_does_not_know():
    a = coach.answer("What does STAR stand for?", KB, None)
    assert a["mode"] == "sources" and a["passages"][0]["id"] == "K50"
    assert coach.answer("What is the capital of France?", KB, None)["mode"] == "none"


def test_coach_prompt_only_contains_the_found_sources():
    passages = [h.passage for h in coach.find(KB, "weakness perfectionist")]
    prompt = coach.grounded_prompt("weakness?", KB, passages)[0]["content"]
    assert "[K11]" in prompt and "[K12]" not in prompt


def test_selection_covers_every_rubric_criterion():
    for s in INTERVIEWS.values():
        chosen = {p["id"] for p in select_for_conversation(KB, s)}
        for c in s["rubric"]:
            assert chosen & set(c.get("sources", [])), f"{s['id']}/{c['id']} has no source in the selection"


def test_prep_sheet_shows_where_the_advice_comes_from():
    s = with_context(INTERVIEWS["classic_questions"], examples.EXAMPLE_CV, examples.EXAMPLE_JOB_AD)
    sheet = make_prep_sheet(s, ChatModel(MOCK, mock_replies=[demo.prep_reply(s)]), KB)
    assert sheet["guides"] and all(g["source"] for g in sheet["guides"])
    assert sheet["guides"][0]["id"] == "K08"  # "Where do you see yourself in five years?" comes first


def test_judge_sees_the_sources_and_keeps_valid_ids():
    s = INTERVIEWS["behavioural"]
    transcript = [{"speaker": "partner", "text": s["questions"][0]},
                  {"speaker": "user", "text": "I learned React in two weeks for our booking app and shipped the login page."}]
    fb = judge(s, transcript, ChatModel(MOCK, mock_replies=[demo.judge_reply(s, transcript)]), KB)
    assert fb["sources"] and all(x["source"] in fb["sources"] for x in fb["scores"] if x["source"])


def test_unknown_source_is_removed_and_flagged():
    s = INTERVIEWS["hr_screening"]
    transcript = [{"speaker": "user", "text": "I built a booking app"}]
    raw = {"scores": [{"criterion": c["id"], "score": 3, "quote": "I built a booking app", "tip": "Add a number.",
                       "source": "K999"} for c in s["rubric"]]}
    out = validate(raw, s, transcript, {"K01"})
    assert all(x["source"] == "" for x in out["scores"]) and any("unknown source" in p for p in out["problems"])


def test_a_five_with_a_request_to_change_is_capped_at_four():
    s = INTERVIEWS["behavioural"]
    transcript = [{"speaker": "user", "text": "I built the login page"}]
    raw = {"scores": [{"criterion": c["id"], "score": 5, "quote": "I built the login page",
                       "tip": "Connect this explicitly to the job ad next time."} for c in s["rubric"]]}
    out = validate(raw, s, transcript)
    assert all(x["score"] == 4 and x["model_score"] == 5 and not x["score_tip_agree"] for x in out["scores"])


@pytest.mark.parametrize("score, tip, expected", [
    (5, "Keep naming the tool and the result, as you did.", False),
    (5, "Add one number about the result.", True),
    (4, "Add one number about the result.", False),
    (1, "Well done.", True),
])
def test_score_and_tip_must_agree(score, tip, expected):
    assert tip_disagrees(score, tip) is expected


def test_off_topic_answer_is_labelled_outside_tesfa_topics():
    m = ChatModel(MOCK, mock_replies=["Tesfa only helps with job interviews, CVs, LinkedIn, application letters and other workplace conversations."])
    assert coach.answer("What is the capital of France?", KB, m)["mode"] == "out_of_scope"


def test_ids_in_model_text_become_readable_tags():
    text = KB.readable("Avoid cliches [K11]. Use STAR [K50]. Unknown [K99].")
    assert "[K" not in text and "course, slide 22" in text and "MIT Career Advising" in text


def test_each_source_is_tagged_once():
    text = KB.readable("Do not say perfectionist [K11]. It is too obvious [K11]. Use STAR [K50].\n- Avoid cliches [K11].")
    assert text.count("slide 22") == 1 and "MIT" in text and "[K" not in text
    assert "[K" not in KB.readable("Avoid buzzwords like team player [K29, K41].")


def test_own_situation_gets_no_job_interview_advice():
    kb = KnowledgeBase.load()
    s = {"kind": "custom", "questions": ["Hi, you wanted to talk to me?", "Why do you need fewer hours during exams?",
                                         "Where do you see this going in the next months?"],
         "rubric": [{"id": "goal", "name": "Goal"}], "job_ad": ""}
    chosen = select_for_conversation(kb, s, k=4)
    assert chosen and all(p["topic"] not in ("interview", "classic_questions", "behavioural", "cv") for p in chosen)


def test_coach_passages_do_not_change_what_the_judge_sees():
    kb = KnowledgeBase.load()
    num = lambda p: int(p["id"][1:])  # compare as numbers: "K100" comes after "K80"
    original = [p for p in kb.passages if num(p) < 80]
    assert len(original) == 37
    for name, s in load_interviews().items():
        s = with_context(s, examples.EXAMPLE_CV, examples.EXAMPLE_JOB_AD)
        chosen = select_for_conversation(kb, s)
        assert all(num(p) < 80 for p in chosen), name


def test_the_coach_knows_the_new_topics():
    kb = KnowledgeBase.load()
    for question, expected in [("What is LinkedIn?", "K89"), ("How do I write a cover letter?", "K87"),
                               ("Tips for a Zoom interview?", "K84")]:
        assert expected in [h.passage["id"] for h in kb.search(question, k=3)], question


def test_own_situation_gets_no_unrelated_source():
    kb = KnowledgeBase.load()
    s = {"kind": "custom", "situation": "I am asking my roommate if we can split the cost of a new coffee maker.",
         "questions": ["Hey, what's up?", "How much would it cost?", "Where would we keep it?"],
         "rubric": [{"id": "fits_person", "name": "Fits"}], "job_ad": ""}
    assert all(p["topic"] != "context" for p in select_for_conversation(kb, s, k=4))


def test_every_topic_of_the_knowledge_base_has_one_area_on_the_coach_page():
    from tesfa import guide
    kb = KnowledgeBase.load()
    topics = {p["topic"] for p in kb.passages}
    listed = [t for a in guide.AREAS for t in a["topics"]]
    assert len(listed) == len(set(listed))
    assert topics == set(listed)
    assert sum(len(guide.passages_in(kb, a["id"])) for a in guide.AREAS) == len(kb.passages)


def test_accented_small_words_are_ignored_in_keyword_search():
    from tesfa.knowledge import STOPWORDS, tokenize
    assert {"zasto", "sto", "perche", "piu"} <= STOPWORDS
    assert tokenize("Zašto? Perché? Što?") == []
    kb = KnowledgeBase.load()
    assert kb.keyword_search("Koje ti je najdraže mjesto na kojem si bio na putovanju i zašto?", k=3) == [] or \
        all(h.score < 4.0 for h in kb.keyword_search("Koje ti je najdraže mjesto na kojem si bio na putovanju i zašto?", k=3))

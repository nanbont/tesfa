"""Tests that run without any API key (demo provider)."""

import pytest

from tesfa import demo, examples
from tesfa.judge import judge, validate
from tesfa.llm import ChatModel, ModelConfig
from tesfa.partner import MAX_FOLLOW_UPS, Partner, build_system_prompt
from tesfa.prep import make_prep_sheet
from tesfa.scenarios import build_custom, load_interviews, with_context

MOCK = ModelConfig("mock", "mock-model")
INTERVIEWS = load_interviews()


def run_conversation(scenario):
    p = Partner(scenario, ChatModel(MOCK, mock_replies=demo.partner_replies(scenario)))
    p.start()
    while not p.finished:
        p.answer("In my booking app project I built the login page in React and we delivered on time.")
    return p.transcript()


def test_interviews_load_in_order():
    assert list(INTERVIEWS) == ["hr_screening", "behavioural", "classic_questions", "one_way_ai"]


@pytest.mark.parametrize("sid", ["hr_screening", "behavioural", "classic_questions", "one_way_ai"])
def test_interview_flow(sid):
    s = with_context(INTERVIEWS[sid], examples.EXAMPLE_CV, examples.EXAMPLE_JOB_AD)
    sheet = make_prep_sheet(s, ChatModel(MOCK, mock_replies=[demo.prep_reply(s)]))
    assert set(sheet["context"]) == {"who", "where", "what_else"} and sheet["likely_questions"]
    transcript = run_conversation(s)
    assert transcript[0]["speaker"] == "partner" and "[END]" not in transcript[-1]["text"]
    fb = judge(s, transcript, ChatModel(MOCK, mock_replies=[demo.judge_reply(s, transcript)]))
    assert [x["criterion"] for x in fb["scores"]] == [c["id"] for c in s["rubric"]]
    assert all(x["quote_found"] for x in fb["scores"])


def test_cv_and_job_ad_reach_the_partner():
    s = with_context(INTERVIEWS["hr_screening"], examples.EXAMPLE_CV, examples.EXAMPLE_JOB_AD)
    prompt = build_system_prompt(s)
    assert "Lena Horvat" in prompt and "Adria Apps" in prompt
    assert "Never invent a name" in prompt  # names only from the user, the CV, the job ad or the situation


def test_one_way_interview_has_no_follow_ups():
    assert "Never ask follow-up" in build_system_prompt(INTERVIEWS["one_way_ai"])


def test_custom_scenario_flow():
    e = examples.EXAMPLE_SITUATION
    s = build_custom(e["situation"], e["other_person"], e["goal"], e["feeling"],
                     ChatModel(MOCK, mock_replies=[demo.custom_reply(e["situation"], e["other_person"], e["goal"])]))
    assert s["kind"] == "custom" and len(s["rubric"]) == 4
    transcript = run_conversation(s)
    fb = judge(s, transcript, ChatModel(MOCK, mock_replies=[demo.judge_reply(s, transcript)]))
    assert len(fb["scores"]) == 4


def test_invented_quote_is_flagged():
    s = INTERVIEWS["behavioural"]
    transcript = [{"speaker": "partner", "text": "Tell me about yourself."},
                  {"speaker": "user", "text": "I study computer science in Rijeka."}]
    result = {"scores": [{"criterion": c["id"], "score": 4, "quote": "I led a team of ten people",
                          "label": "general_rule", "tip": "x"} for c in s["rubric"]]}
    checked = validate(result, s, transcript)
    assert not any(x["quote_found"] for x in checked["scores"])


def test_bad_output_is_cleaned():
    s = INTERVIEWS["hr_screening"]
    transcript = [{"speaker": "user", "text": "hello"}]
    checked = validate({"scores": [{"criterion": "answers_question", "score": "9", "quote": "hello", "label": "?"}]}, s, transcript)
    assert checked["scores"][0]["score"] == 5 and checked["scores"][0]["label"] == "general_rule"
    assert sum(p.startswith("missing") for p in checked["problems"]) == 3


def test_fenced_json_is_accepted():
    s = INTERVIEWS["one_way_ai"]
    transcript = [{"speaker": "user", "text": "I built a REST API with FastAPI."}]
    body = demo.judge_reply(s, transcript)
    fb = judge(s, transcript, ChatModel(MOCK, mock_replies=[f"Here you go:\n```json\n{body}\n```"]))
    assert len(fb["scores"]) == 4


def test_an_early_end_mark_does_not_end_the_interview():
    """Some models (seen with Qwen) put [END] on the opening line or on a question. The interview must go on."""
    s = INTERVIEWS["hr_screening"]
    replies = [f"Hello, I'm Marco. {s['questions'][0]} [END]", f"{s['questions'][1]} [END]"]
    replies += s["questions"][2:] + ["Thank you, that's all from my side. [END]"]
    p = Partner(s, ChatModel(MOCK, mock_replies=replies))
    p.start()
    assert not p.finished and "[END]" not in p.transcript()[0]["text"]
    p.answer("I study computer science.")
    assert not p.finished  # a question with an end mark: still going
    while not p.finished:
        p.answer("A concrete answer.")
    assert p.answers_given() == len(s["questions"])


def test_a_model_that_never_ends_is_stopped():
    s = INTERVIEWS["hr_screening"]
    p = Partner(s, ChatModel(MOCK, mock_replies=["Another question?"] * 40))
    p.start()
    for _ in range(40):
        if p.finished:
            break
        p.answer("An answer.")
    from tesfa.partner import MAX_FOLLOW_UPS
    assert p.finished and p.answers_given() <= len(s["questions"]) + MAX_FOLLOW_UPS  # it always closes in time
    partner_lines = [t["text"] for t in p.transcript() if t["speaker"] == "partner"]
    assert partner_lines.count("Another question?") == 1  # the same question is never shown twice
    assert all("system" not in t["text"].lower() for t in p.transcript())  # the closing note is never shown
    assert all(m["role"] != "system" for m in p.messages[1:])  # and not left in the conversation


def test_the_last_line_never_asks_a_question():
    from tesfa.partner import without_final_question, CLOSING
    assert without_final_question("Thank you, Lena. Do you have any questions?") == "Thank you, Lena."
    assert without_final_question("Any questions for me?", "hr") == CLOSING["hr"]
    s = load_interviews()["hr_screening"]
    n = len(s["questions"]) + MAX_FOLLOW_UPS
    m = ChatModel(ModelConfig("mock", "mock-model"), mock_replies=["Hi, tell me about yourself."] + ["And why?"] * n)
    p = Partner(with_context(s, "cv", "ad"), m)
    p.start()
    for _ in range(n):
        p.answer("I study computer science.")
    assert p.finished and not p.transcript()[-1]["text"].endswith("?")


def test_a_request_instead_of_a_goodbye_is_replaced_at_the_end():
    from tesfa.partner import CLOSING
    s = load_interviews()["behavioural"]
    n = len(s["questions"]) + MAX_FOLLOW_UPS
    replies = ["Hi, tell me about a time you learned fast."] + ["Got it."] * (n - 1) + \
              ["Thanks, Lena. Let's move on: tell me about a time you disagreed with a teammate."]
    p = Partner(with_context(s, "cv", "ad"), ChatModel(ModelConfig("mock", "mock-model"), mock_replies=replies))
    p.start()
    for _ in range(n):
        p.answer("We split the work and shipped on time.")
    assert p.finished and p.transcript()[-1]["text"] == CLOSING["en"]


def test_the_partner_is_told_how_many_questions_are_left():
    class Seen:
        def __init__(self):
            self.notes = []

        def chat(self, messages):
            self.notes.append([m["content"] for m in messages if m["role"] == "system"][1:])
            return "Next question."
    s = load_interviews()["hr_screening"]
    model = Seen()
    p = Partner(with_context(s, "cv", "ad"), model)
    p.start()
    p.answer("I study computer science.")
    assert "6 more question(s)" in model.notes[-1][0]  # 5 main points + 2 follow-ups, 1 answer given
    assert all(m["role"] != "system" for m in p.messages[1:])  # the note is removed after the reply


def test_the_interviewer_moves_on_instead_of_repeating_a_question():
    s = load_interviews()["classic_questions"]
    q = "Koje je po tebi bilo najveće postignuće u projektu za rezervacije?"
    replies = ["Dobrodošla, Lena. Gdje vidiš sebe za pet godina?", "Hvala. " + q, "Hvala na odgovoru. " + q,
               "U redu, idemo dalje. Kada si morala razmišljati izvan okvira?"]
    p = Partner(with_context(s, "cv", "ad", "hr"), ChatModel(ModelConfig("mock", "mock-model"), mock_replies=replies))
    p.start()
    p.answer("Za pet godina vidim se kao web developerica.")
    p.answer("hvala")
    last = p.transcript()[-1]["text"]
    assert "izvan okvira" in last  # the repeated question was replaced by the next main question
    assert all(m["role"] != "system" for m in p.messages[1:])


def _own_scenario():
    e = examples.EXAMPLE_SITUATION
    return build_custom(e["situation"], e["other_person"], e["goal"], e["feeling"],
                        ChatModel(MOCK, mock_replies=[demo.custom_reply(e["situation"], e["other_person"], e["goal"])]))


def test_own_scenario_partner_knows_it_is_the_other_person():
    from tesfa.partner import build_system_prompt
    s = _own_scenario()
    prompt = build_system_prompt(s)
    assert '"I" in this text is the USER, not you' in prompt
    assert "Never make the user's request" in prompt
    assert "roles are mixed up" in prompt and "same names, amounts and currency" in prompt


def test_own_scenario_partner_lets_the_user_raise_the_topic():
    s = _own_scenario()
    p = Partner(s, ChatModel(MOCK, mock_replies=["Hello, what can I do for you?"]))
    p.start()
    assert "Do not raise their topic yourself" in p.messages[1]["content"]
    p2 = Partner(load_interviews()["classic_questions"], ChatModel(MOCK, mock_replies=["Hello."]))
    p2.start()
    assert "Do not raise" not in p2.messages[1]["content"]  # interviews are unchanged


def test_judge_and_prep_get_the_roles_of_an_own_scenario():
    from tesfa import judge, prep
    s = _own_scenario()
    system = judge.build_prompt(s, [{"speaker": "user", "text": "Hi"}])[0]["content"]
    assert "ROLES: the USER is" in system and f"The PARTNER is {s['partner']['name']}" in system
    assert "ROLES: the USER is" in prep.build_prompt(s)


def test_a_question_in_the_middle_of_a_goodbye_does_not_end_the_interview():
    s = load_interviews()["hr_screening"]
    n = len(s["questions"])
    replies = ["Hello."] + ["Why this company?", "What did you build last year?", "How do you handle stress?", "When could you start working with us?", "What salary do you expect?", "Do you prefer remote work?"][:n - 1] + [
        "Could you tell me more about that? Thank you, that is all from my side. [END]", "Thank you, goodbye. [END]"]
    p = Partner(s, ChatModel(MOCK, mock_replies=replies))
    p.start()
    for _ in range(n - 1):
        p.answer("An answer.")
    p.answer("My last main answer.")
    assert not p.finished  # it still asked something, so the user may answer
    last = p.answer("Here is more.")
    assert p.finished and "?" not in last


def test_a_finished_line_never_keeps_a_question():
    from tesfa.partner import without_final_question
    assert without_final_question("Can you tell me more? Thank you, that is all.") == "Thank you, that is all."
    assert "?" not in without_final_question("Any questions for me?")


def test_an_ending_without_a_goodbye_gets_one():
    from tesfa.partner import says_goodbye
    s = load_interviews()["hr_screening"]
    n = len(s["questions"])
    replies = ["Hello. Tell me about yourself."] + s["questions"][1:n] + [
        "We offer a hybrid model, three days in the office. [END]"]
    p = Partner(s, ChatModel(MOCK, mock_replies=replies))
    p.start()
    for _ in range(n):
        last = p.answer("An answer.")
    assert p.finished and last.startswith("We offer a hybrid model") and says_goodbye(last)
    assert says_goodbye("Hvala, javit ćemo se.", "hr") and not says_goodbye("Radimo hibridno.", "hr")


def test_a_question_repeated_even_after_the_note_is_never_shown_twice():
    s = load_interviews()["hr_screening"]
    n = len(s["questions"])
    asked = s["questions"][1:n]
    again = "Understood. " + s["questions"][2]
    replies = ["Hello. Tell me about yourself."] + asked + [again, again]
    p = Partner(s, ChatModel(MOCK, mock_replies=replies))
    p.start()
    for _ in range(n):
        last = p.answer("An answer.")
    assert s["questions"][2] not in last  # every main point had an answer, so it closes instead
    assert p.finished and "Thank you" in last


def test_the_prep_sheet_and_the_partner_are_told_not_to_invent_facts():
    from tesfa.prep import build_prompt as prep_prompt
    from tesfa.partner import build_system_prompt as system_prompt
    from tesfa.scenarios import load_interviews, with_context
    s = with_context(load_interviews()["hr_screening"], "Luka, Python, SQL", "Data intern, hybrid")
    prep = prep_prompt(s, "")
    assert "ONLY facts that are written in the CV" in prep and "(add your own example)" in prep
    assert "do not invent numbers or facts" in system_prompt(s)


def test_the_one_way_interview_asks_every_question_and_never_a_follow_up():
    from tesfa.partner import Partner
    from tesfa.scenarios import load_interviews, with_context

    class FollowsUp:
        """A model that keeps asking a follow-up instead of the next question."""
        def chat(self, messages):
            if any("one-way interview" in m["content"] for m in messages if m["role"] == "system"):
                return "Interesting. Can you tell me more about the tools you used?"
            if any("close the conversation" in m["content"].lower() for m in messages if m["role"] == "system"):
                return "Thank you for your answers. [END]"
            return "Hello. Please introduce yourself and summarise your most relevant experience for this role."

    s = with_context(load_interviews()["one_way_ai"], "cv", "ad")
    p = Partner(s, FollowsUp())
    asked = [p.start()]
    for _ in range(len(s["questions"])):
        asked.append(p.answer("My answer."))
    for q in s["questions"][1:]:
        assert any(q in line for line in asked)
    assert p.finished and "tell me more" not in " ".join(asked).lower()


def test_one_way_questions_are_introduced_as_spoken_words():
    from tesfa.partner import question_label
    assert [question_label(k, 4) for k in range(4)] == ["First question", "Second question", "Third question", "Last question"]
    assert question_label(1, 4, "hr") == "Drugo pitanje" and question_label(3, 4, "it") == "Ultima domanda"


def test_the_other_person_is_not_told_how_the_user_feels():
    from tesfa.llm import ChatModel, ModelConfig
    from tesfa.scenarios import build_custom
    seen = []

    class Spy(ChatModel):
        def chat(self, messages, **kw):
            seen.append(messages[0]["content"])
            return super().chat(messages, **kw)
    reply = ('{"title": "Coffee maker", "partner": {"name": "Alex", "gender": "male", "role": "roommate", "mood": "calm"},'
             ' "user_role": "roommate", "questions": ["Hey, what is up?", "How much is it?", "Who cleans it?", "Deal?"]}')
    build_custom("Coffee maker cost", "my roommate Alex", "split it equally", "a bit worried",
                 Spy(ModelConfig("mock", "mock-model"), mock_replies=[reply]))
    assert "never let them mention or guess it" in seen[0]


def test_stage_notes_are_removed():
    from tesfa.partner import without_stage_notes
    raw = ("You mentioned FastAPI in your skills. Have you used it in a project?\n"
           "(If yes: What did you build with it?)\n(If no: Do you have experience with another Python framework for APIs?)")
    assert without_stage_notes(raw) == "You mentioned FastAPI in your skills. Have you used it in a project?"
    assert without_stage_notes("If yes: what did you build?\nTell me more.") == "Tell me more."
    kept = "Thank you (Vi) for coming. What do you know about us?"
    assert without_stage_notes(kept) == kept


def test_question_numbers_are_not_said():
    from tesfa.partner import without_stage_notes, build_system_prompt
    assert without_stage_notes("Hi Nanbon, thanks for joining. Let's get started. 1. Tell me about yourself.") == \
        "Hi Nanbon, thanks for joining. Let's get started. Tell me about yourself."
    assert without_stage_notes("Got it. 5. Do you have any questions for me?") == "Got it. Do you have any questions for me?"
    assert without_stage_notes("2. Why do you want this job?") == "Why do you want this job?"
    kept = "It is 20 hours a week. We pay 1.5 times for overtime."
    assert without_stage_notes(kept) == kept
    scenario = {"partner": {"name": "Marco", "role": "a recruiter", "mood": "direct"}, "title": "HR", "goal": "g",
                "questions": ["Tell me about yourself.", "Why this job?"], "rubric": []}
    assert "1. Tell me" not in build_system_prompt(scenario) and "- Tell me about yourself." in build_system_prompt(scenario)


def test_follow_ups_never_push_a_main_point_out():
    """Ana once asked three follow-ups in a row; the app now makes sure every main point is asked."""
    from tesfa.partner import asks_main_point
    s = load_interviews()["behavioural"]
    q = s["questions"]
    follow = ["Can you tell me more about that?", "What tools did you use?", "And what was the result?",
              "Who else was involved?", "How long did it take?", "Why was that hard?"]
    replies = ["Hi Nanbon. " + q[0]] + follow + ["Thank you, that is all. [END]"] * 4
    p = Partner(s, ChatModel(MOCK, mock_replies=replies))
    p.start()
    said = []
    while not p.finished:
        said.append(p.answer("A short answer."))
    asked = {asks_main_point(x, s) for x in said} - {None}
    assert asked >= {1, 2, 3}  # every main point after the first was still asked
    assert sum(asks_main_point(x, s) is None for x in said[:-1]) <= 2  # at most two follow-ups


def test_main_point_is_recognised_in_adapted_wording():
    from tesfa.partner import asks_main_point
    s = load_interviews()["hr_screening"]
    assert asks_main_point("Got it. What experience do you have with the main skills in the job ad, like Python and SQL?", s) == 2
    assert asks_main_point("Thanks. Recite mi nešto o sebi.", {**s, "language": "hr"}) == 0
    assert asks_main_point("Can you tell me more about the project?", s) is None


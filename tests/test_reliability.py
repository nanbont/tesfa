"""A busy or broken model must never crash Tesfa: retry, then backup models, then a clean error."""

import pytest

from tesfa.llm import ChatModel, ModelConfig, ModelUnavailable, chat_json, parse_fallbacks
from tesfa.partner import Partner
from tesfa.scenarios import load_interviews


class Busy(Exception):
    status_code = 503


class WrongModel(Exception):
    status_code = 404


class FakeClient:
    """Pretends to be an OpenAI client. Plays a list of outcomes: an exception or a reply text."""

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        message = type("M", (), {"content": outcome})
        return type("R", (), {"choices": [type("C", (), {"message": message})]})


def make(clients, fallbacks=()):
    cfg = ModelConfig("gemini", "main-model", 0.7, list(fallbacks))
    return ChatModel(cfg, client_factory=lambda provider: clients[provider], sleep=lambda s: None)


def test_busy_server_is_retried():
    client = FakeClient([Busy(), Busy(), "hello"])
    m = make({"gemini": client})
    assert m.chat([{"role": "user", "content": "hi"}]) == "hello"
    assert client.calls == 3 and m.last_used == ("gemini", "main-model")


def test_backup_model_takes_over():
    gemini = FakeClient([Busy(), Busy(), Busy(), "from backup gemini"])
    m = make({"gemini": gemini}, fallbacks=[("gemini", "backup-model")])
    assert m.chat([]) == "from backup gemini"
    assert m.last_used == ("gemini", "backup-model")


def test_wrong_model_name_skips_straight_to_backup():
    gemini = FakeClient([WrongModel()])
    nebius = FakeClient(["from nebius"])
    m = make({"gemini": gemini, "nebius": nebius}, fallbacks=[("nebius", "open-model")])
    assert m.chat([]) == "from nebius"
    assert gemini.calls == 1  # no pointless retries on a wrong name


def test_everything_down_raises_clean_error():
    m = make({"gemini": FakeClient([Busy()] * 3)})
    with pytest.raises(ModelUnavailable):
        m.chat([])


def test_bad_json_is_asked_again():
    m = make({"gemini": FakeClient(["sorry, no json", '{"ok": true}'])})
    data, raw = chat_json(m, [])
    assert data == {"ok": True}


def test_failed_turn_does_not_corrupt_the_conversation():
    scenario = load_interviews()["behavioural"]
    client = FakeClient(["Hello, first question?", Busy(), Busy(), Busy(), "Thanks. Next question?"])
    partner = Partner(scenario, make({"gemini": client}))
    partner.start()
    with pytest.raises(ModelUnavailable):
        partner.answer("My answer")
    assert len(partner.transcript()) == 1  # the unsent answer was removed, nothing half-saved
    partner.answer("My answer")  # sending again works normally
    assert [t["speaker"] for t in partner.transcript()] == ["partner", "user", "partner"]


def test_fallback_setting_is_parsed():
    assert parse_fallbacks("gemini:a-model, nebius:org/b-model") == [("gemini", "a-model"), ("nebius", "org/b-model")]
    with pytest.raises(ValueError):
        parse_fallbacks("unknown:x")

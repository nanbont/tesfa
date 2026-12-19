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
    return ChatModel(cfg, client_factory=lambda provider, timeout=60: clients[provider], sleep=lambda s: None)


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


class RecordingClient(FakeClient):
    """Also remembers the settings each request was sent with."""

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return super().create(**kwargs)


def test_partner_thinks_little_and_judge_keeps_default(monkeypatch):
    from tesfa.llm import config_from_env
    monkeypatch.setenv("PARTNER_PROVIDER", "gemini")
    monkeypatch.setenv("JUDGE_PROVIDER", "gemini")
    partner, judge_cfg = config_from_env("PARTNER"), config_from_env("JUDGE")
    assert (partner.reasoning, partner.timeout) == ("low", 10.0)
    assert (judge_cfg.reasoning, judge_cfg.timeout) == (None, 60.0)


def test_thinking_level_is_sent_to_gemini_only():
    gemini, nebius = RecordingClient(["hi"]), RecordingClient(["hi"])
    cfg = ModelConfig("gemini", "g", 0.7, [], reasoning="low")
    ChatModel(cfg, client_factory=lambda p, t=60: gemini, sleep=lambda s: None).chat([])
    assert gemini.last_kwargs["reasoning_effort"] == "low"
    cfg = ModelConfig("nebius", "n", 0.7, [], reasoning="low")
    ChatModel(cfg, client_factory=lambda p, t=60: nebius, sleep=lambda s: None).chat([])
    assert "reasoning_effort" not in nebius.last_kwargs


def test_voice_uses_the_reliable_path():
    from tesfa import voice
    client = RecordingClient([Busy(), "um I built the login page"])
    cfg = ModelConfig("gemini", "voice-model", 0.0, [], reasoning="low", timeout=20)
    model = ChatModel(cfg, client_factory=lambda p, t=60: client, sleep=lambda s: None)
    assert voice.transcribe(b"RIFF fake wav", model) == "um I built the login page"
    sent = client.last_kwargs["messages"][0]["content"]
    assert sent[1]["type"] == "input_audio" and sent[1]["input_audio"]["format"] == "wav"


class QuotaUsed(Exception):
    status_code = 429


def test_used_up_quota_skips_to_next_model_without_retries():
    main = FakeClient([QuotaUsed()])
    backup = FakeClient(["from backup"])
    clients = {"gemini": None}
    cfg = ModelConfig("gemini", "main", 0.7, [("nebius", "backup")])
    m = ChatModel(cfg, client_factory=lambda p, t=60: {"gemini": main, "nebius": backup}[p], sleep=lambda s: None)
    assert m.chat([]) == "from backup" and main.calls == 1


def test_last_model_still_retries_on_quota():
    only = FakeClient([QuotaUsed(), "ok"])
    m = make({"gemini": only})
    assert m.chat([]) == "ok" and only.calls == 2


def test_error_reason_never_shows_a_key():
    from tesfa.llm import _reason
    msg = _reason(ValueError("API key not valid. key=AIzaSyFAKEFAKE123 please check"))
    assert "API key not valid" in msg and "AIza" not in msg


class APITimeoutError(Exception):
    """Same name as the OpenAI SDK's timeout error."""


def test_slow_reply_moves_to_backup_without_waiting_again():
    main = FakeClient([APITimeoutError()])
    backup = FakeClient(["from backup"])
    cfg = ModelConfig("gemini", "main", 0.7, [("nebius", "backup")])
    m = ChatModel(cfg, client_factory=lambda p, t=60: {"gemini": main, "nebius": backup}[p], sleep=lambda s: None)
    assert m.chat([]) == "from backup" and main.calls == 1


def test_slow_reply_on_the_last_model_is_retried():
    only = FakeClient([APITimeoutError(), "ok"])
    m = make({"gemini": only})
    assert m.chat([]) == "ok" and only.calls == 2


def test_transcription_gives_up_fast_when_gemini_is_slow():
    from tesfa.voice import voice_config
    cfg = voice_config()
    assert cfg.attempts == 1 and cfg.timeout <= 12

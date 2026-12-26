"""Each partner gets a matching voice and picture; a failing voice service falls back safely."""

import base64
import json

import pytest

from tesfa import voice
from tesfa.avatars import avatar_svg
from tesfa.scenarios import load_interviews

INTERVIEWS = load_interviews()


def test_partners_get_matching_voices():
    assert voice.voice_for(INTERVIEWS["hr_screening"]["partner"]) == voice.VOICES["male"]      # Marco
    assert voice.voice_for(INTERVIEWS["behavioural"]["partner"]) == voice.VOICES["female"]     # Ana
    assert voice.voice_for(INTERVIEWS["one_way_ai"]["partner"]) == voice.VOICES["neutral"]     # system
    assert voice.voice_for({"voice": "Orus"}) == "Orus"


def test_avatars_differ_by_kind():
    male = avatar_svg(INTERVIEWS["hr_screening"]["partner"])
    female = avatar_svg(INTERVIEWS["behavioural"]["partner"])
    system = avatar_svg(INTERVIEWS["one_way_ai"]["partner"])
    assert len({male, female, system}) == 3 and 'aria-label="Marco"' in male


def test_audio_is_found_in_any_reply_shape():
    pcm = b"\x00\x01" * 200
    reply = {"outputs": [{"content": [{"type": "audio", "data": base64.b64encode(pcm).decode()}]}]}
    assert voice._find_audio(json.loads(json.dumps(reply))) == pcm
    wav = voice._wav_from_pcm(pcm)
    assert wav[:4] == b"RIFF" and wav.endswith(pcm)


def test_voice_service_failure_falls_back(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake")
    monkeypatch.setattr(voice, "speak_gemini", lambda text, v: (_ for _ in ()).throw(TimeoutError()))
    monkeypatch.setattr(voice, "speak_gtts", lambda text, lang="en": (b"mp3", "audio/mp3"))
    assert voice.speak("Hello", {"gender": "female"}) == (b"mp3", "audio/mp3")


def test_transcript_keeps_only_the_words():
    from tesfa.voice import clean_transcript
    noisy = 'It sounds like "teach the teacher". Let me check 0:19. Looks accurate.\n{"transcript": "I built the login page."}'
    assert clean_transcript(noisy) == "I built the login page."
    assert clean_transcript('{"transcript": ""}') == ""
    assert clean_transcript("Bahasa Indonesia\n\nUh, I already built a booking page.") == "Uh, I already built a booking page."


def test_recording_length_in_seconds():
    import io
    import wave
    from tesfa.voice import wav_seconds
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"\x00\x00" * 16000 * 3)
    assert round(wav_seconds(buf.getvalue())) == 3


def test_male_partner_never_gets_the_female_backup_voice(monkeypatch):
    import pytest
    from tesfa import voice
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setenv("TTS", "gemini")
    def fail(*a, **k):
        raise RuntimeError("quota")
    monkeypatch.setattr(voice, "speak_gemini", fail)
    monkeypatch.setattr(voice, "speak_gtts", lambda text, lang="en": (b"mp3", "audio/mp3"))
    with pytest.raises(voice.NoMatchingVoice):
        voice.speak("Hello", {"name": "Marco", "gender": "male"})
    assert voice.speak("Hello", {"name": "Ana", "gender": "female"}) == (b"mp3", "audio/mp3")


def test_browser_words_are_used_only_when_they_cover_the_recording():
    from tesfa.recorder import browser_words_complete
    whole = "I studied business in Bologna and I did a marketing internship at a startup for four months"
    assert browser_words_complete(whole, 8)
    assert not browser_words_complete("Well, we have a, uh, uh,", 20)  # the browser lost most of the answer
    assert not browser_words_complete("yes", 1)


def test_hint_words_keep_the_technical_words_of_the_cv():
    hints = voice.hint_words("I used Python, Pandas and scikit-learn. Backend in Node.js and FastAPI.", "Junior role")
    for w in ["Pandas", "scikit-learn", "Node.js", "FastAPI"]:
        assert w in hints
    assert "used" not in hints


def test_whisper_is_used_first_when_there_is_a_groq_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.setattr(voice, "transcribe_whisper", lambda wav, lang, hints: "I built the login page")
    assert voice.transcribe(b"RIFF fake", lang="en") == "I built the login page"


def test_failed_whisper_without_a_backup_key_is_reported(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "x")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(voice, "transcribe_whisper", lambda *a: (_ for _ in ()).throw(TimeoutError()))
    with pytest.raises(voice.ModelUnavailable):
        voice.transcribe(b"RIFF fake", lang="en")


def test_neural_voice_matches_gender_and_language():
    assert voice.edge_voice({"gender": "female"}, "hr") == "hr-HR-GabrijelaNeural"
    assert voice.edge_voice({"gender": "male"}, "it") == "it-IT-DiegoNeural"
    assert voice.edge_voice({"gender": "female"}, "en") == "en-US-AvaNeural"
    assert voice.edge_voice({}, "xx").startswith("en-US")


def test_neural_voice_first_then_the_old_voices(monkeypatch):
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: (b"mp3", 2.5))
    assert voice.speak_timed("Hello", {"gender": "male"}) == (b"mp3", "audio/mpeg", 2.5)
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: (_ for _ in ()).throw(TimeoutError()))
    monkeypatch.setattr(voice, "speak", lambda text, p, lang, any_voice=False: (b"wav", "audio/wav"))
    assert voice.speak_timed("Hello", {"gender": "female"}) == (b"wav", "audio/wav", None)


def test_neural_voice_is_tried_twice_before_the_backup(monkeypatch):
    calls = []

    def flaky(text, v, timeout=5.0):
        calls.append(1)
        if len(calls) == 1:
            raise TimeoutError()
        return b"mp3", 1.5
    monkeypatch.setattr(voice, "speak_edge", flaky)
    assert voice.speak_timed("Thanks, Lena.", {"gender": "male"}) == (b"mp3", "audio/mpeg", 1.5)
    assert len(calls) == 2


def test_long_lines_get_more_time_for_the_neural_voice():
    assert voice.edge_timeout("Hello.") == pytest.approx(5.06)
    assert voice.edge_timeout("x" * 300) == 8.0
    assert voice.edge_timeout("x" * 2000) == 9.0
    # the second try is shorter, so the backup voice comes sooner when the service stays slow
    assert voice.edge_timeout("Hello.", second=True) == pytest.approx(4.04)
    assert voice.edge_timeout("x" * 2000, second=True) == 6.0


@pytest.fixture(autouse=True)
def _fresh_voice_state(monkeypatch):
    monkeypatch.setattr(voice, "_gemini_voice_off_until", 0.0)
    monkeypatch.setattr(voice, "RETRY_PAUSE", 0.0)
    monkeypatch.delenv("AZURE_SPEECH_KEY", raising=False)
    monkeypatch.delenv("AZURE_SPEECH_REGION", raising=False)


def test_azure_gives_the_same_voice_when_the_free_service_fails(monkeypatch):
    monkeypatch.setenv("AZURE_SPEECH_KEY", "k")
    monkeypatch.setenv("AZURE_SPEECH_REGION", "westeurope")
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: (_ for _ in ()).throw(TimeoutError()))
    used = []
    monkeypatch.setattr(voice, "speak_azure", lambda text, v: (used.append(v), (b"mp3", 3.0))[1])
    assert voice.speak_timed("Hello", {"gender": "male"}, "hr") == (b"mp3", "audio/mpeg", 3.0)
    assert used == ["hr-HR-SreckoNeural"]  # exactly the voice the partner had


def test_without_an_azure_key_nothing_changes(monkeypatch):
    called = []
    monkeypatch.setattr(voice, "speak_azure", lambda text, v: called.append(1))
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: (b"mp3", 2.0))
    assert voice.speak_timed("Hello", {"gender": "female"})[1] == "audio/mpeg" and not called


def test_a_failed_gemini_voice_is_not_tried_again_at_once(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setenv("TTS", "gemini")
    calls = []

    def fail(text, v):
        calls.append(1)
        raise TimeoutError()
    monkeypatch.setattr(voice, "speak_gemini", fail)
    monkeypatch.setattr(voice, "speak_gtts", lambda text, lang="en": (b"wav", "audio/mpeg"))
    voice.speak("Hi", {"gender": "female"})
    voice.speak("Hi again", {"gender": "female"})
    assert len(calls) == 1
    with pytest.raises(voice.NoMatchingVoice):
        voice.speak("Hi", {"gender": "male"})


def test_azure_request_is_built_correctly(monkeypatch):
    monkeypatch.setenv("AZURE_SPEECH_KEY", "secret")
    monkeypatch.setenv("AZURE_SPEECH_REGION", "westeurope")
    seen = {}

    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"x" * 6000  # 6000 bytes at 48 kbit/s = 1 second

    def fake_open(request, timeout):
        seen["url"], seen["body"], seen["headers"] = request.full_url, request.data.decode(), request.headers
        return Reply()
    monkeypatch.setattr(voice.urllib.request, "urlopen", fake_open)
    audio, seconds = voice.speak_azure("Fish & chips <now>", "en-US-AndrewNeural")
    assert seen["url"] == "https://westeurope.tts.speech.microsoft.com/cognitiveservices/v1"
    assert "Fish &amp; chips &lt;now&gt;" in seen["body"] and "en-US-AndrewNeural" in seen["body"]
    assert seconds == 1.0


def test_phones_are_recognised_and_computers_keep_the_normal_player():
    from tesfa.player import PHONE
    assert PHONE.search("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) CriOS/131 Mobile/15E148 Safari/604.1")
    assert PHONE.search("Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile Safari/537.36")
    assert not PHONE.search("Mozilla/5.0 (X11; Linux x86_64) Chrome/131 Safari/537.36")
    assert not PHONE.search("Mozilla/5.0 (Windows NT 10.0; Win64; x64) Firefox/133.0")


def test_the_unlock_sound_is_a_valid_silent_wav():
    import base64
    from tesfa.player import SILENT
    raw = base64.b64decode(SILENT.split(",", 1)[1])
    assert raw[:4] == b"RIFF" and raw[8:12] == b"WAVE" and set(raw[44:]) == {0}


def test_on_iphone_the_recording_starts_inside_the_tap_without_browser_recognition():
    from tesfa import recorder
    js = recorder.JS
    assert "if (!SR || IOS) return;" in js
    assert js.index("ctx = new (window.AudioContext") < js.index("getUserMedia")  # made in the tap, before waiting


def test_the_neural_voice_waits_a_moment_before_its_second_try(monkeypatch):
    waits, calls = [], []
    monkeypatch.setattr(voice.time, "sleep", waits.append)
    monkeypatch.setattr(voice, "RETRY_PAUSE", 0.5)

    def busy(text, v, timeout=5.0):
        calls.append(1)
        if len(calls) < 2:
            raise ConnectionError("closed before audio")
        return b"mp3", 2.0
    monkeypatch.setattr(voice, "speak_edge", busy)
    assert voice.speak_timed("Hello", {"gender": "male"}) == (b"mp3", "audio/mpeg", 2.0)
    assert waits == [0.5] and len(calls) == 2  # one short wait, no third try


def test_on_a_phone_a_backup_voice_is_better_than_silence(monkeypatch):
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: (_ for _ in ()).throw(TimeoutError()))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(voice, "speak_gtts", lambda text, lang="en": (b"mp3", "audio/mpeg"))
    assert voice.speak_timed("Hello", {"gender": "male"}, any_voice=True)[0] == b"mp3"
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setenv("TTS", "gemini")
    monkeypatch.setattr(voice, "speak_gemini", lambda text, v: (_ for _ in ()).throw(TimeoutError()))
    with pytest.raises(voice.NoMatchingVoice):  # on a computer the browser speaks with a male voice instead
        voice.speak_timed("Hello", {"gender": "male"})


def test_safari_on_a_mac_gets_the_tap_player_but_chrome_on_a_mac_does_not():
    from tesfa.player import MAC_SAFARI
    assert MAC_SAFARI.search("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Safari/605.1.15")
    assert not MAC_SAFARI.search("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
    assert not MAC_SAFARI.search("Mozilla/5.0 (Macintosh; Intel Mac OS X 14.5; rv:133.0) Gecko/20100101 Firefox/133.0")
    assert not MAC_SAFARI.search("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 Chrome/131.0 Safari/537.36 Edg/131.0")


def test_an_english_answer_in_other_letters_is_not_sent():
    assert voice.looks_garbled("Yes, one time, herr, Thú learn SQL, Thú rætti hverju for reminder sin lón?", "en")
    assert not voice.looks_garbled("I cleaned data for Primorje-Gorski Kotar County in a café.", "en")
    assert not voice.looks_garbled("Radio sam na recepciji u Opatiji, gdje sam čekirao goste.", "hr")


def test_azure_speaks_first_when_a_key_is_set(monkeypatch):
    monkeypatch.setenv("AZURE_SPEECH_KEY", "k")
    monkeypatch.setenv("AZURE_SPEECH_REGION", "germanywestcentral")
    edge_calls = []
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: edge_calls.append(1))
    monkeypatch.setattr(voice, "speak_azure", lambda text, v: (b"mp3", 2.0))
    assert voice.speak_timed("Hello", {"gender": "male"}) == (b"mp3", "audio/mpeg", 2.0)
    assert not edge_calls  # the free service is only the backup


def test_free_neural_voice_is_the_backup_when_azure_fails(monkeypatch):
    monkeypatch.setenv("AZURE_SPEECH_KEY", "k")
    monkeypatch.setenv("AZURE_SPEECH_REGION", "germanywestcentral")
    monkeypatch.setattr(voice, "speak_azure", lambda text, v: (_ for _ in ()).throw(TimeoutError()))
    used = []
    monkeypatch.setattr(voice, "speak_edge", lambda text, v, timeout=5.0: (used.append(v), (b"mp3", 2.0))[1])
    assert voice.speak_timed("Hello", {"gender": "male"}, "it")[0] == b"mp3"
    assert used == ["it-IT-DiegoNeural"]

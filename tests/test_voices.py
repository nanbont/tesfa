"""Each partner gets a matching voice and picture; a failing voice service falls back safely."""

import base64
import json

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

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
    monkeypatch.setattr(voice, "speak_gtts", lambda text: (b"mp3", "audio/mp3"))
    assert voice.speak("Hello", {"gender": "male"}) == (b"mp3", "audio/mp3")

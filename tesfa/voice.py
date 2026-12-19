"""Voice in and out, turn by turn.

Speech to text: the recorded answer (16 kHz WAV from the mic) is sent to a
Gemini model as audio and comes back as text. It goes through the same
reliable path as every other model call: a short time limit, retries,
backup models, and a clean error the app can turn into a friendly note.

Text to speech: each partner has their own voice (for example Marco sounds
male, Ana female). Gemini's speech model is used when a key is set. If it
fails for any reason, gTTS (one standard voice) is used instead, so the
partner is always heard.
"""

import base64
import io
import json
import logging
import os
import struct
import urllib.request

from .llm import ChatModel, ModelConfig, extract_json, parse_fallbacks

log = logging.getLogger("tesfa.voice")

PROMPT = ("Transcribe this spoken answer word for word, in the language it is spoken, including filler words "
          "such as 'um' and 'uh'. Do not add notes, checks, timestamps or the name of the language. "
          'Return ONLY JSON: {"transcript": "<the words>"}. If there is no speech, return {"transcript": ""}.')

# Gemini prebuilt voices used by Tesfa, grouped by how they sound.
VOICES = {"male": "Puck", "female": "Kore", "neutral": "Charon"}
TTS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def voice_config() -> ModelConfig:
    """Transcription only needs to write down words, so it runs fast: little thinking, short time limit.

    The user is waiting with the answer already said, so each model gets one try of
    at most 12 seconds. If Gemini is slow, the user sees the message to record again
    or type after about 25 seconds, not after more than a minute.
    """
    model = os.getenv("VOICE_MODEL") or os.getenv("PARTNER_MODEL", "")
    return ModelConfig(
        provider="gemini",
        model=model,
        temperature=0.0,
        fallbacks=parse_fallbacks(os.getenv("VOICE_FALLBACKS", "")),
        reasoning=os.getenv("VOICE_REASONING", "low").strip().lower() or None,
        timeout=float(os.getenv("VOICE_TIMEOUT", "12")),
        attempts=1,
    )


def transcribe(wav_bytes: bytes, model: ChatModel | None = None) -> str:
    """Turn a recorded answer into text. Raises ModelUnavailable if every model fails."""
    model = model or ChatModel(voice_config())
    audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
    raw = model.chat([{"role": "user", "content": [
        {"type": "text", "text": PROMPT},
        {"type": "input_audio", "input_audio": {"data": audio_b64, "format": "wav"}},
    ]}])
    return clean_transcript(raw)


def clean_transcript(raw: str) -> str:
    """Keep only the transcript. Any notes the model wrote around it (its own checks) are thrown away."""
    try:
        return str(extract_json(raw).get("transcript", "")).strip()
    except ValueError:
        # no JSON: keep the last paragraph, which is where a plain transcript ends up
        parts = [x.strip() for x in raw.strip().split("\n\n") if x.strip()]
        return parts[-1] if parts else ""


def wav_seconds(wav_bytes: bytes) -> float:
    """Length of a recording in seconds (for the answer timer)."""
    import wave
    try:
        with wave.open(io.BytesIO(wav_bytes)) as w:
            return w.getnframes() / float(w.getframerate())
    except (wave.Error, EOFError):
        return 0.0


def voice_for(partner: dict) -> str:
    """The Gemini voice for a partner: an explicit 'voice', else one that fits their 'gender'."""
    return partner.get("voice") or VOICES.get(str(partner.get("gender", "")).lower(), VOICES["neutral"])


def _wav_from_pcm(pcm: bytes, rate: int = 24000) -> bytes:
    """Wrap raw 16-bit mono PCM in a WAV header so the browser can play it."""
    header = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack(
        "<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16) + b"data" + struct.pack("<I", len(pcm))
    return header + pcm


def _find_audio(node) -> bytes | None:
    """Find the base64 audio anywhere in the JSON reply (the exact field layout can change)."""
    if isinstance(node, dict):
        for key in ("data", "audio", "inline_data", "inlineData"):
            value = node.get(key)
            if isinstance(value, str) and len(value) > 200:
                try:
                    return base64.b64decode(value)
                except ValueError:
                    pass
        node = list(node.values())
    if isinstance(node, list):
        for item in node:
            found = _find_audio(item)
            if found:
                return found
    return None


def speak_gemini(text: str, voice: str, timeout: float = 15.0) -> tuple[bytes, str]:
    """Gemini text to speech with a chosen voice. Returns (audio bytes, mime type)."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("no GEMINI_API_KEY")
    body = {
        "model": os.getenv("TTS_MODEL", "gemini-3.8-flash-lite-tts"),
        "input": [{"type": "user_input", "content": [{"type": "text", "text": text}]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice}]},
    }
    request = urllib.request.Request(TTS_URL, data=json.dumps(body).encode(), method="POST",
                                     headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read()
        content_type = response.headers.get("Content-Type", "")
    if payload[:4] == b"RIFF":  # the reply is the WAV file itself
        return payload, "audio/wav"
    audio = _find_audio(json.loads(payload)) if "json" in content_type or payload[:1] == b"{" else None
    if not audio:
        raise ValueError("no audio found in the speech reply")
    return (audio if audio[:4] == b"RIFF" else _wav_from_pcm(audio)), "audio/wav"


def speak_gtts(text: str, lang: str = "en") -> tuple[bytes, str]:
    """Backup voice: gTTS has one standard voice, but it always works when online."""
    from gtts import gTTS

    buffer = io.BytesIO()
    gTTS(text=text, lang=lang, timeout=10).write_to_fp(buffer)
    return buffer.getvalue(), "audio/mp3"


class NoMatchingVoice(Exception):
    """The partner's own voice failed and the backup voice would not match them (for example a male partner)."""


def speak(text: str, partner: dict | None = None, lang: str = "en") -> tuple[bytes, str]:
    """The partner's reply as speech, in their own voice when possible.

    The backup voice (gTTS) sounds female. It is used only when it matches the partner;
    for a male partner Tesfa stays silent rather than use the wrong voice (the caption is still shown).
    """
    partner = partner or {}
    if os.getenv("TTS", "gemini") == "browser":  # always use the browser's voice (saves AI quota)
        raise NoMatchingVoice("browser voice chosen")
    if os.getenv("GEMINI_API_KEY") and os.getenv("TTS", "gemini") == "gemini":
        try:
            return speak_gemini(text, voice_for(partner))
        except Exception as error:  # noqa: BLE001 - fall back to the standard voice if it fits
            log.warning("Gemini voice failed (%s: %s)", type(error).__name__, str(error)[:200])
            if str(partner.get("gender", "")).lower() == "male":
                raise NoMatchingVoice("no male backup voice") from error
    return speak_gtts(text, lang)

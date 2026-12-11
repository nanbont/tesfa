"""Voice in and out, turn by turn.

Speech to text: the recorded answer (16 kHz WAV from the mic) is sent to a
Gemini model as audio and comes back as text. It goes through the same
reliable path as every other model call: a short time limit, retries,
backup models, and a clean error the app can turn into a friendly note.

Text to speech: gTTS turns the partner's reply into an MP3.
"""

import base64
import io
import os

from .llm import ChatModel, ModelConfig, parse_fallbacks

PROMPT = ("Transcribe this spoken answer word for word, including filler words such as 'um' and 'uh'. "
          "Return only the transcript, with no comments.")


def voice_config() -> ModelConfig:
    """Transcription only needs to write down words, so it runs fast: little thinking, short time limit."""
    model = os.getenv("VOICE_MODEL") or os.getenv("PARTNER_MODEL", "")
    return ModelConfig(
        provider="gemini",
        model=model,
        temperature=0.0,
        fallbacks=parse_fallbacks(os.getenv("VOICE_FALLBACKS", "")),
        reasoning=os.getenv("VOICE_REASONING", "low").strip().lower() or None,
        timeout=float(os.getenv("VOICE_TIMEOUT", "20")),
    )


def transcribe(wav_bytes: bytes, model: ChatModel | None = None) -> str:
    """Turn a recorded answer into text. Raises ModelUnavailable if every model fails."""
    model = model or ChatModel(voice_config())
    audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
    return model.chat([{"role": "user", "content": [
        {"type": "text", "text": PROMPT},
        {"type": "input_audio", "input_audio": {"data": audio_b64, "format": "wav"}},
    ]}])


def speak(text: str, lang: str = "en") -> bytes:
    """Turn the partner's reply into MP3 bytes (with a time limit, so it never blocks the page)."""
    from gtts import gTTS

    buffer = io.BytesIO()
    gTTS(text=text, lang=lang, timeout=10).write_to_fp(buffer)
    return buffer.getvalue()

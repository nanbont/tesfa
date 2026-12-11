"""Voice in and out, turn by turn.

Speech to text: the recorded answer is sent to Gemini as audio and returned as
text (Gemini accepts audio through its OpenAI-compatible API).
Text to speech: gTTS turns the interviewer's reply into an MP3 to play.

Status: first version. The text path is the tested core; voice is checked
separately in the evaluation (word accuracy on hand-checked recordings).
"""

import base64
import io
import os


def transcribe(wav_bytes: bytes) -> str:
    """Turn a recorded answer (WAV bytes from the mic) into text."""
    from openai import OpenAI

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Voice input needs GEMINI_API_KEY in your .env file.")
    client = OpenAI(api_key=key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
    audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
    response = client.chat.completions.create(
        model=os.getenv("VOICE_MODEL", os.getenv("PARTNER_MODEL", "")),
        temperature=0,
        messages=[{"role": "user", "content": [
            {"type": "text", "text": "Transcribe this answer word for word, including filler words such as 'um'. Return only the transcript."},
            {"type": "input_audio", "input_audio": {"data": audio_b64, "format": "wav"}},
        ]}],
    )
    return (response.choices[0].message.content or "").strip()


def speak(text: str, lang: str = "en") -> bytes:
    """Turn the interviewer's reply into MP3 bytes."""
    from gtts import gTTS

    buffer = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buffer)
    return buffer.getvalue()

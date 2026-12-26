"""Voice in and out, turn by turn.

Speech to text: the recorded answer (16 kHz WAV from the mic) is written down
on the server, so it works the same in every browser. Whisper on Groq is used
first (a model made only for speech, free and fast). If there is no Groq key or
Groq fails, a Gemini model writes it down instead, through the same reliable
path as every other model call.

Text to speech: each partner has their own voice (for example Marco sounds
male, Ana female), in the language of the conversation. Microsoft's neural
voices come first: from Azure Speech, the official service, when a key is set, and
otherwise (or if Azure fails) from the free edge-tts service, so the partner keeps the
same voice. Then Gemini's speech model, then gTTS. If no voice fits, the visitor's
browser speaks.
"""

import asyncio
import base64
import concurrent.futures
import io
import json
import logging
import os
import re
import struct
import time
import urllib.request
from xml.sax.saxutils import escape

from .llm import ChatModel, ModelConfig, ModelUnavailable, extract_json, parse_fallbacks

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


GROQ_URL = "https://api.groq.com/openai/v1"


def whisper_ready() -> bool:
    return bool(os.getenv("GROQ_API_KEY"))


def hint_words(*texts: str, limit: int = 40) -> str:
    """Names and technical words from the CV and the job ad (FastAPI, scikit-learn, Node.js, ...).

    Whisper takes them as a hint, so it spells them the way the candidate's CV does.
    """
    seen, words = set(), []
    for text in texts:
        for w in re.findall(r"[A-Za-z][A-Za-z0-9+#.\-]*[A-Za-z0-9+#]", text or ""):
            if (w[0].isupper() or any(c.isdigit() or c in "+#.-" for c in w) or any(c.isupper() for c in w[1:])) \
                    and w.lower() not in seen:
                seen.add(w.lower())
                words.append(w)
    return ", ".join(words[:limit])


def transcribe_whisper(wav_bytes: bytes, lang: str = "en", hints: str = "", timeout: float = 10.0) -> str:
    """Whisper on Groq: one try with a short time limit, so a problem is noticed fast."""
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=GROQ_URL, timeout=timeout, max_retries=0)
    extra = {"prompt": hints[:800]} if hints else {}
    result = client.audio.transcriptions.create(
        model=os.getenv("STT_MODEL", "whisper-large-v3-turbo"), file=("answer.wav", wav_bytes, "audio/wav"),
        language=lang, temperature=0, **extra)
    return (getattr(result, "text", "") or "").strip()


def looks_garbled(text: str, lang: str = "en") -> bool:
    """True if an English answer came back in letters English does not use (for example "Thú rætti hverju").
    Whisper sometimes turns unclear speech into words of another language; such a text is not sent."""
    if lang != "en":
        return False  # Croatian and Italian use accented letters themselves
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    odd = sum(1 for c in letters if ord(c) > 127)
    return odd / len(letters) > 0.04 or any(c in text for c in "þðæøÞÐÆØ")


def transcribe(wav_bytes: bytes, model: ChatModel | None = None, lang: str = "en", hints: str = "") -> str:
    """Turn a recorded answer into text: Whisper first, then Gemini. Raises ModelUnavailable if all fail."""
    if model is None and whisper_ready():
        try:
            text = transcribe_whisper(wav_bytes, lang, hints)
            log.info("voice in written by Whisper (Groq)")
            return text
        except Exception as error:  # noqa: BLE001 - Gemini below is the backup
            log.warning("Whisper failed (%s: %s)", type(error).__name__, str(error)[:200])
        if not os.getenv("GEMINI_API_KEY"):
            raise ModelUnavailable("Whisper failed and there is no backup key")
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


# Microsoft neural voices (edge-tts): a male and a female voice in every language of Tesfa.
EDGE_VOICES = {
    "en": {"male": "en-US-AndrewNeural", "female": "en-US-AvaNeural", "neutral": "en-US-EmmaNeural"},
    "hr": {"male": "hr-HR-SreckoNeural", "female": "hr-HR-GabrijelaNeural", "neutral": "hr-HR-GabrijelaNeural"},
    "it": {"male": "it-IT-DiegoNeural", "female": "it-IT-ElsaNeural", "neutral": "it-IT-IsabellaNeural"},
}


def edge_voice(partner: dict | None, lang: str = "en") -> str:
    voices = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    return voices.get(str((partner or {}).get("gender", "")).lower(), voices["neutral"])


def speak_edge(text: str, voice: str, timeout: float = 10.0) -> tuple[bytes, float]:
    """Speech from a Microsoft neural voice, and how long it lasts (from the word timings)."""
    import edge_tts

    async def run():
        audio, end = bytearray(), 0.0
        async for chunk in edge_tts.Communicate(text, voice, connect_timeout=4, max_retries=0).stream():
            if chunk["type"] == "audio":
                audio += chunk["data"]
            elif "offset" in chunk:
                end = max(end, (chunk["offset"] + chunk.get("duration", 0)) / 10_000_000)
        return bytes(audio), end

    # its own thread and event loop, so it never clashes with the app's
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        audio, end = pool.submit(asyncio.run, asyncio.wait_for(run(), timeout)).result(timeout + 2)
    if not audio:
        raise ValueError("no audio")
    return audio, end or max(1.0, len(text.split()) / 2.6)


def edge_timeout(text: str, second: bool = False) -> float:
    """Seconds allowed for one neural voice try. A long line (a goodbye, a long question) needs more time
    to arrive than a short one, so a slow but working voice is not mistaken for a broken one.
    The second try is shorter: if the service is still slow, the backup voice should speak soon,
    because a long silence feels like the app has stopped."""
    if second:
        return min(6.0, 4.0 + len(text) / 150)
    return min(9.0, 5.0 + len(text) / 100)


AZURE_FORMAT = "audio-24khz-48kbitrate-mono-mp3"  # constant bit rate, so the length follows from the size


def azure_ready() -> bool:
    return bool(os.getenv("AZURE_SPEECH_KEY") and os.getenv("AZURE_SPEECH_REGION"))


def speak_azure(text: str, voice: str, timeout: float = 6.0) -> tuple[bytes, float]:
    """The same Microsoft neural voice through Azure Speech (official service, free plan: 0.5 M characters a month)."""
    region = os.environ["AZURE_SPEECH_REGION"].strip()
    ssml = (f"<speak version='1.0' xml:lang='{voice[:5]}'><voice name='{voice}'>"
            f"{escape(text)}</voice></speak>").encode("utf-8")
    request = urllib.request.Request(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1", data=ssml, method="POST",
        headers={"Ocp-Apim-Subscription-Key": os.environ["AZURE_SPEECH_KEY"].strip(),
                 "Content-Type": "application/ssml+xml", "X-Microsoft-OutputFormat": AZURE_FORMAT,
                 "User-Agent": "tesfa"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        audio = response.read()
    if not audio:
        raise ValueError("no audio")
    return audio, max(1.0, len(audio) * 8 / 48000)


RETRY_PAUSE = 0.5  # seconds before the second neural voice try


def speak_timed(text: str, partner: dict | None = None, lang: str = "en",
                any_voice: bool = False) -> tuple[bytes, str, float | None]:
    """The partner's reply as speech and its length in seconds (None if unknown).

    With an Azure Speech key, the official Microsoft service speaks first: it is fast and reliable,
    and the free plan covers far more than the app needs. The same neural voice through the free
    edge-tts service is the backup, so the partner keeps the same voice either way. Without a key,
    edge-tts is tried twice.
    any_voice: on phones the browser's own voice is often silent, so a backup voice of the other
    gender is better than no voice at all.
    """
    name = edge_voice(partner, lang)
    tries = []
    if azure_ready():
        tries.append(("Azure voice", lambda: speak_azure(text, name)))
    if os.getenv("EDGE_TTS", "on") == "on":
        tries.append(("Neural voice attempt 1", lambda: speak_edge(text, name, timeout=edge_timeout(text))))
    if os.getenv("EDGE_TTS", "on") == "on":
        # A stuck connection usually works at once on a second try, so the partner keeps the same voice
        # for the whole conversation instead of switching to a backup.
        tries.append(("Neural voice attempt 2", lambda: speak_edge(text, name, timeout=edge_timeout(text, second=True))))
    failed = 0
    for label, attempt in tries:
        if failed and label == "Neural voice attempt 2":
            # The service closes the connection when it is busy (rate limiting). Trying again at once
            # hits the same block, so the second try waits a moment (short, so the reply is not sluggish).
            time.sleep(RETRY_PAUSE)
        try:
            audio, seconds = attempt()
            if failed:
                log.info("%s worked after %d failed tries", label, failed)
            return audio, "audio/mpeg", seconds
        except Exception as error:  # noqa: BLE001 - the other voices below are the backup
            failed += 1
            log.warning("%s failed (%s: %s)", label, type(error).__name__, str(error)[:200])
    sound, mime = speak(text, partner, lang, any_voice)
    return sound, mime, None


GEMINI_VOICE_PAUSE = 600  # seconds without trying the Gemini voice after it failed
_gemini_voice_off_until = 0.0


def speak(text: str, partner: dict | None = None, lang: str = "en", any_voice: bool = False) -> tuple[bytes, str]:
    """The partner's reply as speech, in their own voice when possible.

    The backup voice (gTTS) sounds female. On a computer it is used only when it matches the partner;
    for a male partner the browser speaks with a male voice instead. On a phone (any_voice) the
    browser's voice is often silent, so gTTS is used for everyone: a voice is better than silence.
    """
    partner = partner or {}
    if os.getenv("TTS", "gemini") == "browser" and not any_voice:  # the browser's voice (saves AI quota)
        raise NoMatchingVoice("browser voice chosen")
    global _gemini_voice_off_until
    male = str(partner.get("gender", "")).lower() == "male" and not any_voice
    if os.getenv("GEMINI_API_KEY") and os.getenv("TTS", "gemini") == "gemini":
        if time.monotonic() < _gemini_voice_off_until:
            # it failed a moment ago (usually its free limit); trying again would only add a long wait
            if male:
                raise NoMatchingVoice("Gemini voice paused, no male backup voice")
        else:
            try:
                return speak_gemini(text, voice_for(partner))
            except Exception as error:  # noqa: BLE001 - fall back to the standard voice if it fits
                log.warning("Gemini voice failed (%s: %s)", type(error).__name__, str(error)[:200])
                _gemini_voice_off_until = time.monotonic() + GEMINI_VOICE_PAUSE
                if male:
                    raise NoMatchingVoice("no male backup voice") from error
    return speak_gtts(text, lang)

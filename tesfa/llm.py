"""One small wrapper around chat models, built so a busy server never breaks the app.

Gemini and Nebius Token Factory both offer an OpenAI-compatible API, so the
same client works for both. Only the base URL, the key and the model name
change. The "mock" provider returns scripted text, so the app and the tests
run without any API key.

Reliability, in three layers:
1. Retry: a busy server (5xx) is retried with growing waits. A timeout or a used-up
   quota (429) moves straight to the next model, because waiting again rarely helps.
2. Backup models: if the main model keeps failing, the next model in
   <ROLE>_FALLBACKS is tried, for example another Gemini model, then Nebius.
3. If every model fails, ModelUnavailable is raised, and the app shows a
   friendly message instead of crashing. Nothing the user said is lost.
"""

import json
import logging
import os
import re
import time
from dataclasses import dataclass, field

PROVIDERS = {
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai/", "key_env": "GEMINI_API_KEY"},
    "nebius": {"base_url": "https://api.tokenfactory.nebius.com/v1/", "key_env": "NEBIUS_API_KEY"},
    "mock": {"base_url": None, "key_env": None},
}

RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504}  # busy, rate-limited or temporary server errors
RETRY_ERRORS = {"APIConnectionError", "APITimeoutError", "RateLimitError", "InternalServerError"}
ATTEMPTS_PER_MODEL = 3
FIRST_WAIT_SECONDS = 1.0  # then 2 s, then 4 s


log = logging.getLogger("tesfa.llm")


class ModelUnavailable(RuntimeError):
    """Every model in the chain failed. The app shows a friendly message."""


def _reason(error: Exception) -> str:
    """The provider's short reason for an error (e.g. "API key not valid"), without any key."""
    text = str(error)
    text = re.sub(r"(AIza|sk-|key=)[A-Za-z0-9_\-]+", "[hidden]", text)  # never print a key
    return f"({text[:200]})" if text else ""


def extract_json(text: str) -> dict:
    """Models sometimes wrap JSON in ```json fences or add a sentence; take the object."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("The model did not return JSON.")
    return json.loads(match.group(0))


def chat_json(model: "ChatModel", messages: list[dict], tries: int = 2) -> tuple[dict, str]:
    """Ask for JSON; if the reply is not valid JSON, ask once more. Returns (data, raw text)."""
    for attempt in range(tries):
        raw = model.chat(messages)
        try:
            return extract_json(raw), raw
        except ValueError:  # json.JSONDecodeError is a ValueError too
            if attempt == tries - 1:
                raise ModelUnavailable("The model did not return valid JSON.")


@dataclass
class ModelConfig:
    provider: str  # "gemini", "nebius" or "mock"
    model: str  # exact model name, saved in every log for reproducibility
    temperature: float = 0.7
    fallbacks: list = field(default_factory=list)  # [(provider, model), ...] tried in order
    reasoning: str | None = None  # Gemini "thinking": "none", "low", "medium", "high"; None = model default
    timeout: float = 60.0  # seconds to wait for one reply before trying again or moving on
    attempts: int = ATTEMPTS_PER_MODEL  # tries per model; 1 when a fast failure is better than a long wait


def parse_fallbacks(text: str) -> list:
    """'gemini:model-a, nebius:org/model-b' -> [('gemini', 'model-a'), ('nebius', 'org/model-b')]"""
    pairs = []
    for item in filter(None, (x.strip() for x in (text or "").split(","))):
        provider, _, model = item.partition(":")
        provider = provider.strip().lower()
        if provider not in PROVIDERS or provider == "mock" or not model.strip():
            raise ValueError(f"Bad fallback '{item}'. Use provider:model, e.g. gemini:model-name")
        pairs.append((provider, model.strip()))
    return pairs


def config_from_env(role: str) -> ModelConfig:
    """Read the models for one role ("PARTNER" or "JUDGE") from environment variables."""
    provider = os.getenv(f"{role}_PROVIDER", os.getenv("PROVIDER", "mock")).lower()
    model = os.getenv(f"{role}_MODEL", os.getenv("MODEL", "mock-model"))
    temperature = float(os.getenv(f"{role}_TEMPERATURE", "0.7" if role == "PARTNER" else "0.0"))
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown provider '{provider}'. Use one of: {', '.join(PROVIDERS)}")
    # Spoken turns need speed, so the partner thinks little. The judge keeps the model's full thinking.
    # Measured (scripts/check_speed.py): with "low" thinking most replies take 1-2 s, but some take 18 s or more.
    # So a spoken turn waits at most 10 s, then a backup model answers instead.
    defaults = {"PARTNER": ("low", "10"), "JUDGE": ("", "60")}
    reasoning, timeout = defaults.get(role, ("", "60"))
    reasoning = os.getenv(f"{role}_REASONING", reasoning).strip().lower() or None
    timeout = float(os.getenv(f"{role}_TIMEOUT", timeout))
    return ModelConfig(provider, model, temperature, parse_fallbacks(os.getenv(f"{role}_FALLBACKS", "")),
                       reasoning, timeout)


def _make_client(provider: str, timeout: float = 60.0):
    from openai import OpenAI  # imported here so demo mode needs no package

    info = PROVIDERS[provider]
    key = os.getenv(info["key_env"])
    if not key:
        return None  # this provider is not set up; skip it
    # max_retries=0: retries are handled below, so they can move on to a backup model
    return OpenAI(api_key=key, base_url=info["base_url"], timeout=timeout, max_retries=0)


def _is_temporary(error: Exception) -> bool:
    status = getattr(error, "status_code", None)
    return status in RETRY_STATUS or type(error).__name__ in RETRY_ERRORS


class ChatModel:
    """Send a list of chat messages, get the reply text back."""

    def __init__(self, config: ModelConfig, mock_replies=None, client_factory=_make_client, sleep=time.sleep):
        self.config = config
        self._mock_replies = list(mock_replies or [])
        self._sleep = sleep
        self.last_used = None  # (provider, model) that actually answered, for the logs
        self.last_seconds = None  # how long the last reply took
        self._chain = []
        if config.provider != "mock":
            for provider, model in [(config.provider, config.model)] + list(config.fallbacks):
                client = client_factory(provider, config.timeout)
                if client is not None:
                    self._chain.append((provider, model, client))
            if not self._chain:
                key = PROVIDERS[config.provider]["key_env"]
                raise RuntimeError(f"Set {key} in your .env file to use {config.provider}.")

    def chat(self, messages: list[dict]) -> str:
        if self.config.provider == "mock":
            self.last_used = ("mock", self.config.model)
            return self._mock_replies.pop(0) if self._mock_replies else "[mock reply]"
        problems = []
        for provider, model, client in self._chain:
            wait = FIRST_WAIT_SECONDS
            for attempt in range(1, self.config.attempts + 1):
                started = time.monotonic()
                try:
                    extra = {}
                    if provider == "gemini" and self.config.reasoning:
                        extra["reasoning_effort"] = self.config.reasoning  # less thinking = faster replies
                    response = client.chat.completions.create(
                        model=model, messages=messages, temperature=self.config.temperature, **extra)
                    text = (response.choices[0].message.content or "").strip()
                    if not text:
                        raise ValueError("empty reply")
                    self.last_used = (provider, model)
                    self.last_seconds = round(time.monotonic() - started, 2)
                    log.info("%s:%s answered in %.2f s", provider, model, self.last_seconds)
                    return text
                except Exception as error:  # noqa: BLE001 - every failure is handled below
                    problems.append(f"{provider}:{model} attempt {attempt}: {type(error).__name__}")
                    log.warning("%s:%s attempt %d failed after %.2f s: %s %s", provider, model, attempt,
                                time.monotonic() - started, type(error).__name__, _reason(error))
                    if not (_is_temporary(error) or isinstance(error, ValueError)):
                        break  # wrong key or model name: retrying will not help, go to the backup
                    has_backup = (provider, model) != self._chain[-1][:2]
                    if getattr(error, "status_code", None) == 429 and has_backup:
                        break  # this model's quota is used up for now: go straight to the next model
                    if type(error).__name__ == "APITimeoutError" and has_backup:
                        break  # a slow reply now is usually slow again: a backup model is faster than waiting twice
                    if attempt < self.config.attempts:
                        self._sleep(wait)
                        wait *= 2
        raise ModelUnavailable("; ".join(problems))

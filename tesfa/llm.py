"""One small wrapper around chat models.

Gemini and Nebius Token Factory both offer an OpenAI-compatible API, so the
same client works for both. Only the base URL, the key and the model name
change. The "mock" provider returns scripted text, so the app and the tests
run without any API key.
"""

import json
import os
import re
from dataclasses import dataclass


def extract_json(text: str) -> dict:
    """Models sometimes wrap JSON in ```json fences or add a sentence; take the object."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("The model did not return JSON.")
    return json.loads(match.group(0))

PROVIDERS = {
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key_env": "GEMINI_API_KEY",
    },
    "nebius": {
        "base_url": "https://api.tokenfactory.nebius.com/v1/",
        "key_env": "NEBIUS_API_KEY",
    },
    "mock": {"base_url": None, "key_env": None},
}


@dataclass
class ModelConfig:
    provider: str  # "gemini", "nebius" or "mock"
    model: str  # exact model name, saved in every log for reproducibility
    temperature: float = 0.7


def config_from_env(role: str) -> ModelConfig:
    """Read the model for one role ("PARTNER" or "JUDGE") from environment variables."""
    provider = os.getenv(f"{role}_PROVIDER", os.getenv("PROVIDER", "mock")).lower()
    model = os.getenv(f"{role}_MODEL", os.getenv("MODEL", "mock-model"))
    temperature = float(os.getenv(f"{role}_TEMPERATURE", "0.7" if role == "PARTNER" else "0.0"))
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown provider '{provider}'. Use one of: {', '.join(PROVIDERS)}")
    return ModelConfig(provider, model, temperature)


class ChatModel:
    """Send a list of chat messages, get the reply text back."""

    def __init__(self, config: ModelConfig, mock_replies=None):
        self.config = config
        self._mock_replies = list(mock_replies or [])
        self._client = None
        if config.provider != "mock":
            from openai import OpenAI  # imported here so the mock needs no package

            info = PROVIDERS[config.provider]
            key = os.getenv(info["key_env"])
            if not key:
                raise RuntimeError(f"Set {info['key_env']} in your .env file to use {config.provider}.")
            self._client = OpenAI(api_key=key, base_url=info["base_url"])

    def chat(self, messages: list[dict]) -> str:
        if self._client is None:  # mock provider
            return self._mock_replies.pop(0) if self._mock_replies else "[mock reply]"
        response = self._client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            temperature=self.config.temperature,
        )
        return (response.choices[0].message.content or "").strip()

"""One small interface for any OpenAI-compatible chat model (Groq, Gemini, Ollama).

Settings come from `.env`: LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, and optionally
BACKUP_LLM_* for a second free provider used when the first one fails.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    api_key: str
    model: str

    @classmethod
    def from_env(cls, prefix: str = "") -> Provider | None:
        key = os.getenv(f"{prefix}LLM_API_KEY", "").strip()
        if not key:
            return None
        return cls(
            name=prefix.rstrip("_").lower() or "main",
            base_url=os.getenv(f"{prefix}LLM_BASE_URL", "https://api.groq.com/openai/v1"),
            api_key=key,
            model=os.getenv(f"{prefix}LLM_MODEL", "llama-3.3-70b-versatile"),
        )


def providers() -> list[Provider]:
    found = [p for p in (Provider.from_env(), Provider.from_env("BACKUP_")) if p]
    if not found:
        raise RuntimeError("No LLM key found. Copy .env.example to .env and set LLM_API_KEY.")
    return found


def generate(messages: list[dict], tools: list[dict] | None = None, temperature: float = 0.0):
    """Send a chat request; try the backup provider if the main one fails.

    Returns the assistant message (with `.content` and `.tool_calls`).
    """
    errors = []
    for p in providers():
        client = OpenAI(base_url=p.base_url, api_key=p.api_key, timeout=60, max_retries=2)
        try:
            kwargs = {"model": p.model, "messages": messages, "temperature": temperature}
            if tools:
                kwargs["tools"] = tools
            return client.chat.completions.create(**kwargs).choices[0].message
        except OpenAIError as err:
            errors.append(f"{p.name} ({p.model}): {err}")
    raise RuntimeError("All LLM providers failed:\n" + "\n".join(errors))

"""AutoGen 0.7.5 model-client configuration (local Ollama default)."""

from __future__ import annotations

import os
from typing import Any

from autogen_core.models import ModelInfo
from autogen_ext.models.openai import OpenAIChatCompletionClient
from dotenv import load_dotenv

from src.rag.llm_factory import (
    DEFAULT_PROVIDER,
    GROQ_MODEL,
    MISTRAL_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OPENAI_MODEL,
    PROVIDERS,
    Provider,
)

load_dotenv()

DEFAULT_TIMEOUT_SECONDS = 180.0
DEFAULT_OLLAMA_MAX_TOKENS = 2048
DEFAULT_HOSTED_MAX_TOKENS = 2048

CUSTOM_MODEL_INFO: ModelInfo = {
    "vision": False,
    "function_calling": True,
    "json_output": True,
    "family": "unknown",
    "structured_output": False,
}


def _positive_env_number(name: str, default: float, cast):
    raw = os.getenv(name)
    if not raw:
        return cast(default)
    value = cast(raw)
    if value <= 0:
        raise ValueError(f"{name} must be a positive number, got {raw!r}.")
    return value


def build_model_client(
    provider: Provider = DEFAULT_PROVIDER,
    temperature: float = 0.1,
) -> OpenAIChatCompletionClient:
    """Return an AutoGen OpenAI-compatible chat client for the chosen provider."""
    if provider not in PROVIDERS:
        raise ValueError(f"Unsupported AutoGen provider: {provider!r}")

    if provider == "ollama":
        model = os.getenv("OLLAMA_MODEL", OLLAMA_MODEL)
        base_url = os.getenv("OLLAMA_BASE_URL", OLLAMA_BASE_URL)
        timeout = _positive_env_number(
            "OLLAMA_TIMEOUT", DEFAULT_TIMEOUT_SECONDS, float
        )
        max_tokens = _positive_env_number(
            "OLLAMA_MAX_TOKENS", DEFAULT_OLLAMA_MAX_TOKENS, int
        )
        return OpenAIChatCompletionClient(
            model=model,
            api_key="ollama",
            base_url=base_url,
            temperature=temperature,
            timeout=timeout,
            max_tokens=max_tokens,
            model_info=CUSTOM_MODEL_INFO,
        )

    config_map: dict[str, tuple[str, str, str | None]] = {
        "groq": (
            "GROQ_API_KEY",
            os.getenv("GROQ_MODEL", GROQ_MODEL),
            "https://api.groq.com/openai/v1",
        ),
        "openai": (
            "OPENAI_API_KEY",
            os.getenv("OPENAI_MODEL", OPENAI_MODEL),
            None,
        ),
        "mistral": (
            "MISTRAL_API_KEY",
            os.getenv("MISTRAL_MODEL", MISTRAL_MODEL),
            "https://api.mistral.ai/v1",
        ),
    }
    key_name, model, base_url = config_map[provider]
    api_key = os.getenv(key_name)
    if not api_key:
        raise ValueError(
            f"Set {key_name} in your .env file to use the {provider} provider."
        )

    kwargs: dict[str, Any] = {
        "model": model,
        "api_key": api_key,
        "temperature": temperature,
        "timeout": 120.0,
        "max_tokens": DEFAULT_HOSTED_MAX_TOKENS,
    }
    if base_url is not None:
        kwargs["base_url"] = base_url
        kwargs["model_info"] = CUSTOM_MODEL_INFO
    if provider == "groq" and "gpt-oss" in model:
        kwargs["reasoning_effort"] = "low"
    return OpenAIChatCompletionClient(**kwargs)

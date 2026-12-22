"""Return the selected StudyOS chat model."""

from __future__ import annotations

import os
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

Provider = Literal["ollama", "groq", "openai", "mistral"]
PROVIDERS: tuple[Provider, ...] = ("ollama", "groq", "openai", "mistral")
DEFAULT_PROVIDER: Provider = "ollama"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-latest")


def get_llm(provider: Provider = DEFAULT_PROVIDER, temperature: float = 0.2):
    """Return a configured chat model for the selected provider."""
    if provider == "ollama":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=OLLAMA_MODEL,
            temperature=temperature,
            api_key="ollama",  # Ollama's local OpenAI-compatible server ignores this value.
            base_url=OLLAMA_BASE_URL,
        )
    if provider == "groq":
        from langchain_openai import ChatOpenAI

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("Set GROQ_API_KEY in your .env file to use Groq.")
        return ChatOpenAI(
            model=GROQ_MODEL,
            temperature=temperature,
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=OPENAI_MODEL,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY"),
        )
    if provider == "mistral":
        from langchain_mistralai import ChatMistralAI

        return ChatMistralAI(
            model=MISTRAL_MODEL,
            temperature=temperature,
            api_key=os.getenv("MISTRAL_API_KEY"),
        )
    raise ValueError(f"Unknown provider: {provider!r}")

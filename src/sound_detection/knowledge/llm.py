"""One place that decides which chat model a summary uses.

LLM_BACKEND selects the engine:
  ollama   local Ollama (default, qwen2.5:32b)
  basalt   OpenAI-compatible server, e.g. DeepSeek via Basalt
  openai   any other OpenAI-compatible endpoint (same settings as basalt)

Embeddings stay on Ollama. This only switches the chat model.
"""

from __future__ import annotations

import os
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import SecretStr

BACKENDS = ("ollama", "basalt", "openai")


def get_llm() -> BaseChatModel:
    """Chat model for the current process. Read from the environment each call."""
    backend = os.getenv("LLM_BACKEND", "ollama").lower()
    model = os.getenv("LLM_MODEL", "qwen2.5:32b")
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.3"))

    if backend in {"basalt", "openai"}:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            base_url=os.getenv("BASALT_BASE_URL", "http://127.0.0.1:8080/v1"),
            api_key=SecretStr(os.getenv("BASALT_API_KEY", "basalt")),
            temperature=temperature,
        )

    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=model,
        base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
        temperature=temperature,
    )


def tools_enabled() -> bool:
    """True when the current engine can use tools. Off unless asked.

    Set LLM_TOOLS=1 for DeepSeek, Qwen Next Flash, or anything else with
    working tool calls. Leave it unset for a plain one-shot model.
    """
    return os.getenv("LLM_TOOLS", "").lower() in {"1", "true", "yes"}


def chat(prompt: str) -> str:
    """One-shot completion. Used by the older enrichers that are not LCEL chains."""
    result: Any = get_llm().invoke(prompt)
    content = getattr(result, "content", result)
    return content if isinstance(content, str) else str(content)

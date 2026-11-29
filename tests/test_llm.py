"""Chat model selection."""

import os

import pytest

from sound_detection.knowledge.llm import BACKENDS, get_llm


def test_default_is_ollama(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_BACKEND", raising=False)
    monkeypatch.setenv("LLM_MODEL", "qwen2.5:32b")
    llm = get_llm()
    assert llm.__class__.__name__ == "ChatOllama"
    assert llm.model == "qwen2.5:32b"  # type: ignore[attr-defined]


def test_basalt_is_openai_compatible(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_BACKEND", "basalt")
    monkeypatch.setenv("LLM_MODEL", "DeepSeek-V4.1-Flash")
    monkeypatch.setenv("BASALT_BASE_URL", "http://127.0.0.1:8080/v1")
    llm = get_llm()
    assert llm.__class__.__name__ == "ChatOpenAI"
    assert llm.model_name == "DeepSeek-V4.1-Flash"  # type: ignore[attr-defined]


def test_unknown_backend_falls_back_to_ollama(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_BACKEND", "nope")
    assert get_llm().__class__.__name__ == "ChatOllama"
    assert "ollama" in BACKENDS


def test_temperature_is_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_TEMPERATURE", "0.7")
    llm = get_llm()
    assert llm.temperature == 0.7  # type: ignore[attr-defined]
    os.environ.pop("LLM_TEMPERATURE", None)

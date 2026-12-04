"""Tool-gated enrichment."""

import pytest

from sound_detection.knowledge.biome_narratives import _worth_tools
from sound_detection.knowledge.llm import tools_enabled


def test_tools_off_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_TOOLS", raising=False)
    assert tools_enabled() is False


def test_tools_on(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_TOOLS", "1")
    assert tools_enabled() is True
    monkeypatch.setenv("LLM_TOOLS", "yes")
    assert tools_enabled() is True


def test_worth_tools_for_unexpected() -> None:
    assert _worth_tools({"unexpected": True, "context": {}})
    assert _worth_tools({"context": {"interest_weight": 2.5}})
    assert not _worth_tools({"context": {"interest_weight": 1.0}})
    assert not _worth_tools({})

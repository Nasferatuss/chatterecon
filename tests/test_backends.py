"""Backend wiring tests (offline — no network). Verify the local/cloud clients build correctly
from environment and satisfy the LLMClient interface, and that the factory dispatches."""
from __future__ import annotations

import pytest

from chatterecon.llm import GLMClient, LLMClient, OllamaClient, client_from_env


def test_ollama_defaults():
    c = OllamaClient.from_env()
    assert c.base_url == "http://localhost:11434/v1"
    assert c.model == "qwen2.5:7b-instruct"
    assert isinstance(c, LLMClient)            # satisfies the runtime-checkable protocol


def test_ollama_env_override(monkeypatch):
    monkeypatch.setenv("LOCAL_MODEL", "llama3.1:8b")
    monkeypatch.setenv("LOCAL_BASE_URL", "http://127.0.0.1:9999/v1")
    c = OllamaClient.from_env()
    assert c.model == "llama3.1:8b"
    assert c.base_url == "http://127.0.0.1:9999/v1"


def test_factory_dispatch(monkeypatch):
    assert isinstance(client_from_env("local"), OllamaClient)
    monkeypatch.setenv("GLM_API_KEY", "dummy-key-not-real")
    assert isinstance(client_from_env("glm"), GLMClient)
    with pytest.raises(ValueError):
        client_from_env("nonsense")


def test_glm_requires_key(monkeypatch):
    monkeypatch.delenv("GLM_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        GLMClient.from_env()

"""LLM backends for the agents (M1+). Provider-agnostic: any OpenAI-compatible chat endpoint.

Two concrete backends, same wire format and same ``LLMClient`` interface:

- **GLM (Zhipu)** — cheap *cloud* model for interactive/debug runs (owner runs these on the Mac).
      GLM_API_KEY     (required)   GLM_BASE_URL (default z.ai)   GLM_AGENT_MODEL (glm-4.5-flash)
- **Ollama (local)** — a model running on the owner's RTX 4070 (MSI, in WSL2). No API key, no
  rate limit, no per-token cost — the right tool for bulk k-run variance / λ-grid sweeps (M2/M3).
      LOCAL_BASE_URL (default http://localhost:11434/v1)   LOCAL_MODEL (qwen2.5:7b-instruct)

Both speak the OpenAI ``/chat/completions`` shape, so the negotiation code never knows which one it
is talking to. Tests and offline dev use ``MockLLM`` (deterministic, no network).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass
class LLMResult:
    text: str
    tokens_in: int = 0
    tokens_out: int = 0


@runtime_checkable
class LLMClient(Protocol):
    def complete(self, system: str, user: str) -> LLMResult: ...


class MockLLM:
    """Deterministic offline client. Returns queued responses in order; raises when exhausted.
    Token counts are crude length proxies so cost-axis plumbing can be tested without a network."""

    def __init__(self, responses: list[str | LLMResult]):
        self._q: list[str | LLMResult] = list(responses)

    def complete(self, system: str, user: str) -> LLMResult:
        if not self._q:
            raise RuntimeError("MockLLM exhausted — script more responses")
        r = self._q.pop(0)
        if isinstance(r, LLMResult):
            return r
        return LLMResult(text=r, tokens_in=max(1, len(system) + len(user)) // 4,
                         tokens_out=max(1, len(r)) // 4)


_LAST_CALL = [0.0]  # module-global: timestamp of the last chat call (for the optional throttle)


def _throttle() -> None:
    """Enforce a minimum interval between *any* two chat calls when ``LLM_MIN_INTERVAL`` (seconds) is
    set. Unlike per-round ``--sleep``, this also paces the back-to-back turns within a round — the gap
    that lets a strict free-tier rate limit (e.g. GLM) 429 even when retry/backoff is enabled. Off by
    default (interval 0), so local runs are unaffected."""
    iv = float(os.environ.get("LLM_MIN_INTERVAL", "0") or 0)
    if iv <= 0:
        return
    wait = iv - (time.monotonic() - _LAST_CALL[0])
    if wait > 0:
        time.sleep(wait)
    _LAST_CALL[0] = time.monotonic()


def _chat_complete(*, base_url: str, model: str, api_key: str, system: str, user: str,
                   temperature: float, timeout: float, max_retries: int,
                   backoff_base: float) -> LLMResult:
    """One OpenAI-compatible /chat/completions call, with retry/backoff on transient 429/timeout.

    Shared by every cloud/local backend so they behave identically. Non-429 HTTP errors are fatal
    (e.g. 400 bad model, 401 bad key) — retrying them just wastes calls."""
    _throttle()
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    last_err: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
                data = json.loads(resp.read().decode("utf-8"))
            usage = data.get("usage", {}) or {}
            return LLMResult(
                text=data["choices"][0]["message"]["content"],
                tokens_in=int(usage.get("prompt_tokens", 0)),
                tokens_out=int(usage.get("completion_tokens", 0)),
            )
        except (TimeoutError, urllib.error.URLError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code != 429:
                raise
            last_err = e
            if attempt < max_retries:
                time.sleep(backoff_base * (2 ** attempt))
    raise RuntimeError(f"chat call failed after {max_retries + 1} attempts: {last_err}")


@dataclass
class GLMClient:
    """OpenAI-compatible cloud client (Zhipu GLM and any compatible endpoint)."""

    model: str
    api_key: str
    base_url: str = "https://api.z.ai/api/paas/v4"
    temperature: float = 0.7
    timeout: float = 60.0
    max_retries: int = 3        # retry transient 429 / timeouts with backoff
    backoff_base: float = 4.0   # seconds: 4, 8, 16, ...

    @classmethod
    def from_env(cls, model: str | None = None) -> "GLMClient":
        key = os.environ.get("GLM_API_KEY")
        if not key:
            raise RuntimeError("GLM_API_KEY is not set — export it (do not commit it)")
        return cls(
            model=model or os.environ.get("GLM_AGENT_MODEL", "glm-4.5-flash"),
            api_key=key,
            base_url=os.environ.get("GLM_BASE_URL", "https://api.z.ai/api/paas/v4"),
        )

    def complete(self, system: str, user: str) -> LLMResult:
        return _chat_complete(
            base_url=self.base_url, model=self.model, api_key=self.api_key,
            system=system, user=user, temperature=self.temperature, timeout=self.timeout,
            max_retries=self.max_retries, backoff_base=self.backoff_base,
        )


@dataclass
class AnthropicClient:
    """Anthropic (Claude) via its OpenAI-compatible endpoint — the *strong* cloud model for the
    Plan C diagnostic (disentangles "7B too weak" from "language genuinely unneeded").

    Anthropic exposes an OpenAI-shaped ``/chat/completions`` at ``https://api.anthropic.com/v1/``,
    so the shared ``_chat_complete`` works unchanged — only base_url, key, and model differ.
          ANTHROPIC_API_KEY    (required)   ANTHROPIC_BASE_URL (default api.anthropic.com/v1)
          ANTHROPIC_AGENT_MODEL (default claude-sonnet-4-6 — strong but cheaper than Opus)"""

    model: str
    api_key: str
    base_url: str = "https://api.anthropic.com/v1"
    temperature: float = 0.7
    timeout: float = 60.0
    max_retries: int = 3
    backoff_base: float = 4.0

    @classmethod
    def from_env(cls, model: str | None = None) -> "AnthropicClient":
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set — export it (do not commit it)")
        return cls(
            model=model or os.environ.get("ANTHROPIC_AGENT_MODEL", "claude-sonnet-4-6"),
            api_key=key,
            base_url=os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com/v1"),
        )

    def complete(self, system: str, user: str) -> LLMResult:
        return _chat_complete(
            base_url=self.base_url, model=self.model, api_key=self.api_key,
            system=system, user=user, temperature=self.temperature, timeout=self.timeout,
            max_retries=self.max_retries, backoff_base=self.backoff_base,
        )


@dataclass
class OpenAICompatClient:
    """Generic OpenAI-compatible cloud client — any provider that speaks ``/chat/completions``
    (DeepSeek, Together, Fireworks, OpenAI itself, …). Configured purely from env so a new provider
    needs no code, just three variables. Used for the Plan C confirm run on **DeepSeek-V3**
    (``deepseek-chat``) — a strong, cheap, *different-lab* negotiator (cross-model robustness check).
          OPENAI_API_KEY   (required)
          OPENAI_BASE_URL  (required — e.g. https://api.deepseek.com)
          OPENAI_MODEL     (required — e.g. deepseek-chat)"""

    model: str
    api_key: str
    base_url: str
    temperature: float = 0.7
    timeout: float = 60.0
    max_retries: int = 3
    backoff_base: float = 4.0

    @classmethod
    def from_env(cls, model: str | None = None) -> "OpenAICompatClient":
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is not set — export it (do not commit it)")
        base = os.environ.get("OPENAI_BASE_URL")
        if not base:
            raise RuntimeError("OPENAI_BASE_URL is not set (e.g. https://api.deepseek.com)")
        mdl = model or os.environ.get("OPENAI_MODEL")
        if not mdl:
            raise RuntimeError("OPENAI_MODEL is not set (e.g. deepseek-chat)")
        return cls(model=mdl, api_key=key, base_url=base.rstrip("/"))

    def complete(self, system: str, user: str) -> LLMResult:
        return _chat_complete(
            base_url=self.base_url, model=self.model, api_key=self.api_key,
            system=system, user=user, temperature=self.temperature, timeout=self.timeout,
            max_retries=self.max_retries, backoff_base=self.backoff_base,
        )


@dataclass
class OllamaClient:
    """Local model via Ollama's OpenAI-compatible endpoint (no key, no rate limit, no $).

    Default target is a 7-8B instruct model on the RTX 4070 (fits 8 GB VRAM at Q4). Longer timeout
    than the cloud default because a cold model load + CPU spillover can be slow on first call."""

    model: str = "qwen2.5:7b-instruct"
    base_url: str = "http://localhost:11434/v1"
    api_key: str = "ollama"     # ignored by Ollama, but the OpenAI shape wants a bearer token
    temperature: float = 0.7
    timeout: float = 300.0      # generous: first call loads the model into VRAM
    max_retries: int = 2
    backoff_base: float = 2.0

    @classmethod
    def from_env(cls, model: str | None = None) -> "OllamaClient":
        return cls(
            model=model or os.environ.get("LOCAL_MODEL", "qwen2.5:7b-instruct"),
            base_url=os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1"),
            api_key=os.environ.get("LOCAL_API_KEY", "ollama"),
        )

    def complete(self, system: str, user: str) -> LLMResult:
        return _chat_complete(
            base_url=self.base_url, model=self.model, api_key=self.api_key,
            system=system, user=user, temperature=self.temperature, timeout=self.timeout,
            max_retries=self.max_retries, backoff_base=self.backoff_base,
        )


def client_from_env(backend: str) -> LLMClient:
    """Build the requested backend from environment. ``backend`` is "glm" (cloud), "anthropic"
    (strong cloud, OpenAI-compat), or "local" (Ollama)."""
    b = backend.lower()
    if b == "glm":
        return GLMClient.from_env()
    if b in ("anthropic", "claude"):
        return AnthropicClient.from_env()
    if b in ("openai", "deepseek", "compat"):
        return OpenAICompatClient.from_env()
    if b in ("local", "ollama"):
        return OllamaClient.from_env()
    raise ValueError(f"unknown backend {backend!r} (expected 'glm', 'anthropic', 'openai', or 'local')")

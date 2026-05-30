"""LLM backend for the agents (M1+). Provider-agnostic: any OpenAI-compatible chat endpoint.

Default target is **Zhipu GLM** (cheap), configured entirely via environment so no key ever lives
in code or git:

    GLM_API_KEY     (required for live calls)
    GLM_BASE_URL    (default https://open.bigmodel.cn/api/paas/v4 ; intl: https://api.z.ai/api/paas/v4)
    GLM_AGENT_MODEL (default glm-4-flash — cheap/fast for the trading agents)

Tests and offline dev use ``MockLLM`` (deterministic, no network).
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


@dataclass
class GLMClient:
    """OpenAI-compatible chat client (works with Zhipu GLM and any compatible endpoint)."""

    model: str
    api_key: str
    base_url: str = "https://open.bigmodel.cn/api/paas/v4"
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
            model=model or os.environ.get("GLM_AGENT_MODEL", "glm-4-flash"),
            api_key=key,
            base_url=os.environ.get("GLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4"),
        )

    def complete(self, system: str, user: str) -> LLMResult:
        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self.temperature,
        }).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers={"Authorization": f"Bearer {self.api_key}",
                     "Content-Type": "application/json"},
            method="POST",
        )
        last_err: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310
                    data = json.loads(resp.read().decode("utf-8"))
                usage = data.get("usage", {}) or {}
                return LLMResult(
                    text=data["choices"][0]["message"]["content"],
                    tokens_in=int(usage.get("prompt_tokens", 0)),
                    tokens_out=int(usage.get("completion_tokens", 0)),
                )
            except (TimeoutError, urllib.error.URLError) as e:
                # 429 (rate limit) is retryable; other HTTP errors are not
                if isinstance(e, urllib.error.HTTPError) and e.code != 429:
                    raise
                last_err = e
                if attempt < self.max_retries:
                    time.sleep(self.backoff_base * (2 ** attempt))
        raise RuntimeError(f"GLM call failed after {self.max_retries + 1} attempts: {last_err}")

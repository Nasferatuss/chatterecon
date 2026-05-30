"""M1 live run (B0 sanity): two GLM-backed agents negotiate a real trade. Requires a key.

    export GLM_API_KEY=...            # do NOT commit this
    # optional: GLM_BASE_URL, GLM_AGENT_MODEL (default glm-4-flash)
    uv run python run_m1.py

The question M1 answers: do LLM agents, talking freely, actually reach a decent-welfare deal?
No token penalty and no shared memory yet (that's M2). Offline tests live in tests/test_m1.py.
"""
from __future__ import annotations

import os
import sys

from chatterecon.agents import LLMNegotiatingAgent
from chatterecon.env import Agent, TradeGame
from chatterecon.llm import GLMClient
from chatterecon.negotiation import run_negotiation


def _load_dotenv(path: str) -> None:
    """Minimal .env loader (no dependency): set any unset KEY=VALUE pairs into the environment."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key, val = key.strip(), val.strip().strip('"').strip("'")
            if key and val and key not in os.environ:
                os.environ[key] = val


def sample_game() -> TradeGame:
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 3.0, "ore": 1.0}), Agent("B", {"wood": 1.0, "ore": 4.0})),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


def main() -> int:
    _load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
    if not os.environ.get("GLM_API_KEY"):
        print("GLM_API_KEY not set. Export your GLM key first (it is never committed):\n"
              "  export GLM_API_KEY=...\n"
              "  # optional: GLM_BASE_URL (intl: https://api.z.ai/api/paas/v4), GLM_AGENT_MODEL")
        return 1

    game = sample_game()
    llm = GLMClient.from_env()
    print(f"model={llm.model}  pool={game.pool()}")
    a = LLMNegotiatingAgent(game, "A", llm)
    b = LLMNegotiatingAgent(game, "B", llm)
    res = run_negotiation(game, a, b, max_messages=8)
    print(f"\nsettlement: {res.settlement}")
    print(res.summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())

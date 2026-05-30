"""M0 smoke run: build a sample trading game and run the two scripted agents through the harness.

    uv run python run_m0.py

Expect the oracle agent to hit ratio 1.000 and the no-trade agent to fall short whenever a
beneficial trade exists. This is a demo, not the gate — the gate is the test suite (see tests/).
"""
from __future__ import annotations

from chatterecon.agents import NoTradeAgent, OracleAgent
from chatterecon.env import Agent, TradeGame
from chatterecon.episode import run_episode


def sample_game() -> TradeGame:
    # A loves wood, B loves ore; each starts with a mixed bundle -> a beneficial swap exists.
    a = Agent("A", {"wood": 3.0, "ore": 1.0})
    b = Agent("B", {"wood": 1.0, "ore": 4.0})
    return TradeGame(
        items=("wood", "ore"),
        agents=(a, b),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


def main() -> None:
    game = sample_game()
    print(f"pool: {game.pool()}  endowments: {game.endowments}")
    for agent in (OracleAgent(), NoTradeAgent()):
        result = run_episode(game, agent)
        print(f"\n[{agent.name}]")
        print(f"  settlement: {result.settlement}")
        print(f"  {result.summary()}")


if __name__ == "__main__":
    main()

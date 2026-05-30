"""M0 scripted agents (no LLM).

At M0 there is no two-sided negotiation yet: a "scripted agent" simply emits a settlement message
for the whole game. This exists only to exercise the harness end-to-end and bracket the metric:

- ``OracleAgent``  emits the welfare-optimal allocation  -> welfare ratio should be exactly 1.0.
- ``NoTradeAgent`` keeps the initial endowments          -> ratio = no-trade / optimal (<1 when a
                                                            beneficial trade exists).

M1 replaces these with real per-agent negotiation over a metered language channel, then a jointly
agreed settlement. The ``ScriptedAgent`` protocol is the seam where LLM agents will plug in.
"""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from .env import TradeGame
from .oracle import optimal_allocation
from .settlement import render_settlement


@runtime_checkable
class ScriptedAgent(Protocol):
    name: str

    def settle(self, game: TradeGame) -> str:
        """Return a settlement-channel message (see settlement.py wire format)."""
        ...


class OracleAgent:
    name = "oracle-agent"

    def settle(self, game: TradeGame) -> str:
        return render_settlement(optimal_allocation(game))


class NoTradeAgent:
    name = "no-trade-agent"

    def settle(self, game: TradeGame) -> str:
        return render_settlement({n: dict(game.endowments[n]) for n in game.names()})

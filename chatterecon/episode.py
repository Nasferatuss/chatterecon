"""Run one episode: agent -> settlement -> metrics. The single seam everything else feeds.

M0 note on cost: there is no negotiation channel yet, so token counts are 0/0 ("metered but
degenerate"). From M1, ``tokens_in``/``tokens_out`` carry the real negotiation-channel cost that
forms the second Pareto axis (see [[pareto-welfare-vs-cost]]).
"""
from __future__ import annotations

from dataclasses import dataclass

from .env import Allocation, TradeGame
from .metrics import (
    is_pareto_improving,
    no_trade_welfare,
    realized_welfare,
    welfare_ratio,
)
from .oracle import optimal_welfare
from .settlement import parse_settlement


@dataclass
class EpisodeResult:
    settlement: Allocation
    realized: float
    optimal: float
    no_trade: float
    ratio: float
    pareto_improving: bool
    tokens_in: int = 0   # M0: degenerate (no negotiation channel)
    tokens_out: int = 0

    def summary(self) -> str:
        return (
            f"welfare {self.realized:g}/{self.optimal:g} "
            f"(ratio {self.ratio:.3f}, no-trade {self.no_trade:g}) | "
            f"pareto-improving={self.pareto_improving} | "
            f"tokens in/out={self.tokens_in}/{self.tokens_out}"
        )


def run_episode(game: TradeGame, agent) -> EpisodeResult:
    alloc = parse_settlement(game, agent.settle(game))
    optimal = optimal_welfare(game)
    realized = realized_welfare(game, alloc)
    return EpisodeResult(
        settlement=alloc,
        realized=realized,
        optimal=optimal,
        no_trade=no_trade_welfare(game),
        ratio=welfare_ratio(realized, optimal),
        pareto_improving=is_pareto_improving(game, alloc),
    )

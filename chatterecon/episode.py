"""Run one episode: agent -> settlement -> metrics. The single seam everything else feeds.

M0 note on cost: there is no negotiation channel yet, so token counts are 0/0 ("metered but
degenerate"). From M1, ``tokens_in``/``tokens_out`` carry the real negotiation-channel cost that
forms the second Pareto axis (see [[pareto-welfare-vs-cost]]).
"""
from __future__ import annotations

from dataclasses import dataclass, field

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
    tokens_in: int = 0   # M0: degenerate (no negotiation channel). M1+: real negotiation tokens.
    tokens_out: int = 0
    agreed: bool = True  # M1+: did the agents reach a deal? (scripted M0 agents always "agree")
    rounds: int = 0      # M1+: number of negotiation messages exchanged
    says: list[str] = field(default_factory=list)  # M2: each turn's free-form `say` (for H1 length trend)
    speakers: list[str] = field(default_factory=list)  # M4: speaker per `say` (for H3 shared-code overlap)

    def summary(self) -> str:
        return (
            f"welfare {self.realized:g}/{self.optimal:g} "
            f"(ratio {self.ratio:.3f}, no-trade {self.no_trade:g}) | "
            f"agreed={self.agreed} rounds={self.rounds} | "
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

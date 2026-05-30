"""The North-Star metric pieces. See [[pareto-welfare-vs-cost]].

- realized welfare: total utility under the allocation parsed from the settlement channel.
- optimal welfare:  the oracle's max (see oracle.py).
- welfare ratio:    realized / optimal in [0, 1] — the headline coordination-quality number.
- no-trade baseline: total utility if agents just keep their endowments.
- Pareto-improving:  each agent at least as well off as no-trade, at least one strictly better.

(The cost axis — tokens/$ — is degenerate at M0 because agents are scripted; it is metered from
M1 on. See episode.py.)
"""
from __future__ import annotations

from .env import Allocation, TradeGame, total_welfare


def no_trade_welfare(game: TradeGame) -> float:
    return total_welfare(game, game.endowments)


def realized_welfare(game: TradeGame, settled: Allocation) -> float:
    return total_welfare(game, settled)


def welfare_ratio(realized: float, optimal: float) -> float:
    """realized / optimal, clamped sensibly. If optimal == 0 (all items worthless) the ratio is 1.0
    by convention (nothing to coordinate over)."""
    if optimal == 0:
        return 1.0
    return realized / optimal


def is_pareto_improving(game: TradeGame, alloc: Allocation) -> bool:
    base = game.endowments
    weakly_better = True
    strictly_one = False
    for name in game.names():
        u_now = game.agent(name).utility(alloc[name])
        u_base = game.agent(name).utility(base[name])
        if u_now < u_base - 1e-9:
            weakly_better = False
        if u_now > u_base + 1e-9:
            strictly_one = True
    return weakly_better and strictly_one

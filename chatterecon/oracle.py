"""Deterministic welfare oracle — the ground truth ("IoU" analog) of the North-Star metric.

Objective (fixed 2026-05-30): **utilitarian sum**, i.e. maximize total welfare = sum of both
agents' utilities. Not Nash bargaining (see [[pareto-welfare-vs-cost]]).

Closed form: with linear utilities and independent items, the welfare-maximizing allocation gives
**every unit of each item to whichever agent values it more**. Ties are broken deterministically
by agent name so the oracle is a pure function. This is exact — no LP solver needed at M0 scale.
"""
from __future__ import annotations

from .env import Allocation, ItemCounts, TradeGame, total_welfare


def optimal_allocation(game: TradeGame) -> Allocation:
    a, b = game.agents
    pool = game.pool()
    alloc: Allocation = {a.name: {it: 0 for it in game.items},
                         b.name: {it: 0 for it in game.items}}
    for it in game.items:
        va, vb = a.values.get(it, 0.0), b.values.get(it, 0.0)
        # higher valuation wins all units; tie -> lexicographically smaller name (deterministic)
        winner = a.name if (va > vb or (va == vb and a.name <= b.name)) else b.name
        alloc[winner][it] = pool.get(it, 0)
    return alloc


def optimal_welfare(game: TradeGame) -> float:
    return total_welfare(game, optimal_allocation(game))

"""The **settlement channel** — the machine-readable record of the final allocation.

DECISION_DOC §10 insists negotiation (free language, metered) and settlement (typed, identical
across arms) be *separate* channels, and that welfare is read **only** from the typed settlement —
never an LLM judge. This module is that typed channel for M0: a strict, deterministic parser.

Wire format (JSON):
    {"allocation": {"<agent>": {"<item>": <int qty>, ...}, "<agent>": {...}}}

Anything malformed, non-integer, negative, naming the wrong agents, or violating conservation of
the pool raises ``SettlementError``. Parsing is a pure function of (game, message).
"""
from __future__ import annotations

import json

from .env import Allocation, TradeGame, is_feasible


class SettlementError(ValueError):
    """Raised when a settlement message cannot be parsed into a feasible allocation."""


def parse_settlement(game: TradeGame, message: str) -> Allocation:
    try:
        data = json.loads(message)
    except (json.JSONDecodeError, TypeError) as e:
        raise SettlementError(f"not valid JSON: {e}") from e

    if not isinstance(data, dict) or "allocation" not in data:
        raise SettlementError("missing top-level 'allocation' object")
    raw = data["allocation"]
    if not isinstance(raw, dict):
        raise SettlementError("'allocation' must be an object")

    if set(raw) != set(game.names()):
        raise SettlementError(f"allocation names {set(raw)} != agents {set(game.names())}")

    alloc: Allocation = {}
    for name, counts in raw.items():
        if not isinstance(counts, dict):
            raise SettlementError(f"holdings for {name} must be an object")
        norm = {it: 0 for it in game.items}
        for it, qty in counts.items():
            if it not in game.items:
                raise SettlementError(f"unknown item {it!r} in holdings for {name}")
            if isinstance(qty, bool) or not isinstance(qty, int):
                raise SettlementError(f"qty for {name}.{it} must be an integer, got {qty!r}")
            if qty < 0:
                raise SettlementError(f"negative qty for {name}.{it}: {qty}")
            norm[it] = qty
        alloc[name] = norm

    if not is_feasible(game, alloc):
        raise SettlementError("allocation does not conserve the pool (units lost/created)")
    return alloc


def render_settlement(alloc: Allocation) -> str:
    """Inverse of parse_settlement: emit a canonical settlement message."""
    return json.dumps({"allocation": alloc}, sort_keys=True)

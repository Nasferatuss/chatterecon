"""Experimental arms (DECISION_DOC §7). Config only — **not wired at M0** (agents are scripted).

These are the five conditions the real experiment compares on the (welfare, cost) plane. M1+ will
map each arm onto an agent configuration: the language channel it may use, whether a token penalty
applies, and whether agents share protocol memory across episodes.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ArmConfig:
    name: str
    lambda_cost: float | None  # token penalty λ; None = not applicable to this arm
    shared_memory: bool        # shared protocol memory across episodes?
    note: str


# λ values below are PLACEHOLDERS — the grid is an open calibration decision (DECISION_DOC §16,
# tuned at M1–M2). Do not treat 0.05 as final.
ARMS: dict[str, ArmConfig] = {
    "PRICE": ArmConfig("PRICE", None, False, "prices/offers only, no language — communication lower bound"),
    "B0":    ArmConfig("B0", 0.0, False, "free natural language, no penalty — welfare ceiling, expensive"),
    "B1":    ArmConfig("B1", 0.05, False, "penalty, no shared memory — do agents compress individually?"),
    "B2":    ArmConfig("B2", 0.05, True, "penalty + shared protocol memory — emergent shorthand (MAIN arm)"),
    "A":     ArmConfig("A", None, False, "hand-designed compact protocol — cheapness upper bound at given welfare"),
}

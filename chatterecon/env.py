"""M0 trading-game environment (non-LLM).

Concrete M0 instantiation — a deliberate, *pluggable* choice. DECISION_DOC §16 leaves the exact
utility/endowment form open, so M0 pins the simplest faithful version:

- 2 agents, a fixed set of integer-unit item types.
- Each agent has a private **linear** utility: a per-unit value for each item.
  utility(holding) = sum(value[item] * qty[item]).
- A *deal* reallocates the combined pool between the two agents; units are conserved.

Linear utilities are intentional: they make the welfare oracle exactly solvable in closed form
(see ``oracle.py``), so M0 has an unambiguous ground truth to test against.
"""
from __future__ import annotations

from dataclasses import dataclass

# qty per item; missing item == 0
ItemCounts = dict[str, int]
# agent name -> holdings
Allocation = dict[str, ItemCounts]


@dataclass(frozen=True)
class Agent:
    """A trader with a private linear valuation over items."""

    name: str
    values: dict[str, float]  # per-unit value; missing item == 0.0

    def utility(self, holding: ItemCounts) -> float:
        return float(sum(self.values.get(item, 0.0) * qty for item, qty in holding.items()))


@dataclass(frozen=True)
class TradeGame:
    """A single 2-agent trading instance: who exists, what they value, what they start with."""

    items: tuple[str, ...]
    agents: tuple[Agent, Agent]
    endowments: Allocation  # agent name -> initial counts

    def __post_init__(self) -> None:
        names = {a.name for a in self.agents}
        if len(names) != 2:
            raise ValueError("TradeGame requires exactly two distinctly-named agents")
        if set(self.endowments) != names:
            raise ValueError(f"endowments keys {set(self.endowments)} must equal agents {names}")
        for name, counts in self.endowments.items():
            if any(q < 0 for q in counts.values()):
                raise ValueError(f"negative endowment for {name}: {counts}")

    def agent(self, name: str) -> Agent:
        for a in self.agents:
            if a.name == name:
                return a
        raise KeyError(name)

    def names(self) -> tuple[str, str]:
        return (self.agents[0].name, self.agents[1].name)

    def pool(self) -> ItemCounts:
        """Total units of each item available across both endowments."""
        pool: ItemCounts = {it: 0 for it in self.items}
        for counts in self.endowments.values():
            for it, q in counts.items():
                pool[it] = pool.get(it, 0) + q
        return pool


def is_feasible(game: TradeGame, alloc: Allocation) -> bool:
    """An allocation is feasible iff it covers exactly the two agents, has non-negative integer
    counts, and conserves the pool item-by-item."""
    if set(alloc) != set(game.names()):
        return False
    pool = game.pool()
    got: ItemCounts = {it: 0 for it in pool}
    for counts in alloc.values():
        for it, q in counts.items():
            if not isinstance(q, int) or q < 0:
                return False
            got[it] = got.get(it, 0) + q
    return got == pool


def total_welfare(game: TradeGame, alloc: Allocation) -> float:
    """Utilitarian social welfare: the sum of both agents' private utilities ("biggest pie")."""
    return sum(game.agent(name).utility(holding) for name, holding in alloc.items())

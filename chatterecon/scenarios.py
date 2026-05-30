"""Game families for repeated rounds (M2).

A reusable shorthand only pays off if rounds *vary* — if the game were identical every round the
optimal "protocol" degenerates to "repeat last round's deal", which isn't language. So we sample
structurally-similar but quantitatively varied games from a fixed family:

    2 items (wood, ore); A values wood more, B values ore more (complementary), so a beneficial
    trade always exists. Endowments are crossed — each agent starts holding some of the item it
    values LESS — which guarantees the welfare-optimal allocation differs from the endowments
    (no-trade welfare < optimal welfare in every generated game).

Deterministic given a seed, so runs are reproducible (no hidden global RNG state).
"""
from __future__ import annotations

import random

from .env import Agent, TradeGame


def complementary_game(rng: random.Random) -> TradeGame:
    """One randomized complementary wood/ore game with a guaranteed beneficial trade."""
    a_wood, a_ore = rng.randint(3, 6), rng.randint(1, 2)   # A: wood ≫ ore
    b_ore, b_wood = rng.randint(3, 6), rng.randint(1, 2)   # B: ore ≫ wood

    # Crossed endowments: A holds ore-to-give, B holds wood-to-give → trade strictly helps.
    endow_a = {"wood": rng.randint(0, 2), "ore": rng.randint(1, 3)}
    endow_b = {"wood": rng.randint(1, 3), "ore": rng.randint(0, 2)}

    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": a_wood, "ore": a_ore}),
                Agent("B", {"wood": b_wood, "ore": b_ore})),
        endowments={"A": endow_a, "B": endow_b},
    )


def generate_games(n: int, seed: int = 0) -> list[TradeGame]:
    """A reproducible list of ``n`` complementary games."""
    rng = random.Random(seed)
    return [complementary_game(rng) for _ in range(n)]

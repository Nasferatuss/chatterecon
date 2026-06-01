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


# --- bundle family (M3+/(A)): high-dimensional deals with a recurring structure ------------
#
# Six item types split into two stable "families": A always values the A-family high and the
# B-family low; B is mirrored. So the *type* of the optimal deal recurs every round ("A takes the
# A-family, B takes the B-family") while the exact per-item quantities vary. That recurrence is what
# a learned shorthand can name cheaply (e.g. "standard split, this round's counts"), whereas a
# price-only agent must restate the full six-item allocation vector every round. This is the regime
# meant to give language a fair chance to beat PRICE — the 2-item complementary game is too small
# (the optimal deal is two numbers, trivially cheap to send). See [[chatterecon-m3-results]].

A_FAMILY = ("wood", "grain", "stone")
B_FAMILY = ("ore", "cloth", "spice")
BUNDLE_ITEMS = A_FAMILY + B_FAMILY


def bundle_game(rng: random.Random) -> TradeGame:
    """One randomized 6-item game with a stable family structure and a guaranteed beneficial trade."""
    a_vals = {it: rng.randint(5, 9) for it in A_FAMILY}
    a_vals.update({it: rng.randint(0, 2) for it in B_FAMILY})
    b_vals = {it: rng.randint(0, 2) for it in A_FAMILY}
    b_vals.update({it: rng.randint(5, 9) for it in B_FAMILY})

    # Crossed endowments: every unit starts with the agent who values it LESS, so moving each item
    # to its higher-valuer (the optimal allocation) is a strict improvement → no-trade < optimal.
    endow_a: dict[str, int] = {}
    endow_b: dict[str, int] = {}
    for it in BUNDLE_ITEMS:
        qty = rng.randint(1, 4)
        holder_a = a_vals[it] < b_vals[it]   # the lower-valuer holds it initially
        endow_a[it] = qty if holder_a else 0
        endow_b[it] = 0 if holder_a else qty

    return TradeGame(
        items=BUNDLE_ITEMS,
        agents=(Agent("A", a_vals), Agent("B", b_vals)),
        endowments={"A": endow_a, "B": endow_b},
    )


_FAMILIES = {"complementary": complementary_game, "bundle": bundle_game}


def generate_games(n: int, seed: int = 0, family: str = "complementary") -> list[TradeGame]:
    """A reproducible list of ``n`` games from a named family ("complementary" | "bundle")."""
    if family not in _FAMILIES:
        raise ValueError(f"unknown scenario family {family!r}; choose from {sorted(_FAMILIES)}")
    rng = random.Random(seed)
    make = _FAMILIES[family]
    return [make(rng) for _ in range(n)]

"""Scenario families: the 2-item complementary family and the 6-item bundle family ((A)).

The bundle family is the harder testbed meant to give language a fair chance to beat PRICE — it must
still guarantee a beneficial trade every round and be reproducible. Also checks the A baseline's
compact code generalizes to the larger item set.
"""
from __future__ import annotations

import pytest

from chatterecon.arms import ARMS
from chatterecon.baselines import BaselineAgent
from chatterecon.llm import MockLLM
from chatterecon.metrics import no_trade_welfare
from chatterecon.oracle import optimal_welfare
from chatterecon.scenarios import BUNDLE_ITEMS, generate_games


def test_bundle_games_are_six_item_with_beneficial_trade():
    games = generate_games(10, seed=3, family="bundle")
    assert len(games) == 10
    for g in games:
        assert g.items == BUNDLE_ITEMS
        assert len(g.items) == 6
        assert no_trade_welfare(g) < optimal_welfare(g)   # trade strictly helps every round


def test_bundle_structure_is_stable_across_rounds():
    # The optimal deal recurs in TYPE: A always ends with the A-family, B with the B-family.
    from chatterecon.oracle import optimal_allocation
    from chatterecon.scenarios import A_FAMILY, B_FAMILY
    for g in generate_games(8, seed=1, family="bundle"):
        opt = optimal_allocation(g)
        pool = g.pool()
        for it in A_FAMILY:
            assert opt["A"][it] == pool[it]      # A gets all of its family
        for it in B_FAMILY:
            assert opt["B"][it] == pool[it]      # B gets all of its family


def test_generate_games_family_dispatch_and_determinism():
    first = next(g.items for g in generate_games(3, seed=0, family="complementary"))
    assert first == ("wood", "ore")
    assert [g.endowments for g in generate_games(4, seed=5, family="bundle")] == \
           [g.endowments for g in generate_games(4, seed=5, family="bundle")]
    with pytest.raises(ValueError):
        generate_games(2, seed=0, family="nope")


def test_arm_A_compact_code_generalizes_to_bundle_items():
    g = generate_games(1, seed=0, family="bundle")[0]
    agent = BaselineAgent("A", MockLLM([]), ARMS["A"])
    prompt = agent.for_round(g, None).system_prompt()
    # the designed code lists all six items in a fixed slash-separated order
    assert "/".join(BUNDLE_ITEMS) in prompt

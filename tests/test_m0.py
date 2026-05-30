"""M0 gate (DECISION_DOC §14): the oracle optimum and welfare are computed correctly on >=3 manual
cases, and the settlement channel parses deterministically (rejecting malformed/infeasible input).

Each case below has its optimal welfare worked out by hand in the comments.
"""
from __future__ import annotations

import pytest

from chatterecon.agents import NoTradeAgent, OracleAgent
from chatterecon.env import Agent, TradeGame, is_feasible, total_welfare
from chatterecon.episode import run_episode
from chatterecon.metrics import is_pareto_improving, no_trade_welfare, welfare_ratio
from chatterecon.oracle import optimal_allocation, optimal_welfare
from chatterecon.settlement import SettlementError, parse_settlement, render_settlement


# ---- three hand-checked games -------------------------------------------------------------

def game_complementary() -> TradeGame:
    # A: wood=3 ore=1 ; B: wood=1 ore=4 ; each starts {wood1, ore1}; pool {wood2, ore2}
    # no-trade  = (3+1) + (1+4) = 9
    # optimal   = wood->A (2*3=6), ore->B (2*4=8) = 14
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 3, "ore": 1}), Agent("B", {"wood": 1, "ore": 4})),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


def game_identical() -> TradeGame:
    # Both value wood=2 ore=2 ; pool {wood1, ore1}. Every allocation totals 4 -> no trade can help.
    # no-trade = 2 + 2 = 4 ; optimal = 4
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 2, "ore": 2}), Agent("B", {"wood": 2, "ore": 2})),
        endowments={"A": {"wood": 1, "ore": 0}, "B": {"wood": 0, "ore": 1}},
    )


def game_three_items() -> TradeGame:
    # A: wood5 ore2 gold1 ; B: wood1 ore2 gold6 ; each starts {1,1,1}; pool {2,2,2}
    # no-trade = (5+2+1) + (1+2+6) = 17
    # optimal  = wood->A(10) + ore->A(tie, 4) + gold->B(12) = 26
    return TradeGame(
        items=("wood", "ore", "gold"),
        agents=(Agent("A", {"wood": 5, "ore": 2, "gold": 1}),
                Agent("B", {"wood": 1, "ore": 2, "gold": 6})),
        endowments={"A": {"wood": 1, "ore": 1, "gold": 1},
                    "B": {"wood": 1, "ore": 1, "gold": 1}},
    )


CASES = [
    (game_complementary, 9.0, 14.0),
    (game_identical, 4.0, 4.0),
    (game_three_items, 17.0, 26.0),
]


@pytest.mark.parametrize("make_game, expected_no_trade, expected_optimal", CASES)
def test_oracle_and_welfare_match_hand_computation(make_game, expected_no_trade, expected_optimal):
    game = make_game()
    assert no_trade_welfare(game) == expected_no_trade
    assert optimal_welfare(game) == expected_optimal
    # the oracle's allocation is feasible and actually achieves the optimum
    opt = optimal_allocation(game)
    assert is_feasible(game, opt)
    assert total_welfare(game, opt) == expected_optimal


@pytest.mark.parametrize("make_game, _nt, expected_optimal", CASES)
def test_oracle_agent_hits_ratio_one(make_game, _nt, expected_optimal):
    game = make_game()
    result = run_episode(game, OracleAgent())
    assert result.realized == expected_optimal
    assert result.ratio == pytest.approx(1.0)
    assert result.tokens_in == 0 and result.tokens_out == 0  # M0 cost axis is degenerate


@pytest.mark.parametrize("make_game, expected_no_trade, expected_optimal", CASES)
def test_no_trade_agent_ratio(make_game, expected_no_trade, expected_optimal):
    game = make_game()
    result = run_episode(game, NoTradeAgent())
    assert result.realized == expected_no_trade
    assert result.ratio == pytest.approx(expected_no_trade / expected_optimal)


def test_pareto_flags():
    # complementary: the optimal split strictly helps both -> Pareto-improving
    g = game_complementary()
    assert is_pareto_improving(g, optimal_allocation(g)) is True
    # identical-values: optimal (all to A by tie-break) makes B worse off -> NOT Pareto-improving
    g2 = game_identical()
    assert is_pareto_improving(g2, optimal_allocation(g2)) is False
    # no-trade is never strictly improving over itself
    assert is_pareto_improving(g, g.endowments) is False


def test_welfare_ratio_zero_optimal_is_one():
    assert welfare_ratio(0.0, 0.0) == 1.0


# ---- settlement channel: deterministic parse + strict rejection ---------------------------

def test_settlement_round_trip():
    g = game_complementary()
    opt = optimal_allocation(g)
    assert parse_settlement(g, render_settlement(opt)) == opt


def test_settlement_parse_is_deterministic():
    g = game_three_items()
    msg = render_settlement(optimal_allocation(g))
    assert parse_settlement(g, msg) == parse_settlement(g, msg)


@pytest.mark.parametrize("bad", [
    "not json at all",
    "{}",                                              # missing 'allocation'
    '{"allocation": []}',                              # not an object
    '{"allocation": {"A": {"wood": 2, "ore": 2}}}',    # wrong agent set (missing B)
    '{"allocation": {"A": {"wood": 2, "ore": 2}, "C": {"wood": 0, "ore": 0}}}',  # wrong name
    '{"allocation": {"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 0}}}',  # loses 1 ore (total ore 1 != pool 2)
    '{"allocation": {"A": {"wood": 3, "ore": 2}, "B": {"wood": 0, "ore": 0}}}',  # creates wood
    '{"allocation": {"A": {"wood": -1, "ore": 2}, "B": {"wood": 3, "ore": 0}}}', # negative
    '{"allocation": {"A": {"wood": 2, "ore": 2, "gold": 0}, "B": {"wood": 0, "ore": 0}}}',  # unknown item
    '{"allocation": {"A": {"wood": 1.5, "ore": 2}, "B": {"wood": 1, "ore": 0}}}',  # non-integer
])
def test_settlement_rejects_bad_input(bad):
    g = game_complementary()
    with pytest.raises(SettlementError):
        parse_settlement(g, bad)

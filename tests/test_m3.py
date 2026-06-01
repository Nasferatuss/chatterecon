"""M3 gate: baseline arms PRICE (offers only) and A (hand-designed compact protocol).

Fully offline (MockLLM). Same complementary game as M2 (optimal 14, no-trade 9). Verifies the two
frontier endpoints reach the optimum through the reused negotiation loop, that PRICE truly emits no
language, and that the arm→agent factory dispatches correctly.
"""
from __future__ import annotations

import pytest

from chatterecon.arms import ARMS
from chatterecon.baselines import BaselineAgent
from chatterecon.env import Agent, TradeGame
from chatterecon.factory import make_pair
from chatterecon.llm import MockLLM
from chatterecon.protocol_agent import ProtocolAgent
from chatterecon.repeated import run_repeated

# Optimal split for the game below: wood→A (3>1), ore→B (4>1) → A{w2,o0}, B{w0,o2}, welfare 14.
OPTIMAL = '{"A": {"wood": 2, "ore": 0}, "B": {"wood": 0, "ore": 2}}'
PRICE_PROPOSE = f'{{"proposal": {OPTIMAL}, "accept": false}}'
PRICE_ACCEPT = '{"proposal": null, "accept": true}'
A_PROPOSE = f'{{"say": "2/0", "proposal": {OPTIMAL}, "accept": false}}'
A_ACCEPT = '{"say": "0/2", "proposal": null, "accept": true}'


def game() -> TradeGame:
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 3, "ore": 1}), Agent("B", {"wood": 1, "ore": 4})),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


def _pair(arm, n, a_script, b_script):
    return (BaselineAgent("A", MockLLM(a_script * n), arm),
            BaselineAgent("B", MockLLM(b_script * n), arm))


# --- PRICE: reaches optimum with ZERO language --------------------------------------------

def test_price_reaches_optimum_without_language():
    arm = ARMS["PRICE"]
    a, b = _pair(arm, 3, [PRICE_PROPOSE], [PRICE_ACCEPT])
    run = run_repeated([game()] * 3, a, b, arm)

    assert run.mean_ratio == pytest.approx(1.0)
    assert run.agreement_rate == pytest.approx(1.0)
    # communication lower bound: no free-form language at all
    assert all(r.avg_say_chars == 0 for r in run.rounds)
    assert run.protocol_notes == []                 # baselines have no shared memory
    # λ N/A → net payoff is just realized welfare (no penalty)
    for r in run.rounds:
        assert r.net_payoff == pytest.approx(r.episode.realized)


# --- A: reaches optimum with a tiny fixed code --------------------------------------------

def test_a_reaches_optimum_with_compact_code():
    arm = ARMS["A"]
    a, b = _pair(arm, 3, [A_PROPOSE], [A_ACCEPT])
    run = run_repeated([game()] * 3, a, b, arm)

    assert run.mean_ratio == pytest.approx(1.0)
    assert run.agreement_rate == pytest.approx(1.0)
    # A speaks, but only the designed compact code — short messages, not prose
    assert all(0 < r.avg_say_chars <= 6 for r in run.rounds)
    assert run.protocol_notes == []


# --- malformed baseline output degrades to no-trade, no crash -----------------------------

def test_baseline_garbage_falls_back_to_no_trade():
    arm = ARMS["PRICE"]
    a, b = _pair(arm, 2, ["nonsense"], ["also bad"])
    run = run_repeated([game()] * 2, a, b, arm, max_messages=2)
    assert run.agreement_rate == pytest.approx(0.0)


# --- factory dispatch ----------------------------------------------------------------------

def test_make_pair_dispatches_by_arm():
    llm = MockLLM([])
    for name in ("PRICE", "A"):
        a, b = make_pair(ARMS[name], llm)
        assert isinstance(a, BaselineAgent) and isinstance(b, BaselineAgent)
    for name in ("B0", "B1", "B2"):
        a, b = make_pair(ARMS[name], llm)
        assert isinstance(a, ProtocolAgent) and isinstance(b, ProtocolAgent)


def test_baseline_agent_rejects_non_baseline_arm():
    with pytest.raises(ValueError):
        BaselineAgent("A", MockLLM([]), ARMS["B2"])

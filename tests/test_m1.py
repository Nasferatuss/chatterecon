"""M1 gate: two LLM agents negotiate over a metered channel and settle by agreement. Run fully
offline with MockLLM (deterministic scripted replies) — no network, no API key.

Reuses the complementary game from M0: optimal welfare 14, no-trade 9.
"""
from __future__ import annotations

import pytest

from chatterecon.agents import LLMNegotiatingAgent
from chatterecon.env import Agent, TradeGame
from chatterecon.llm import MockLLM
from chatterecon.negotiation import run_negotiation


def game_complementary() -> TradeGame:
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 3, "ore": 1}), Agent("B", {"wood": 1, "ore": 4})),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


OPTIMAL_ENVELOPE = (
    '{"say": "I value wood, you value ore — take all the ore.", '
    '"proposal": {"A": {"wood": 2, "ore": 0}, "B": {"wood": 0, "ore": 2}}, '
    '"accept": false}'
)


def test_agreement_reaches_optimal():
    g = game_complementary()
    a = LLMNegotiatingAgent(g, "A", MockLLM([OPTIMAL_ENVELOPE]))
    b = LLMNegotiatingAgent(g, "B", MockLLM(['{"say": "Deal.", "proposal": null, "accept": true}']))
    res = run_negotiation(g, a, b, max_messages=8)

    assert res.agreed is True
    assert res.rounds == 2                      # A proposes, B accepts
    assert res.realized == 14.0
    assert res.ratio == pytest.approx(1.0)
    assert res.pareto_improving is True
    assert res.tokens_in > 0 and res.tokens_out > 0   # cost axis is now live


def test_mutual_identical_proposal_closes():
    g = game_complementary()
    a = LLMNegotiatingAgent(g, "A", MockLLM([OPTIMAL_ENVELOPE]))
    b = LLMNegotiatingAgent(g, "B", MockLLM([OPTIMAL_ENVELOPE]))  # B proposes the same split
    res = run_negotiation(g, a, b, max_messages=8)
    assert res.agreed is True
    assert res.rounds == 2
    assert res.ratio == pytest.approx(1.0)


def test_no_agreement_falls_back_to_no_trade():
    g = game_complementary()
    chatter = '{"say": "Just chatting, no offer.", "proposal": null, "accept": false}'
    a = LLMNegotiatingAgent(g, "A", MockLLM([chatter] * 4))
    b = LLMNegotiatingAgent(g, "B", MockLLM([chatter] * 4))
    res = run_negotiation(g, a, b, max_messages=4)

    assert res.agreed is False
    assert res.rounds == 4
    assert res.settlement == g.endowments          # kept endowments
    assert res.realized == 9.0
    assert res.ratio == pytest.approx(9.0 / 14.0)


def test_infeasible_proposal_is_ignored_not_crashed():
    g = game_complementary()
    # A "proposes" an allocation that creates units (wood 3 > pool 2) -> must be ignored
    bad = ('{"say": "take everything", '
           '"proposal": {"A": {"wood": 3, "ore": 2}, "B": {"wood": 0, "ore": 0}}, '
           '"accept": false}')
    a = LLMNegotiatingAgent(g, "A", MockLLM([bad]))
    b = LLMNegotiatingAgent(g, "B", MockLLM(['{"say": "ok", "proposal": null, "accept": true}']))
    res = run_negotiation(g, a, b, max_messages=2)
    # B accepted but A's proposal was infeasible -> no standing proposal -> no deal
    assert res.agreed is False
    assert res.settlement == g.endowments


def test_garbage_llm_output_does_not_crash():
    g = game_complementary()
    a = LLMNegotiatingAgent(g, "A", MockLLM(["totally not json"]))
    b = LLMNegotiatingAgent(g, "B", MockLLM(["also not json"]))
    res = run_negotiation(g, a, b, max_messages=2)
    assert res.agreed is False           # nothing parsed -> no proposals -> no deal
    assert res.settlement == g.endowments

"""M2 gate: repeated rounds + shared protocol memory + λ token penalty (arms B0/B1/B2).

Fully offline (MockLLM) — no network, no key. Reuses the M1 complementary game (optimal 14,
no-trade 9) repeated across rounds so proposals stay feasible and the math is hand-checkable.
"""
from __future__ import annotations

import pytest

from chatterecon.arms import ARMS
from chatterecon.env import Agent, TradeGame
from chatterecon.episode import EpisodeResult
from chatterecon.llm import MockLLM
from chatterecon.metrics import no_trade_welfare
from chatterecon.oracle import optimal_welfare
from chatterecon.protocol import SharedProtocol
from chatterecon.protocol_agent import ProtocolAgent
from chatterecon.repeated import RoundResult, RunResult, run_repeated
from chatterecon.scenarios import generate_games

PROPOSE = ('{"say": "wood for me, ore for you", '
           '"proposal": {"A": {"wood": 2, "ore": 0}, "B": {"wood": 0, "ore": 2}}, '
           '"accept": false, "memo": "A=wood B=ore"}')
ACCEPT = '{"say": "deal", "proposal": null, "accept": true, "memo": ""}'


def game() -> TradeGame:
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 3, "ore": 1}), Agent("B", {"wood": 1, "ore": 4})),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


def _pair(arm, n_rounds, a_script, b_script):
    a = ProtocolAgent("A", MockLLM(a_script * n_rounds), arm)
    b = ProtocolAgent("B", MockLLM(b_script * n_rounds), arm)
    return a, b


# --- SharedProtocol unit -------------------------------------------------------------------

def test_shared_protocol_append_render_and_bound():
    p = SharedProtocol(max_notes=3)
    assert p.render().startswith("(empty")
    assert p.append("  first  ") is True       # trimmed + stored
    assert p.append("") is False               # empty ignored
    assert p.append("   ") is False            # whitespace ignored
    for n in ["a", "b", "c", "d"]:
        p.append(n)
    assert p.notes == ["b", "c", "d"]          # bounded to last max_notes
    assert "- d" in p.render()


def test_shared_protocol_dedups_identical_notes():
    p = SharedProtocol(max_notes=8)
    assert p.append("1W-2O") is True
    assert p.append("1W-2O") is False          # exact duplicate → no-op (not re-paid for)
    assert p.append("3W-1O") is True
    assert p.notes == ["1W-2O", "3W-1O"]        # distinct conventions only


# --- repeated run reaches optimal; λ=0 net == realized (B0) --------------------------------

def test_b0_repeated_reaches_optimal():
    arm = ARMS["B0"]
    assert arm.lambda_cost == 0.0 and arm.shared_memory is False
    a, b = _pair(arm, 3, [PROPOSE], [ACCEPT])
    run = run_repeated([game()] * 3, a, b, arm)

    assert len(run.rounds) == 3
    assert run.mean_ratio == pytest.approx(1.0)
    assert run.agreement_rate == pytest.approx(1.0)
    # λ=0 → net payoff equals realized welfare, no token tax
    for r in run.rounds:
        assert r.net_payoff == pytest.approx(r.episode.realized)
    assert run.protocol_notes == []            # B0 has no shared memory


# --- λ penalty actually subtracts tokens (B1) ----------------------------------------------

def test_b1_net_payoff_subtracts_lambda_tokens():
    arm = ARMS["B1"]
    assert arm.lambda_cost and arm.lambda_cost > 0 and arm.shared_memory is False
    a, b = _pair(arm, 2, [PROPOSE], [ACCEPT])
    run = run_repeated([game()] * 2, a, b, arm)

    for r in run.rounds:
        # λ taxes GENERATION tokens only (tokens_out), not total — see run_repeated rationale
        assert r.episode.tokens_out > 0
        assert r.net_payoff == pytest.approx(r.episode.realized - arm.lambda_cost * r.episode.tokens_out)
        assert r.net_payoff < r.episode.realized          # penalty bites
    assert run.protocol_notes == []                        # B1: still no shared memory


# --- shared memory captures memos only under B2 --------------------------------------------

def test_b2_memos_land_in_shared_protocol():
    arm = ARMS["B2"]
    assert arm.shared_memory is True
    a, b = _pair(arm, 3, [PROPOSE], [ACCEPT])
    run = run_repeated([game()] * 3, a, b, arm)

    # A writes the SAME memo "A=wood B=ore" every round; B writes empty memos (dropped).
    # Dedup (2026-06-01): the identical convention is stored once, not 3× → carrying cost stays flat.
    assert run.protocol_notes == ["A=wood B=ore"]


def test_b1_drops_memos_no_crash():
    arm = ARMS["B1"]
    a, b = _pair(arm, 2, [PROPOSE], [ACCEPT])   # PROPOSE carries a memo, but B1 has no blackboard
    run = run_repeated([game()] * 2, a, b, arm)
    assert run.protocol_notes == []
    assert run.mean_ratio == pytest.approx(1.0)


# --- H1 length-trend metric ----------------------------------------------------------------

def _round(i, say_chars):
    ep = EpisodeResult(settlement={}, realized=14.0, optimal=14.0, no_trade=9.0,
                       ratio=1.0, pareto_improving=True)
    return RoundResult(index=i, episode=ep, net_payoff=14.0, avg_say_chars=say_chars)


def test_length_trend_detects_compression():
    # say-length shrinks across rounds → second half < first half → negative delta
    run = RunResult(arm="B2", lambda_cost=0.05,
                    rounds=[_round(0, 100), _round(1, 90), _round(2, 30), _round(3, 20)])
    first, second, delta = run.length_trend()
    assert first == pytest.approx(95.0)
    assert second == pytest.approx(25.0)
    assert delta < 0                            # H1 signature: messages got shorter


# --- generator guarantees a beneficial trade -----------------------------------------------

def test_generator_games_have_beneficial_trade():
    games = generate_games(12, seed=7)
    assert len(games) == 12
    for g in games:
        assert no_trade_welfare(g) < optimal_welfare(g)   # trade strictly helps in every game


def test_generator_is_deterministic():
    assert [g.endowments for g in generate_games(5, seed=1)] == \
           [g.endowments for g in generate_games(5, seed=1)]


# --- garbage output degrades gracefully ----------------------------------------------------

def test_garbage_falls_back_to_no_trade():
    arm = ARMS["B0"]
    a, b = _pair(arm, 2, ["not json"], ["also not"])
    run = run_repeated([game()] * 2, a, b, arm, max_messages=2)
    g = game()
    expected = no_trade_welfare(g) / optimal_welfare(g)
    assert run.agreement_rate == pytest.approx(0.0)
    assert run.mean_ratio == pytest.approx(expected)

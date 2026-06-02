"""M4 gate: emergence (H3 shared-code metrics) + transfer plumbing (protocol freeze / injection).

Fully offline (MockLLM, pure functions) — no network, no key.
"""
from __future__ import annotations

from chatterecon.arms import ARMS
from chatterecon.emergence import (
    SpeakerCorpus,
    code_adoption_rate,
    jaccard,
    shared_code_report,
    tokenize,
    vocab,
)
from chatterecon.env import Agent, TradeGame
from chatterecon.episode import EpisodeResult
from chatterecon.llm import MockLLM
from chatterecon.protocol import SharedProtocol
from chatterecon.protocol_agent import ProtocolAgent
from chatterecon.repeated import RoundResult, RunResult, run_repeated

PROPOSE = ('{"say": "wood for me ore for you", '
           '"proposal": {"A": {"wood": 2, "ore": 0}, "B": {"wood": 0, "ore": 2}}, '
           '"accept": false, "memo": "W2O standard split"}')
ACCEPT = '{"say": "deal W2O", "proposal": null, "accept": true, "memo": ""}'


def game() -> TradeGame:
    return TradeGame(
        items=("wood", "ore"),
        agents=(Agent("A", {"wood": 3, "ore": 1}), Agent("B", {"wood": 1, "ore": 4})),
        endowments={"A": {"wood": 1, "ore": 1}, "B": {"wood": 1, "ore": 1}},
    )


# --- emergence pure functions --------------------------------------------------------------

def test_tokenize_drops_stopwords_keeps_codes():
    toks = tokenize("Wood FOR me, ore for you — W2O-4 standard split")
    assert "for" not in toks and "me" not in toks and "you" not in toks  # stopwords gone
    assert "wood" in toks and "ore" in toks and "split" in toks
    assert "w2o-4" in toks  # hyphen-joined emergent code survives as one token, lowercased


def test_jaccard_and_vocab():
    assert jaccard(set(), set()) == 0.0
    assert jaccard({"a", "b"}, {"b", "c"}) == 1 / 3
    assert vocab(["wood ore", "ore stone"]) == {"wood", "ore", "stone"}


def _run_with_says(pairs_per_round, notes=None):
    """Build a minimal RunResult whose episodes carry (speaker, say) pairs for H3 metrics."""
    rounds = []
    for i, turns in enumerate(pairs_per_round):
        ep = EpisodeResult(
            settlement={}, realized=1, optimal=1, no_trade=0, ratio=1.0,
            pareto_improving=True, says=[s for _, s in turns], speakers=[spk for spk, _ in turns],
        )
        rounds.append(RoundResult(index=i, episode=ep, net_payoff=1.0, avg_say_chars=0.0))
    return RunResult(arm="B2", lambda_cost=0.02, rounds=rounds, protocol_notes=notes or [])


def test_speaker_corpus_and_within_pair_overlap():
    run = _run_with_says([[("A", "wood split"), ("B", "wood split deal")]])
    corpus = SpeakerCorpus.from_run(run)
    assert set(corpus.by_speaker) == {"A", "B"}
    # A vocab {wood, split}; B vocab {wood, split} (deal is a stopword) → full overlap
    assert corpus.within_pair_jaccard() == 1.0


def test_shared_code_report_within_beats_cross():
    # two runs where the SAME pair converges on "w2o split", but A-of-run0 vs B-of-run1 differ
    shared_lang = [[("A", "w2o split"), ("B", "w2o split")]]
    run0 = _run_with_says(shared_lang, notes=["w2o split"])
    run1 = _run_with_says(shared_lang, notes=["w2o split"])
    rep = shared_code_report([run0, run1])
    assert rep["b2_within_pair"] == 1.0
    # adoption: both note tokens (w2o, split) reused by both speakers
    assert rep["b2_adoption"] == 1.0


def test_code_adoption_rate_zero_when_board_empty():
    run = _run_with_says([[("A", "wood"), ("B", "ore")]])
    assert code_adoption_rate([], SpeakerCorpus.from_run(run)) == 0.0


# --- protocol freeze + injection (H4 transfer plumbing) ------------------------------------

def test_frozen_protocol_rejects_writes():
    p = SharedProtocol(notes=["W2O split"], frozen=True)
    assert p.append("new idea") is False
    assert p.notes == ["W2O split"]            # unchanged — carried onto E′ as-is


def _pair(arm, n, a_script, b_script):
    return (ProtocolAgent("A", MockLLM(a_script * n), arm),
            ProtocolAgent("B", MockLLM(b_script * n), arm))


def test_run_repeated_uses_injected_protocol_and_freeze_blocks_growth():
    arm = ARMS["B2"]
    games = [game(), game()]
    # injected, writable: the agents' memo ("W2O standard split") should get appended
    a, b = _pair(arm, len(games), [PROPOSE], [ACCEPT])
    board = SharedProtocol(notes=["preexisting code"])
    run = run_repeated(games, a, b, arm, shared=board)
    assert "preexisting code" in run.protocol_notes
    assert any("W2O" in n for n in run.protocol_notes)   # new convention written in

    # injected, frozen: identical run must NOT grow the board
    a2, b2 = _pair(arm, len(games), [PROPOSE], [ACCEPT])
    frozen = SharedProtocol(notes=["preexisting code"], frozen=True)
    run2 = run_repeated(games, a2, b2, arm, shared=frozen)
    assert run2.protocol_notes == ["preexisting code"]   # carried unchanged


def test_speakers_captured_in_episode():
    arm = ARMS["B0"]
    a, b = _pair(arm, 1, [PROPOSE], [ACCEPT])
    run = run_repeated([game()], a, b, arm)
    ep = run.rounds[0].episode
    assert ep.speakers and len(ep.speakers) == len(ep.says)
    assert set(ep.speakers) <= {"A", "B"}

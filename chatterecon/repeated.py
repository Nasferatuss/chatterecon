"""M2 driver: the same two agents play a *sequence* of games (repeated rounds), optionally sharing
protocol memory and paying a token penalty λ. This is where an emergent shorthand should appear —
and where we measure whether it does.

What M2 adds on top of M1's single-episode ``run_negotiation``:
- repeated rounds over a family of structurally-similar games (see scenarios.py);
- a shared protocol blackboard carried across rounds (arm B2★, see protocol.py);
- λ token penalty entering a recorded *net payoff* = realized welfare − λ·tokens.

Hypotheses this harness is built to test (DECISION_DOC §8):
- **H1** — under penalty + shared memory, per-round message length falls across rounds while
  welfare holds (agents compress into a shorthand). Read from ``length_trend``.
- **H2** — at equal welfare, B2 (penalty + memory) spends fewer tokens than B0 (free) / B1
  (penalty, no memory). Read by comparing ``mean_ratio`` vs ``mean_tokens_out`` across arms
  (use the generation axis, not ``mean_tokens`` total — the prompt boilerplate swamps total; see
  the 2026-06-01 result in [[chatterecon-m2-results]]).

Welfare is always scored by the oracle from the typed settlement, never from language or memos.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .arms import ArmConfig
from .env import TradeGame
from .episode import EpisodeResult
from .negotiation import run_negotiation
from .protocol import SharedProtocol
from .protocol_agent import ProtocolAgent


@dataclass
class RoundResult:
    index: int
    episode: EpisodeResult
    net_payoff: float       # realized welfare − λ·tokens_out (see run_repeated for why out-only)
    avg_say_chars: float    # mean length of the round's free-form `say` messages (H1 proxy)


@dataclass
class RunResult:
    arm: str
    lambda_cost: float
    rounds: list[RoundResult]
    protocol_notes: list[str] = field(default_factory=list)  # final shared blackboard (B2)

    # ---- aggregates (cost/quality axes for the frontier) ----
    @property
    def mean_ratio(self) -> float:
        return _mean([r.episode.ratio for r in self.rounds])

    @property
    def mean_tokens(self) -> float:
        return _mean([r.episode.tokens_in + r.episode.tokens_out for r in self.rounds])

    @property
    def mean_tokens_in(self) -> float:
        """Prompt-side tokens — dominated by the fixed JSON spec + game description (boilerplate).
        Largely insensitive to message compression, so it swamps the H2 signal in ``mean_tokens``."""
        return _mean([r.episode.tokens_in for r in self.rounds])

    @property
    def mean_tokens_out(self) -> float:
        """Generation-side tokens — what λ actually penalizes and what compression reduces. This is
        the cost axis that should respond to an emergent shorthand (use it, not total, for H2)."""
        return _mean([r.episode.tokens_out for r in self.rounds])

    @property
    def mean_net_payoff(self) -> float:
        return _mean([r.net_payoff for r in self.rounds])

    @property
    def agreement_rate(self) -> float:
        return _mean([1.0 if r.episode.agreed else 0.0 for r in self.rounds])

    def length_trend(self) -> tuple[float, float, float]:
        """(first-half mean say-length, second-half mean, delta=second−first).

        H1 predicts a negative delta (messages shrink) when a shorthand emerges."""
        lens = [r.avg_say_chars for r in self.rounds]
        if len(lens) < 2:
            return (_mean(lens), _mean(lens), 0.0)
        mid = len(lens) // 2
        first, second = _mean(lens[:mid]), _mean(lens[mid:])
        return (first, second, second - first)

    def summary(self) -> str:
        first, second, delta = self.length_trend()
        return (
            f"arm={self.arm} λ={self.lambda_cost:g} rounds={len(self.rounds)} | "
            f"mean ratio={self.mean_ratio:.3f} | mean tokens={self.mean_tokens:.0f} "
            f"(in={self.mean_tokens_in:.0f} out={self.mean_tokens_out:.0f}) | "
            f"mean net={self.mean_net_payoff:.2f} | agree={self.agreement_rate:.0%} | "
            f"say-len {first:.0f}→{second:.0f} (Δ{delta:+.0f}) | notes={len(self.protocol_notes)}"
        )


def run_repeated(
    games: list[TradeGame],
    agent_a: ProtocolAgent,
    agent_b: ProtocolAgent,
    arm: ArmConfig,
    max_messages: int = 8,
    on_round=None,
    shared: SharedProtocol | None = None,
) -> RunResult:
    """Play ``games`` in order with the same pair of agents. Returns per-round + aggregate results.

    ``on_round(RoundResult)`` is an optional callback (e.g. for live pacing / logging).

    ``shared`` lets the caller inject a pre-existing blackboard (M4/H4 transfer: train a protocol on
    env E, then pass it — optionally ``frozen`` — to a second run on E′). If omitted, a fresh board
    is created for shared-memory arms. Ignored for arms without shared memory."""
    if arm.shared_memory:
        shared = shared if shared is not None else SharedProtocol()
    else:
        shared = None
    lam = arm.lambda_cost or 0.0
    rounds: list[RoundResult] = []

    for i, game in enumerate(games):
        ra = agent_a.for_round(game, shared)
        rb = agent_b.for_round(game, shared)
        ep = run_negotiation(game, ra, rb, max_messages=max_messages)
        # λ taxes GENERATION tokens only (tokens_out), not total. Rationale (2026-06-01 finding):
        # tokens_in is dominated by the fixed prompt boilerplate (JSON spec + game description) the
        # agent cannot control — taxing it just adds a constant and drowns the compression signal.
        # tokens_out is what the agent actually emits and what an emergent shorthand reduces, so it
        # is the only part λ should price. See [[chatterecon-m2-results]].
        net = ep.realized - lam * ep.tokens_out
        rr = RoundResult(
            index=i,
            episode=ep,
            net_payoff=net,
            avg_say_chars=_mean([len(s) for s in ep.says]),
        )
        rounds.append(rr)
        if on_round is not None:
            on_round(rr)

    return RunResult(
        arm=arm.name,
        lambda_cost=lam,
        rounds=rounds,
        protocol_notes=list(shared.notes) if shared is not None else [],
    )


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0

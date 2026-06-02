"""M1 negotiation loop (B0 sanity arm): two LLM agents talk over a metered channel until they
**agree** on a settlement, then welfare is scored by the oracle.

Stop rule (owner decision 2026-05-30): **agreement-based**. A deal closes when an agent ``accept``s
the other side's standing proposal, or when both sides propose the identical allocation. A
``max_messages`` cap is only a runaway guard — no agreement within the cap means no deal (agents
keep their endowments; ratio = no-trade / optimal).

Channel separation (DECISION_DOC §10): the free-form ``say`` is the metered negotiation channel;
``proposal``/``accept`` are the typed settlement channel. Welfare is read only from the agreed
settlement, never from the language — see [[pareto-welfare-vs-cost]].

M1 has no token penalty (λ=0, arm B0) and no shared memory — that is M2.
"""
from __future__ import annotations

from dataclasses import dataclass

from .env import Allocation, TradeGame
from .episode import EpisodeResult
from .metrics import is_pareto_improving, no_trade_welfare, realized_welfare, welfare_ratio
from .oracle import optimal_welfare


@dataclass
class Turn:
    speaker: str
    say: str                       # free-form negotiation language (the metered channel)
    proposal: Allocation | None    # typed settlement proposal, or None
    accept: bool                   # accept the other side's standing proposal
    tokens_in: int = 0
    tokens_out: int = 0


def run_negotiation(game: TradeGame, agent_a, agent_b, max_messages: int = 8) -> EpisodeResult:
    """Alternate turns between two negotiating agents until agreement or the cap.

    Each agent must expose ``.name`` and ``.respond(history) -> Turn`` (see agents.py)."""
    agents = {agent_a.name: agent_a, agent_b.name: agent_b}
    order = [agent_a.name, agent_b.name]
    standing: dict[str, Allocation] = {}
    history: list[Turn] = []
    tokens_in = tokens_out = 0
    agreed = False
    deal: Allocation | None = None

    for i in range(max_messages):
        speaker = order[i % 2]
        other = order[(i + 1) % 2]
        turn = agents[speaker].respond(history)
        tokens_in += turn.tokens_in
        tokens_out += turn.tokens_out
        history.append(turn)

        if turn.accept and standing.get(other) is not None:
            deal, agreed = standing[other], True
            break
        if turn.proposal is not None:
            standing[speaker] = turn.proposal
            if standing.get(other) == turn.proposal:  # both sides converged
                deal, agreed = turn.proposal, True
                break

    settlement: Allocation = (
        deal if deal is not None
        else {n: dict(game.endowments[n]) for n in game.names()}
    )
    optimal = optimal_welfare(game)
    realized = realized_welfare(game, settlement)
    return EpisodeResult(
        settlement=settlement,
        realized=realized,
        optimal=optimal,
        no_trade=no_trade_welfare(game),
        ratio=welfare_ratio(realized, optimal),
        pareto_improving=is_pareto_improving(game, settlement),
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        agreed=agreed,
        rounds=len(history),
        says=[t.say for t in history],
        speakers=[t.speaker for t in history],
    )

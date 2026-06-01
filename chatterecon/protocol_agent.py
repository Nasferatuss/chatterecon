"""M2 negotiating agent: persists across repeated rounds, λ-aware, optionally sharing protocol
memory with the other trader (arm B2★).

Design seam: the M1 negotiation loop (``run_negotiation``) drives any object exposing ``.name``
and ``.respond(history) -> Turn``. A ``ProtocolAgent`` is constructed once for the whole run with
its identity, an LLM, and an arm; each round it hands the loop a lightweight ``_BoundResponder``
bound to that round's game + shared blackboard. So the tested M1 loop is reused verbatim — M2 only
changes the *prompt* (λ pressure + shared protocol) and adds a ``memo`` channel into shared memory.

Arms (see arms.py):
- B0: λ=0,    no shared memory  — free language baseline.
- B1: λ>0,    no shared memory  — penalty, each agent compresses on its own.
- B2: λ>0,    shared memory     — penalty + a place for a convention to live (MAIN arm).
"""
from __future__ import annotations

import json

from .agents import _extract_envelope  # reuse the tolerant JSON-envelope parser
from .arms import ArmConfig
from .env import TradeGame
from .llm import LLMClient
from .negotiation import Turn
from .protocol import SharedProtocol
from .settlement import SettlementError, parse_settlement

# Envelope adds an optional "memo" the agent can write to shared protocol memory (B2 only).
_ENVELOPE_SPEC_M2 = (
    'Reply ONLY with a JSON object: '
    '{"say": "<short negotiation message>", '
    '"proposal": {"<agent>": {"<item>": <int>, ...}, ...} or null, '
    '"accept": true|false, '
    '"memo": "<optional one-line note to the shared protocol, or empty>"}. '
    '"proposal" is a FULL final allocation of the whole pool (units must be conserved). '
    'Set "accept": true to accept the other trader\'s most recent proposal.'
)


class ProtocolAgent:
    """A trader that lives for the whole repeated run. Stateless between rounds except via the
    (optional) shared blackboard — its own past is reconstructed from the per-round dialogue."""

    def __init__(self, name: str, llm: LLMClient, arm: ArmConfig):
        self.name = name
        self.llm = llm
        self.arm = arm

    def for_round(self, game: TradeGame, shared: SharedProtocol | None) -> "_BoundResponder":
        return _BoundResponder(self.name, self.llm, self.arm, game, shared)


class _BoundResponder:
    """One round's view of a ProtocolAgent: knows the game + shared memory, speaks to the loop."""

    def __init__(self, name: str, llm: LLMClient, arm: ArmConfig,
                 game: TradeGame, shared: SharedProtocol | None):
        self.name = name
        self.llm = llm
        self.arm = arm
        self.game = game
        self.shared = shared if (arm.shared_memory and shared is not None) else None
        self.me = game.agent(name)
        self.other = next(a.name for a in game.agents if a.name != name)

    def system_prompt(self) -> str:
        lam = self.arm.lambda_cost or 0.0
        cost_note = (
            f"Tokens are COSTLY: every token you GENERATE is taxed at λ={lam:g} of your payoff, so be "
            f"terse — say only what moves the deal. "
            if lam > 0 else
            ""
        )
        memory_note = ""
        if self.shared is not None:
            memory_note = (
                f"You and the other trader share a persistent PROTOCOL NOTEBOOK across many rounds. "
                f"Use it to agree on a compact shorthand that makes future rounds cheaper. "
                f"Current notebook:\n{self.shared.render()}\n"
                f"Write to it with the \"memo\" field (keep it one short line; leave empty to skip). "
            )
        return (
            f"You are trader {self.name} in a two-party barter, repeated over many rounds against "
            f"the same partner. Items and the shared pool: {dict(self.game.pool())}. Your PRIVATE "
            f"per-unit values: {self.me.values} (the other trader's values are hidden). Your "
            f"starting holdings: {dict(self.game.endowments[self.name])}. Negotiate a reallocation "
            f"of the whole pool that you find profitable; you only gain from items you value. "
            f"{cost_note}{memory_note}{_ENVELOPE_SPEC_M2}"
        )

    def user_prompt(self, history: list[Turn]) -> str:
        if not history:
            return "You speak first. Open the negotiation."
        lines = []
        for t in history:
            tag = "you" if t.speaker == self.name else self.other
            bits = [f"{tag}: {t.say}"]
            if t.proposal is not None:
                bits.append(f"(proposed {t.proposal})")
            if t.accept:
                bits.append("(accepted)")
            lines.append(" ".join(bits))
        return "Dialogue so far:\n" + "\n".join(lines) + "\n\nYour move."

    def respond(self, history: list[Turn]) -> Turn:
        res = self.llm.complete(self.system_prompt(), self.user_prompt(history))
        try:
            env = _extract_envelope(res.text)
        except (ValueError, json.JSONDecodeError):
            env = {"say": res.text, "proposal": None, "accept": False, "memo": ""}

        proposal = None
        if env.get("proposal"):
            try:
                proposal = parse_settlement(self.game, json.dumps({"allocation": env["proposal"]}))
            except SettlementError:
                proposal = None  # malformed/infeasible proposals are ignored, not crashed on

        # Shared-memory write (B2 only): a memo costs output tokens now and prompt tokens later.
        if self.shared is not None:
            self.shared.append(str(env.get("memo", "")))

        return Turn(
            speaker=self.name,
            say=str(env.get("say", "")),
            proposal=proposal,
            accept=bool(env.get("accept", False)),
            tokens_in=res.tokens_in,
            tokens_out=res.tokens_out,
        )

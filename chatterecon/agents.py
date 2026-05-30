"""M0 scripted agents (no LLM).

At M0 there is no two-sided negotiation yet: a "scripted agent" simply emits a settlement message
for the whole game. This exists only to exercise the harness end-to-end and bracket the metric:

- ``OracleAgent``  emits the welfare-optimal allocation  -> welfare ratio should be exactly 1.0.
- ``NoTradeAgent`` keeps the initial endowments          -> ratio = no-trade / optimal (<1 when a
                                                            beneficial trade exists).

M1 replaces these with real per-agent negotiation over a metered language channel, then a jointly
agreed settlement. The ``ScriptedAgent`` protocol is the seam where LLM agents will plug in.
"""
from __future__ import annotations

import json
import re
from typing import Protocol, runtime_checkable

from .env import TradeGame
from .llm import LLMClient
from .negotiation import Turn
from .oracle import optimal_allocation
from .settlement import SettlementError, parse_settlement, render_settlement


@runtime_checkable
class ScriptedAgent(Protocol):
    name: str

    def settle(self, game: TradeGame) -> str:
        """Return a settlement-channel message (see settlement.py wire format)."""
        ...


class OracleAgent:
    name = "oracle-agent"

    def settle(self, game: TradeGame) -> str:
        return render_settlement(optimal_allocation(game))


class NoTradeAgent:
    name = "no-trade-agent"

    def settle(self, game: TradeGame) -> str:
        return render_settlement({n: dict(game.endowments[n]) for n in game.names()})


# --- M1: LLM negotiating agent -------------------------------------------------------------

_ENVELOPE_SPEC = (
    'Reply ONLY with a JSON object: '
    '{"say": "<short negotiation message>", '
    '"proposal": {"<agent>": {"<item>": <int>, ...}, ...} or null, '
    '"accept": true|false}. '
    '"proposal" is a FULL final allocation of the whole pool (units must be conserved). '
    'Set "accept": true to accept the other trader\'s most recent proposal.'
)


def _extract_envelope(text: str) -> dict:
    """Best-effort parse of the JSON envelope from an LLM reply (tolerates code fences / prose)."""
    s = text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", s, re.S)
    if fence:
        s = fence.group(1)
    start, end = s.find("{"), s.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"no JSON object found in LLM reply: {text!r}")
    return json.loads(s[start:end + 1])


class LLMNegotiatingAgent:
    """One trader backed by an LLM. Sees only its OWN private valuation + public game info +
    the public dialogue (the other side's `say` and proposals). Drives the negotiation loop in
    negotiation.py via ``respond(history) -> Turn``."""

    def __init__(self, game: TradeGame, my_name: str, llm: LLMClient):
        self.game = game
        self.name = my_name
        self.llm = llm
        self.me = game.agent(my_name)
        self.other = next(a.name for a in game.agents if a.name != my_name)

    def system_prompt(self) -> str:
        return (
            f"You are trader {self.name} in a two-party barter. Items and the shared pool: "
            f"{dict(self.game.pool())}. Your PRIVATE per-unit values: {self.me.values} "
            f"(the other trader's values are hidden from you). Your starting holdings: "
            f"{dict(self.game.endowments[self.name])}. Negotiate a reallocation of the whole pool "
            f"that you find profitable; you only gain if you end up with items you value. "
            f"Keep messages short. {_ENVELOPE_SPEC}"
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
            env = {"say": res.text, "proposal": None, "accept": False}

        proposal = None
        if env.get("proposal"):
            try:
                proposal = parse_settlement(self.game, json.dumps({"allocation": env["proposal"]}))
            except SettlementError:
                proposal = None  # malformed/infeasible proposals are ignored, not crashed on

        return Turn(
            speaker=self.name,
            say=str(env.get("say", "")),
            proposal=proposal,
            accept=bool(env.get("accept", False)),
            tokens_in=res.tokens_in,
            tokens_out=res.tokens_out,
        )

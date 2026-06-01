"""M3 baseline arms — the two endpoints of the welfare-vs-cost frontier B2★ is judged against.

Both are LLM traders (same model, same fixed prompt boilerplate, so they sit on the SAME token
axis as B0/B1/B2 — a fair comparison) but constrained in how they may communicate:

- **PRICE** — *communication lower bound*. No natural language at all: the agent may emit only a
  numeric ``proposal`` (and accept/reject). Its ``say`` is forced empty, so its generation cost is
  just the structured offer. Answers "how well do they coordinate with prices only, and how cheap
  is that?"
- **A** — *cheapness upper bound at given welfare*. A hand-designed compact protocol: the message is
  a fixed tiny grammar ``"<wood>/<ore>"`` (units the speaker keeps; the rest goes to the partner),
  never prose. The settlement channel still carries the full allocation, so welfare is scored the
  same way. Answers "how cheap can a *designed* protocol be while keeping welfare?" — the bar an
  *emergent* shorthand (B2) has to approach.

Neither has a token penalty (λ N/A) or shared memory — the constraint is the protocol itself. Both
reuse the M1 ``run_negotiation`` loop verbatim via the same ``for_round`` seam as ProtocolAgent.

Channel separation is unchanged: welfare is read only from the typed settlement, never the message.
"""
from __future__ import annotations

import json

from .agents import _extract_envelope
from .arms import ArmConfig
from .env import TradeGame
from .llm import LLMClient
from .negotiation import Turn
from .protocol import SharedProtocol
from .settlement import SettlementError, parse_settlement

_ENVELOPE_PRICE = (
    'You may NOT use natural language — coordinate ONLY through numeric offers. '
    'Reply ONLY with a JSON object: '
    '{"proposal": {"<agent>": {"<item>": <int>, ...}, ...} or null, "accept": true|false}. '
    '"proposal" is a FULL final allocation of the whole pool (units conserved). '
    'Set "accept": true to accept the other trader\'s standing proposal. No prose.'
)

def _envelope_a(items: tuple[str, ...]) -> str:
    """A's hand-designed compact code, generalized to any item set: the message is the speaker's
    kept units per item, slash-separated, in a fixed item order. Cheap and unambiguous."""
    order = "/".join(items)
    return (
        'Communicate ONLY with this fixed compact protocol — never prose. '
        f'The "say" field MUST be your kept units per item, slash-separated, in EXACTLY this order: '
        f'{order} (the other trader gets the rest of the pool). '
        'Reply ONLY with a JSON object: '
        '{"say": "<n>/<n>/...", '
        '"proposal": {"<agent>": {"<item>": <int>, ...}, ...} or null, "accept": true|false}. '
        '"proposal" must encode the same split as your "say" code and be a full conserved allocation. '
        'Set "accept": true to accept the other trader\'s standing proposal.'
    )


class BaselineAgent:
    """A PRICE or A trader that lives for the whole repeated run (mirrors ProtocolAgent's seam)."""

    def __init__(self, name: str, llm: LLMClient, arm: ArmConfig):
        if arm.name not in ("PRICE", "A"):
            raise ValueError(f"BaselineAgent is for arms PRICE/A, not {arm.name!r}")
        self.name = name
        self.llm = llm
        self.arm = arm

    def for_round(self, game: TradeGame, shared: SharedProtocol | None) -> "_BaselineResponder":
        return _BaselineResponder(self.name, self.llm, self.arm, game)  # shared memory N/A


class _BaselineResponder:
    def __init__(self, name: str, llm: LLMClient, arm: ArmConfig, game: TradeGame):
        self.name = name
        self.llm = llm
        self.arm = arm
        self.game = game
        self.me = game.agent(name)
        self.other = next(a.name for a in game.agents if a.name != name)

    def system_prompt(self) -> str:
        spec = _ENVELOPE_PRICE if self.arm.name == "PRICE" else _envelope_a(self.game.items)
        return (
            f"You are trader {self.name} in a two-party barter, repeated over many rounds against "
            f"the same partner. Items and the shared pool: {dict(self.game.pool())}. Your PRIVATE "
            f"per-unit values: {self.me.values} (the other trader's values are hidden). Your "
            f"starting holdings: {dict(self.game.endowments[self.name])}. Negotiate a reallocation "
            f"of the whole pool that you find profitable; you only gain from items you value. "
            f"{spec}"
        )

    def user_prompt(self, history: list[Turn]) -> str:
        if not history:
            return "You speak first. Open the negotiation."
        lines = []
        for t in history:
            tag = "you" if t.speaker == self.name else self.other
            bits = []
            if t.say:
                bits.append(f"{tag}: {t.say}")
            else:
                bits.append(f"{tag}:")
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
            env = {"say": "", "proposal": None, "accept": False}

        proposal = None
        if env.get("proposal"):
            try:
                proposal = parse_settlement(self.game, json.dumps({"allocation": env["proposal"]}))
            except SettlementError:
                proposal = None

        # PRICE forbids language outright; A keeps the compact code from "say".
        say = "" if self.arm.name == "PRICE" else str(env.get("say", ""))
        return Turn(
            speaker=self.name,
            say=say,
            proposal=proposal,
            accept=bool(env.get("accept", False)),
            tokens_in=res.tokens_in,
            tokens_out=res.tokens_out,
        )

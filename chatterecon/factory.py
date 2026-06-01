"""Build the two traders for an arm — the one place that maps an arm onto agent classes.

B0/B1/B2 use the M2 ``ProtocolAgent`` (λ + optional shared memory); PRICE/A use the M3
``BaselineAgent`` (constrained protocol, no penalty/memory). Both expose the same
``for_round(game, shared) -> responder`` seam, so ``run_repeated`` is agnostic to which it got.
"""
from __future__ import annotations

from .arms import ArmConfig
from .baselines import BaselineAgent
from .llm import LLMClient
from .protocol_agent import ProtocolAgent


def make_pair(arm: ArmConfig, llm: LLMClient):
    cls = BaselineAgent if arm.name in ("PRICE", "A") else ProtocolAgent
    return cls("A", llm, arm), cls("B", llm, arm)

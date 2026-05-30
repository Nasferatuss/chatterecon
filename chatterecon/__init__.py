"""ChatterEcon — do LLM agents in a repeated trading game evolve cheaper shared shorthand
under a token-cost penalty? See ../DECISION_DOC.md (source) and the wiki pages
[[chatterecon]], [[bargaining-theory]], [[pareto-welfare-vs-cost]].

This package is the **M0 milestone**: a fully deterministic, *non-LLM* harness. Its only job is
to prove the plumbing is correct — that the welfare oracle and settlement parser compute the
right numbers on hand-checked cases — before any LLM agent is wired in (M1).

Oracle objective (fixed 2026-05-30): **utilitarian sum** ("biggest pie"), not Nash bargaining.
"""

from .env import Agent, TradeGame, Allocation, ItemCounts, total_welfare, is_feasible
from .oracle import optimal_allocation, optimal_welfare
from .metrics import no_trade_welfare, realized_welfare, welfare_ratio, is_pareto_improving
from .settlement import parse_settlement, render_settlement, SettlementError
from .episode import EpisodeResult, run_episode
from .llm import LLMClient, LLMResult, MockLLM, GLMClient
from .negotiation import Turn, run_negotiation
from .agents import OracleAgent, NoTradeAgent, LLMNegotiatingAgent

__all__ = [
    "Agent", "TradeGame", "Allocation", "ItemCounts", "total_welfare", "is_feasible",
    "optimal_allocation", "optimal_welfare",
    "no_trade_welfare", "realized_welfare", "welfare_ratio", "is_pareto_improving",
    "parse_settlement", "render_settlement", "SettlementError",
    "EpisodeResult", "run_episode",
    "LLMClient", "LLMResult", "MockLLM", "GLMClient",
    "Turn", "run_negotiation",
    "OracleAgent", "NoTradeAgent", "LLMNegotiatingAgent",
]

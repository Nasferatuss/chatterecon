"""ChatterEcon — do LLM agents in a repeated trading game evolve cheaper shared shorthand
under a token-cost penalty? See ../DECISION_DOC.md (source) and the wiki pages
[[chatterecon]], [[bargaining-theory]], [[pareto-welfare-vs-cost]].

This package is the **M0 milestone**: a fully deterministic, *non-LLM* harness. Its only job is
to prove the plumbing is correct — that the welfare oracle and settlement parser compute the
right numbers on hand-checked cases — before any LLM agent is wired in (M1).

Oracle objective (fixed 2026-05-30): **utilitarian sum** ("biggest pie"), not Nash bargaining.
"""

from .agents import LLMNegotiatingAgent, NoTradeAgent, OracleAgent
from .env import Agent, Allocation, ItemCounts, TradeGame, is_feasible, total_welfare
from .episode import EpisodeResult, run_episode
from .llm import GLMClient, LLMClient, LLMResult, MockLLM
from .metrics import is_pareto_improving, no_trade_welfare, realized_welfare, welfare_ratio
from .negotiation import Turn, run_negotiation
from .oracle import optimal_allocation, optimal_welfare
from .settlement import SettlementError, parse_settlement, render_settlement

__all__ = [
    "Agent",
    "Allocation",
    "EpisodeResult",
    "GLMClient",
    "ItemCounts",
    "LLMClient",
    "LLMNegotiatingAgent",
    "LLMResult",
    "MockLLM",
    "NoTradeAgent",
    "OracleAgent",
    "SettlementError",
    "TradeGame",
    "Turn",
    "is_feasible",
    "is_pareto_improving",
    "no_trade_welfare",
    "optimal_allocation",
    "optimal_welfare",
    "parse_settlement",
    "realized_welfare",
    "render_settlement",
    "run_episode",
    "run_negotiation",
    "total_welfare",
    "welfare_ratio",
]

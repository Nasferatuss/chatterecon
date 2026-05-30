# ChatterEcon

> Do LLM agents in a repeated trading game evolve a **cheaper shared shorthand** when language
> costs tokens? Research project; see `../DECISION_DOC.md` (authoritative) and the wiki pages
> `[[chatterecon]]`, `[[bargaining-theory]]`, `[[pareto-welfare-vs-cost]]`.

## Status: **M0 — non-LLM harness**

M0 contains **no LLMs**. It is the deterministic skeleton whose only job is to make the scoring
trustworthy *before* any model is wired in:

- `chatterecon/env.py` — 2-agent trading game: integer items, private **linear** utilities, a pool.
- `chatterecon/oracle.py` — deterministic welfare oracle. **Objective: utilitarian sum** ("biggest
  pie", fixed 2026-05-30 — *not* Nash bargaining). Exact closed form for linear utilities.
- `chatterecon/settlement.py` — the strict, typed **settlement channel** parser (welfare is read
  only from here, never an LLM judge).
- `chatterecon/metrics.py` — realized vs optimal welfare, the `realized/optimal` **ratio**, no-trade
  baseline, Pareto-improvement check.
- `chatterecon/agents.py` — scripted stubs (`OracleAgent`, `NoTradeAgent`) to bracket the metric.
- `chatterecon/arms.py` — the five experiment arms (PRICE/B0/B1/B2/A) as **config only** (M1+).
- `chatterecon/episode.py` — `agent -> settlement -> metrics`. Token/cost axis is 0 at M0.

### M0 gate (DECISION_DOC §14)

> The oracle optimum and welfare are computed correctly on ≥3 manual cases, and the settlement
> channel parses deterministically.

That gate **is** the test suite (`tests/test_m0.py`).

## Run

```bash
uv run pytest -q          # the M0 gate
uv run python run_m0.py   # smoke demo
```

## Deliberate M0 choices (pluggable; DECISION_DOC leaves these open — §16)

- Linear per-unit utilities (makes the oracle exact). Pluggable later.
- Settlement = a full final allocation in JSON (not a transfer list), for unambiguous conservation.
- λ token-penalty values in `arms.py` are **placeholders** pending calibration (M1–M2).

## Not yet built (next milestones)

- **M1:** real per-agent negotiation over a *metered* language channel + an LLM agent behind the
  `ScriptedAgent` seam; the token/$ cost axis turns on.
- **M2–M3:** λ grid, ≥k stochastic runs, the full (welfare, cost) Pareto plot across arms.

Experiments are intended to run on the owner's local box (i7-13700HX / 64 GB / RTX 4070). For the
in-context (Claude API) path the GPU is idle; it only matters if a local-model arm is added.

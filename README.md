# ChatterEcon

> Do LLM agents in a repeated trading game evolve a **cheaper shared shorthand** when language
> costs tokens? Research project; see `../DECISION_DOC.md` (authoritative) and the wiki pages
> `[[chatterecon]]`, `[[bargaining-theory]]`, `[[pareto-welfare-vs-cost]]`.

## Status: **M0 ✅ done · M1 code ready (needs a GLM key for a live run)**

- **M0** — deterministic non-LLM harness (below). Gate: 23 tests.
- **M1** — first LLM agents (B0 sanity arm): two GLM-backed traders negotiate over a metered
  language channel and settle **by agreement** (`negotiation.py`, `agents.LLMNegotiatingAgent`,
  `llm.py`). No token penalty / no shared memory yet (that's M2). The token/$ cost axis is now
  live. Gate: 5 tests, run **offline** with a mock LLM. Live run via `run_m1.py` once `GLM_API_KEY`
  is set.

### M0 — non-LLM harness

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
uv run --extra dev pytest -q   # M0 + M1 gate (28 tests, fully offline)
uv run python run_m0.py        # M0 smoke demo (no LLM)

# M1 live run (needs a key — never commit it):
export GLM_API_KEY=...         # optional: GLM_BASE_URL, GLM_AGENT_MODEL (default glm-4-flash)
uv run python run_m1.py
```

Agent backend: **GLM (Zhipu), cheap tier** for the traders (owner decision 2026-05-30). Any
OpenAI-compatible endpoint works via `GLM_BASE_URL`. The top-tier model is reserved for offline
emergence *analysis* (M4), not the agents. See `.env.example`.

## Deliberate M0 choices (pluggable; DECISION_DOC leaves these open — §16)

- Linear per-unit utilities (makes the oracle exact). Pluggable later.
- Settlement = a full final allocation in JSON (not a transfer list), for unambiguous conservation.
- λ token-penalty values in `arms.py` are **placeholders** pending calibration (M1–M2).

## Next milestones

- **M2:** repeated rounds + shared protocol memory + token penalty λ (arm B2★). λ sweep; this is
  where emergent shorthand should appear. Tests H1 (length falls) and H2 (B2 dominates).
- **M3:** baselines A and PRICE → the full (welfare, cost) Pareto plot across all arms,
  ≥k=10 stochastic runs with CIs.

Experiments are intended to run on the owner's local box (i7-13700HX / 64 GB / RTX 4070). For the
in-context (Claude API) path the GPU is idle; it only matters if a local-model arm is added.

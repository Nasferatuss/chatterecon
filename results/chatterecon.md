---
type: project
tags: [project, active, chatterecon, emergent-communication, research]
sources: [decision-doc]
updated: 2026-05-30
status: M0 built (non-LLM harness, gate green) — pre-first-LLM-run
---

# ChatterEcon — Emergent Trade Shorthand (ACTIVE PROJECT)

The owner's active research project. **Research-first**, product later. Source: [[decision-doc]]
(living — re-ingest on change). Methodology inherited from the Growing Neural Cellular Automata
project: Decision Doc → Pre-Experiment Gate → gotchas catalog → reproducible manifest.

## Implementation status

> [!success] M0 built — 2026-05-30. Deterministic non-LLM harness lives at `chatterecon/` (git repo,
> sibling to this wiki). Trading-game env (2 agents, linear utilities) · utilitarian welfare oracle
> ("biggest pie", exact) · strict typed settlement parser · realized/optimal metric · scripted agents
> · arms as config. **M0 gate green: 23 tests pass** (oracle/welfare on 3 hand-checked cases +
> deterministic settlement parse/reject). Smoke run: oracle-agent ratio 1.000, no-trade 0.643.
> Oracle objective fixed to **utilitarian sum** (resolves the §5-vs-§6 ambiguity). Next: **M1**
> (first LLM agent behind the `ScriptedAgent` seam; the token-cost axis turns on). Intended run box:
> the owner's MSI laptop (API path → GPU idle).

## Research questions

- **Q1 (main):** in a repeated trading game with (a) shared persistent protocol memory and (b) a
  per-token communication penalty, will LLM agents evolve a **shared shorthand** that lowers
  negotiation token-cost while preserving coordination quality?
- **Q2:** where is the welfare-vs-tokens [[pareto-welfare-vs-cost|Pareto frontier]] per regime, and
  does emergent shorthand dominate free-form NL?
- **Q3:** how *transferable* is the shorthand (new partner, perturbed env)?
- **Q4:** the price of compression — is there a free lunch, or does compression always cost welfare?

## Hypotheses (falsifiable)

- **H1** message length falls with rounds under λ>0 (compression emerges).
- **H2** B2 (shared memory) reaches lower token-cost at equal welfare than B1 and B0.
- **H3** the emergent code is **shared** (vocab overlap ≫ chance), not private noise.
- **H4** shorthand keeps its advantage on transfer to E′, rather than decaying to B0.
- *Negative results are publishable* (honest "decision theater" writeup). See
  [[reproducibility-and-calibration]].

## Approach (B): in-context emergent shorthand

Weights untouched. Emergence via: repeated game (persistent state) + shared append-only
[[agent-memory|protocol memory]] + compression pressure (payoff = realized utility − λ·tokens) +
**channel separation**: metered free/shorthand *negotiation* channel vs strict machine-readable
*settlement* channel. Grounded in [[bargaining-theory]]; concept: [[emergent-communication]].

## Arms

| Arm | Negotiation channel | λ | Shared memory | Role |
|-----|--------------------|---|---------------|------|
| PRICE | prices/offers only | — | — | lower bound on communication |
| B0 | free-form NL | 0 | no | control: expensive, welfare ceiling? |
| B1 | free-form NL | >0 | no | do they compress individually? |
| **B2★** | NL + shorthand | >0 | **yes** | main: emergent shared code |
| A | hand-designed compact protocol | — | fixed | "cheapness" upper bound at given welfare |

## Metric

North Star = [[pareto-welfare-vs-cost]]. Welfare ratio = realized/optimal (deterministic LP oracle).
Also: tokens & $/episode, rounds-to-agreement, message-length-by-round, compression ratio, reuse
rate, shared-code adoption (vocab overlap vs random), transfer Δwelfare/Δtokens, variance over ≥k runs.

## Phases (experiment-first)

- **M0** ✅ *(done 2026-05-30)* — non-LLM harness (env + oracle-optimum + settlement + welfare);
  validated on 3 manual cases. *Gate passed before spending tokens.* Repo: `chatterecon/`.
- **M1** — single round, LLM, free-form (B0) sanity: do LLM agents reach decent welfare?
- **M2** — repeated rounds + shared memory + λ (B2). Core. λ sweep. Tests H1/H2.
- **M3** — baselines A and PRICE → full Pareto frontier.
- **M4** — emergence analysis (length/adoption by round, H3) + held-out transfer (H4).
- **M5** — writeup / Habr: where it works, where it's theater.

## Scope guards

**Not in v0:** weight training/finetune · graph topology · >5 agents · rich economy
(production/chains/money) · own social network · real-time · "forecast" promises · own agent
framework · LLM-as-judge for welfare. **Stack:** Python · async LLM calls · cheap fast model for
agents + 1 reasoning model for analysis only · pydantic settlement · LP oracle (scipy/pulp/networkx)
· file-based run-store · matplotlib · custom sim engine (yes) / own framework (no); [[langgraph]] as
optional execution substrate.

## Key gotchas (full list in [[decision-doc]] §10)

No pressure → no compression (λ mandatory; verify length does NOT fall at λ=0) · degenerate/ambiguous
code (Pareto frame catches it) · no LLM judge for welfare · pin seeds/temperature + report variance ·
context bloat must be summarized/logged separately · don't mix channels when metering cost · no
private-info leakage into prompts · hard per-run **budget cap** (1Yes lesson). See
[[reproducibility-and-calibration]].

## Deferred decisions (§16)

Exact private-utility form · specific agent models (price/access at M1) · λ grid & round count
(calibrate M1–M2) · graph topology & N>2 (after the 2-agent loop works) · research↔product fork
(deliberately postponed until a calibrated engine exists).

## Relation to the surveys

The surveys ([[survey-mirofish]], [[survey-overview]]) supply the market map and the engineering
discipline; this project spends that discipline on a tighter, more scientific question than the
[[product-ideas]] (it deliberately did **not** pick Audience Reaction Lab).

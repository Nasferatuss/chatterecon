---
type: project
tags: [project, closed, chatterecon, emergent-communication, research]
sources: [decision-doc]
updated: 2026-06-04
status: CLOSED 2026-06-04 (M0–M4 done; M5 writeup not pursued). On 7B PRICE dominates ("theater"); on STRONG models (Sonnet + DeepSeek-V3, two labs) B2★ emergent shorthand Pareto-dominates (welfare 1.000±0, cheapest), BEATS hand-designed A, and shared memory is the active ingredient. M4: the shorthand TRANSFERS to held-out games (frozen protocol → welfare 1.000 at ~half the cost; H4 ✅✅), H3 inconclusive on the vocab metric. Capability is the hinge; story complete & two-sided. Wound down by owner decision; a spin-off affect-probe lead is shelved (see emotion-affect-finding in auto-memory). See [[chatterecon-m3-results]], [[chatterecon-m4-results]]
---

# ChatterEcon — Emergent Trade Shorthand (CLOSED 2026-06-04)

The owner's active research project. **Research-first**, product later. Source: [[decision-doc]]
(living — re-ingest on change). Methodology inherited from the Growing Neural Cellular Automata
project: Decision Doc → Pre-Experiment Gate → gotchas catalog → reproducible manifest.

## Implementation status

> [!success] M0 built — 2026-05-30. Deterministic non-LLM harness lives at `chatterecon/` (git repo,
> sibling to this wiki). Trading-game env (2 agents, linear utilities) · utilitarian welfare oracle
> ("biggest pie", exact) · strict typed settlement parser · realized/optimal metric · scripted agents
> · arms as config. **M0 gate green: 23 tests pass** (oracle/welfare on 3 hand-checked cases +
> deterministic settlement parse/reject). Smoke run: oracle-agent ratio 1.000, no-trade 0.643.
> Oracle objective fixed to **utilitarian sum** (resolves the §5-vs-§6 ambiguity).

> [!success] M1 built — 2026-05-30. Two **GLM-backed** LLM traders negotiate over a metered
> free-form channel and settle **by agreement** (owner's stop-rule choice); token cost axis is now
> live. Arm B0 (no λ, no shared memory). Provider-agnostic OpenAI-compatible client, key via env
> (`GLM_API_KEY`) — agents on cheap GLM (`glm-4-flash`), top model reserved for offline analysis.
> **Gate green: 28 tests** (M0 23 + M1 5), M1 runs fully offline on a mock LLM; live run via
> `run_m1.py`. First live run (`glm-4.5-flash` via z.ai) hit the **optimum** (ratio 1.000).

> [!success] M2 built — 2026-05-30. **Repeated rounds + shared protocol memory + λ token penalty**
> (arms B0/B1/B2★) — the regime where emergent shorthand should appear. The *same pair* of agents
> plays a sequence of varied complementary games (`scenarios.py`); a `SharedProtocol` blackboard
> (`protocol.py`) persists across rounds for B2 and is injected into prompts (so a bloated protocol
> shows up as higher `tokens_in`); λ is communicated in-prompt **and** recorded as
> `net_payoff = realized − λ·tokens`. The tested M1 negotiation loop is **reused verbatim**: a
> persistent `ProtocolAgent` hands each round a bound responder. Metrics: per-round welfare/tokens
> + `length_trend()` (H1) and arm-vs-arm welfare/cost (H2). **Gate green: 37 tests** (M0 23 + M1 5 +
> M2 9), all offline. Live driver `run_m2.py --arm {B0,B1,B2} --rounds N`.

> [!success] Local backend wired — 2026-05-30. `llm.py` refactored to a shared OpenAI-compatible
> core with two backends behind the same `LLMClient` seam: **`GLMClient`** (cloud, on the Mac) and
> **`OllamaClient`** (local model on the owner's RTX 4070 / MSI / WSL2 — no key, no rate limit, no
> cost). Pick with `run_m2.py --backend {glm,local}`; factory `client_from_env`. Default local model
> `qwen2.5:7b-instruct` (fits 8 GB VRAM). Beginner setup guide: `chatterecon/LOCAL_SETUP.md`.
> **41 tests** (+4 backend). This unblocks **k-run variance + λ-grid sweeps** (H1/H2) that the free
> GLM tier 429'd.

> [!success] M3 frontier run — 2026-06-01. Full 5-arm Pareto frontier (local 7B, 3 seeds × 20
> rounds): **[[chatterecon-m3-results]]**. **Result 1 — predicted ordering confirmed:** at equal
> welfare (~0.64, CIs overlap), output cost is monotone **PRICE (194) < A (253) < B2★ (309) < B1
> (372) ≈ B0 (380)** — the emergent shorthand B2 sits between the designed protocol A and free
> language B0, recovering ~56% of the free→designed gap with no design. **Result 2 — first honest
> "theater" verdict:** PRICE dominates the whole frontier (cheapest + best welfare + 88% agreement),
> so on this easy 2-item game *not talking beats talking* — language is a ~115-out-token premium with
> no welfare gain.

> [!warning] (A) harder scenarios REFUTED the fix — 2026-06-01. Ran the frontier on the new 6-item
> **bundle** family ([[chatterecon-m3-results]]): the gap *widened*. PRICE holds welfare 0.57 / 90%
> agreement while every language arm collapses to ~0.18–0.28 welfare and 7–33% agreement (and PRICE is
> still cheapest). Sharper finding: **structured offers scale with deal complexity; 7B language
> negotiation does not** — compression still happens (B2 say-len 38→15) but is decoupled from welfare.
> Open confound: 7B weakness vs language genuinely unneeded. Next: re-run on a stronger model (GLM,
> which hit 1.000 at M1) to disambiguate, then scenarios that *require* communication (plan B).

> [!success] Plan C — confound RESOLVED, verdict flips — 2026-06-02. Re-ran the reduced bundle frontier
> (PRICE/B0/B2★, 8 rounds × 2 seeds) on a strong model — **`claude-sonnet-4-6`** via a new
> OpenAI-compatible `anthropic` backend (`llm.py`; GLM paid top-up never landed, so we switched
> providers; ≈ $3). On the *same* 6-item bundle the result **inverts**: **B2★ emergent shorthand
> Pareto-dominates** — welfare **1.000**, agreement 100%, **and cheapest** (out-tok 170 vs PRICE 516 /
> B0 627; total 1333). Dominance holds **per-seed**, not a wide-CI artifact. So the 7B collapse was
> **model weakness, not "language unneeded"**: a capable negotiator runs a coherent 6-item NL haggle,
> hits the optimum, and under λ compresses it into a cheap shorthand (say-len ~40→~10). **H1 + H2 both
> confirmed**, compression now *coupled* to welfare. The "theater" verdict lifts for capable models →
> first clean positive. Caveat: n=2 seeds, B1/A not run. See [[chatterecon-m3-results]]. Next: dense
> confirm run (full 5 arms, ≥3 seeds on Sonnet) before M5.

> [!success] Confirm run — REPLICATED on a 2nd lab, mechanism decomposed — 2026-06-02. Full 5-arm
> frontier (3 seeds × 20 rounds) on **`deepseek-chat` (DeepSeek-V3)** via a new generic `openai`
> backend (`OpenAICompatClient`). Cost **$0.08** (prompt caching). **B2★ Pareto-dominates every axis**
> (welfare **1.000 ± 0**, out-tok **164** cheapest, total 1149, agree 100%) — matches Sonnet (1.000/170)
> → flip is **not single-model**. Two new results from the full arm set: (1) **emergence BEATS design** —
> A (hand-coded) is the *worst* arm (welfare 0.680, agree 83%); rigid code can't adapt, B2★ ≫ A.
> (2) **Memory is the active ingredient** — B1 (penalty, no mem) compresses (out 326) but welfare dips
> to 0.842; B2 (penalty + shared memory) compresses *more* (164) AND hits optimum (1.000). So shared
> memory converts the λ penalty from welfare-harming into welfare-preserving. **Two-sided story now
> publishable.** See [[chatterecon-m3-results]]. Next: M4 (emergence/transfer H3/H4), M5 (writeup).

> [!success] M4 — emergence + transfer; the shorthand TRANSFERS — 2026-06-02. DeepSeek-V3, bundle,
> train 12 + eval 8 rounds × 3 seeds. New harness: `emergence.py` (vocab overlap / adoption) +
> `run_m4.py` (speaker-attributed messages; freezable/injectable SharedProtocol). **H1 ✅** (B2 say-len
> falls 58→~45 while welfare stays 1.000; B0 verbose). **H4 ✅✅ (headline):** train B2 on E, freeze the
> blackboard, evaluate on held-out E′ (new quantities) → **B2-frozen welfare 1.000, out-tok 195** vs
> cold-B2 (re-derives) 0.927/369 and B0 0.885/329. The transferred protocol hits full welfare at ~half
> the cost of re-deriving it, consistent across 3 seeds → the emergent code is a **reusable protocol,
> not per-game noise**, and the advantage doesn't decay to B0. **H3 ⚠️ inconclusive on the metric:**
> trader message-vocab overlap is ≈ chance (within 0.294 ≈ cross 0.272; B0 similar) because the 6
> item names are universal domain vocab → high chance floor, and the code lives in the *blackboard*
> (notes converge: "A:W,G,S; B:O,C,S" / "Full swap confirmed", adoption 37%), not in divergent speech.
> Shared code is evident qualitatively; the vocabulary metric needs a domain-word control (→ lint).
> See [[chatterecon-m4-results]]. Next: M5 writeup.

> [!success] Cost-model fix + M3 harness — 2026-06-01. Acting on the M2 finding that total tokens
> are boilerplate-dominated: (1) **λ now taxes `tokens_out` only** (generation — what the agent
> controls and a shorthand reduces), so `net_payoff` is meaningful again; (2) **`SharedProtocol`
> de-duplicates notes** (a convention reaffirmed costs prompt tokens once, not every round — early
> runs paid 6× for the same `1W-2O`). (3) **M3 baselines built** (`baselines.py`): **PRICE**
> (offers only, no language — communication lower bound) and **A** (hand-designed compact code
> `<wood>/<ore>` — cheapness ceiling at given welfare), both LLM agents on the same token axis as
> B0/B1/B2 via the shared `for_round` seam. Arm→agent map in `factory.py`; full-frontier driver
> `run_m3.py` (all 5 arms × k seeds → welfare-vs-`tokens_out` table with CIs). **Gate: 47 tests**
> (+5 M3, +dedup), all offline. Next: run the frontier sweep locally → place B2★ between PRICE and A.

> [!success] M2 measured (local, 7B) — 2026-05-31 → 2026-06-01. First sweep + λ-grid + **multi-seed
> CIs** (λ=0.02, seeds 0–4) on the RTX 4070. Full results + tables: **[[chatterecon-m2-results]]**.
> Verdicts (5-seed, mean ± 95% CI): **H1 ✅** — message length B0 ~63 → B1 ~32 → B2 ~16 chars (penalty
> halves it, memory halves it again; only B2 keeps shrinking — a code converging). **H2 ⚠️
> axis-dependent (the key result)** — at equal welfare (all ~0.63), B2 is cheapest on **output tokens**
> (298 vs 381/368 → ~22% cheaper to *talk*), but NOT on **total** (the shared blackboard adds ~500
> input tok/round): **shared memory shifts cost output→input rather than net-reducing it.** **Cleanest
> effect:** penalty breaks cooperation (B1 agreement 33%), shared memory heals it (B2 57% ≈ B0 55%).
> Compression is ~free on welfare (Q4). Caveats: 7B ceiling ~0.63; `net_payoff` wrongly penalizes total
> (boilerplate-dominated). Next: fix cost model (λ on `tokens_out`), trim protocol overhead, then M3.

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
- **M1** ✅ *(built 2026-05-30)* — LLM, free-form (B0): do agents reach decent welfare? GLM backend,
  agreement-based stop, token metering live. Offline-tested; needs a GLM key for a live run.
- **M2** ✅ *(built 2026-05-30; measured 2026-06-01)* — repeated rounds + shared memory + λ
  (B0/B1/B2). Sweep + λ-grid + 5-seed CIs done → [[chatterecon-m2-results]]: **H1 ✅**; **H2
  axis-dependent** (B2 cheaper on output tokens, not total — memory shifts cost output→input);
  penalty breaks cooperation, memory heals it. Pending refinement: λ on `tokens_out`, trim protocol.
- **M3** ✅ *(built + run 2026-06-01)* — baselines **PRICE** and **A** (`baselines.py`); full-frontier
  driver `run_m3.py`. Live frontier → [[chatterecon-m3-results]]: predicted cost ordering confirmed
  (PRICE < A < B2★ < B1 ≈ B0 at equal welfare; B2 recovers ~56% of free→designed gap), **but PRICE
  dominates → first honest "theater" verdict** (language doesn't pay on this easy task). 47 tests.
- **M4** ✅ *(done 2026-06-02, DeepSeek-V3)* — emergence + transfer. H1 ✅, **H4 ✅✅** (frozen protocol
  transfers to held-out E′: welfare 1.000 at ~half the cost of cold re-derivation), H3 ⚠️ inconclusive
  on the message-vocab metric (domain vocab universal; code lives in the blackboard). See
  [[chatterecon-m4-results]].
- **M5** — writeup / Habr: where it works, where it's theater. Lead with the two-sided M3 result
  (weak→theater, strong→shorthand dominates, two labs) + M4 transfer; report H3 as a measurement caveat.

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

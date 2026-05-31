---
type: project
tags: [project, chatterecon, results, emergent-communication, experiment]
sources: [decision-doc]
updated: 2026-05-31
status: first local-backend M2 sweep (qwen2.5:7b, 30 rounds/arm, seed 0) — H1 supported, H2 confounded
---

# ChatterEcon — M2 first sweep results (local 7B)

First real [[chatterecon|M2]] data, run on the local Ollama backend (RTX 4070, no rate limit).
Three arms, **30 rounds each, single seed (0)**, model `qwen2.5:7b-instruct`, λ=0.05 for B1/B2.
This is **one seed of a weak model** — directional, not statistical. See caveats.

## Headline table

| Arm | λ | shared mem | mean welfare ratio | mean tokens | agreement | say-len trend | notebook |
|-----|---|-----------|--------------------|-------------|-----------|---------------|----------|
| **B0** | 0 | no | **0.630** | **2256** | 60% | 65 → 65 (Δ0) | — |
| **B1** | 0.05 | no | 0.574 | 2715 | **13%** | 43 → 30 (Δ−13) | — |
| **B2★** | 0.05 | yes | 0.612 | 2637 | 57% | 25 → 18 (Δ−8) | 8 notes |

Absolute message length collapses with the penalty: B0 ~65 chars → B1 ~30 → **B2 ~18**.

## H1 — message length falls under λ>0 → ✅ supported (clean)

- **B0 (λ=0) is flat: 65 → 65, Δ0.** This is exactly the control behaviour the decision doc demands
  ("no pressure → no compression; verify length does NOT fall at λ=0", §10 gotcha). The control holds.
- Turning λ on roughly halves-and-then-some the absolute message length (65 → 30 → 18) **and** trends
  downward within a run (B1 43→30, B2 25→18). Compression is caused by the penalty, not drift.

## H2 — B2 cheaper at equal welfare than B1/B0 → ⚠️ NOT supported as stated, but confounded

- Strictly, **B0 is both cheapest (2256 tok) and highest-welfare (0.630)** — B2 (2637) does not beat it,
  so the literal H2 claim fails this run.
- **Key confound: token cost here is driven by *agreement rate*, not verbosity.** B1's messages are
  terse, yet B1 is the *most expensive* arm — because λ=0.05 cratered its agreement to **13%**, so
  almost every round ran to the message cap (lots of short turns ≫ few long turns). Cost ≈ how long
  they keep talking, which ≈ whether they close.
- **The honest B2★ signal is B2 vs B1** (the matched pair: same λ, only shared memory differs): shared
  memory **rescued agreement 13% → 57%**, raised welfare (0.574 → 0.612), and lowered tokens
  (2715 → 2637). B2 dominates B1 on all three axes. Shared memory helped coordination under a penalty
  that otherwise broke cooperation.
- **Tokens per *closed* deal** (tokens ÷ agreement): B0 ≈ 3.8k · **B2 ≈ 4.6k** · B1 ≈ 21k. By the
  metric that conditions on success, B2 is a clear second and an order of magnitude better than B1.

## Emergent shorthand — qualitatively present

The B2 shared blackboard filled with **compact deal templates** the agents wrote and reused:
`1W-2O`, `3W-1O`, `W-0, O-3; W-1, O-2`. This is the emergent-communication phenomenon the project
hunts for ([[emergent-communication]]) — agents inventing a private compact code for recurring deals.

## Caveats (don't over-claim)

1. **λ=0.05 is too aggressive for 7B** — it suppresses cooperation (B1 agreement 13%). The λ grid
   (0.005 / 0.01 / 0.02) needs to find the "presses but doesn't break" regime. `run_m2.py --lambda` now
   overrides λ for this calibration.
2. **The 7B model is weak**: welfare ceiling only ~0.63 even unconstrained (B0); GLM hit 1.000 at M1.
   Per-round variance is huge (ratio 0.28–1.00).
3. **Single seed, no CIs.** H2 needs k seeds + non-overlapping 95% CI / Mann–Whitney (per the M2 plan)
   before any claim. This run is a directional smoke test of the full pipeline, which now works.

## Next

- λ-grid on B1/B2 (`--lambda 0.005/0.01/0.02`) to recover a cooperating regime.
- Multi-seed runs (`--seed 0..k`) for variance/CIs on H2.
- Consider a stronger local model or report **tokens-per-agreed-deal** as the cost axis so agreement
  rate stops confounding the frontier.
- Then [[chatterecon|M3]]: baselines A and PRICE → full [[pareto-welfare-vs-cost|Pareto frontier]].

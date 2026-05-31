---
type: project
tags: [project, chatterecon, results, emergent-communication, experiment]
sources: [decision-doc]
updated: 2026-05-31
status: local M2 sweep + λ-grid (qwen2.5:7b, seed 0) — H1 supported, B2 cooperation robust to λ, cost-axis fix; multi-seed CIs next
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

## λ-grid on B2 (2026-05-31, 30 rounds/λ, seed 0, qwen2.5:7b)

Swept the **main arm B2** across λ to find a "presses but doesn't break" regime. With the λ=0 (B0)
and λ=0.05 points from the first sweep, B2 across the full grid:

| λ | mean ratio | mean tokens | agreement | say-len trend | emergent code (notebook) |
|---|-----------|-------------|-----------|---------------|--------------------------|
| 0 (=B0) | 0.630 | 2256 | 60% | 65 → 65 | — |
| 0.005 | 0.638 | 2721 | **67%** | 24 → 22 | `[2w, 1o] -> simplified trading` |
| 0.01 | 0.578 | 2973 | 60% | 22 → 17 | `1W_for_2O_shorthand` |
| 0.02 | **0.663** | 2595 | 63% | 16 → 12 | `W2O4`, `ShrEqEx`, `Balancing trades.` |
| 0.05 | 0.612 | 2637 | 57% | 25 → 18 | `1W-2O`, `3W-1O` |

### What the grid changes vs the first read

1. **Correction — shared memory makes cooperation robust to λ.** B2 agreement holds **57–67% across the
   whole grid** (λ 0.005→0.05). The agreement *collapse* I attributed to "λ too harsh" was the **B1**
   arm (no memory, 13%), **not** B2. So the matched comparison sharpens: under the same penalty that
   broke the memoryless arm, the shared blackboard kept B2 cooperating. This is the **cleanest pro-B2★
   result so far** — memory buys robustness to compression pressure.
2. **Compression is monotone in λ and the code gets more cryptic.** Absolute message length: ~65 (λ=0)
   → ~22 (0.005) → ~17 (0.01) → ~12 (0.02). The shorthand co-evolves: semi-natural `[2w,1o]->simplified
   trading` at low λ → token-like `1W_for_2O` → genuinely cryptic `W2O4` / `ShrEqEx` at λ=0.02
   (single-digit-char messages appear). Strong, legible H1.
3. **Welfare is ~flat (~0.6) regardless of λ.** Messages compressed >3× with no visible welfare loss →
   in this regime compression looks roughly **free** (bears on Q4 "price of compression"). But the
   per-run noise is large and these are single seeds — *do not* rank λ by the 0.578–0.663 welfare spread;
   it's within noise.
4. **Methodological catch (important): total-token cost is a bad axis here.** Total tokens stay
   ~2600–3000 *regardless of λ* because they're dominated by the **fixed prompt boilerplate** (JSON
   spec + game description), which swamps the negotiation messages λ actually compresses. → Harness now
   reports `tokens_in` (boilerplate) vs **`tokens_out`** (generation — what λ penalizes and compression
   reduces) separately; **use `tokens_out` (or say-length / tokens-per-agreed-deal), not total, for H2.**

### Chosen operating point

**λ = 0.02** for the next phase: strongest compression with healthy agreement (63%) and (noisily) the
best welfare in the grid, and the most genuinely-compressed emergent code. (Band 0.01–0.02 is fine.)

## Next

> [!info] In flight (2026-05-31, overnight) — multi-seed run launched on the MSI: λ=0.02, seeds 0–4,
> arms B0 (λ=0 control) / B1 / B2, 30 rounds each (15 runs). Full output → `/tmp/m2_*.txt`; owner will
> paste the 15 `arm=` summary lines next session for the CI / H1 / H2 analysis below.

- **Multi-seed at λ=0.02** (`--seed 0..4`) across B0/B1/B2 → variance + non-overlapping 95% CI /
  Mann–Whitney, the real statistical H1/H2 (now reading `tokens_out`, not total, as cost).
- Possibly a stronger local model (welfare ceiling is only ~0.63 on 7B) to lift the signal above noise.
- Then [[chatterecon|M3]]: baselines A and PRICE → full [[pareto-welfare-vs-cost|Pareto frontier]].

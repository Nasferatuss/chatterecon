---
type: project
tags: [project, chatterecon, results, emergent-communication, experiment]
sources: [decision-doc]
updated: 2026-05-31
status: M2 multi-seed done (qwen2.5:7b, λ=0.02, seeds 0–4) — H1 ✅, H2 axis-dependent (B2 cheaper on output, not total), penalty-breaks/memory-heals cooperation; cost-model fix + M3 next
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

## Multi-seed results (2026-06-01, λ=0.02, seeds 0–4, 30 rounds each, qwen2.5:7b)

The real statistical pass: 5 seeds per arm, mean ± rough 95% CI (t, 4 df). B0 is the λ=0 control;
B1/B2 at λ=0.02. Same games per seed across arms (paired).

| metric | B0 (λ=0 control) | B1 (λ=0.02, no mem) | B2★ (λ=0.02, shared mem) |
|--------|------------------|---------------------|--------------------------|
| welfare ratio | 0.628 ± 0.058 | 0.618 ± 0.019 | 0.637 ± 0.063 |
| **out tokens** (what λ presses) | 381 ± 28 | 368 ± 13 | **298 ± 42** |
| in tokens (boilerplate + notebook) | 1844 ± 164 | 2200 ± 66 | 2341 ± 349 |
| total tokens | 2225 ± 191 | 2568 ± 77 | 2553 ± 288 |
| agreement | 55% ± 11 | **33% ± 5** | 57% ± 18 |
| message length (absolute) | ~63, flat | ~32, flat | **~16, falling** |

### H1 — compression under penalty → ✅ confirmed, robust across 5 seeds

Message length: **B0 ~63 → B1 ~32 → B2 ~16 chars.** The penalty alone halves it; shared memory halves
it again. Refinement: **B1 is uniformly terser but does NOT trend down** (no shared substrate for a code
to converge on), whereas **B2 is shortest AND keeps shrinking within a run** (single-digit chars in some
seeds). So the *learning of a code* is the shared-memory effect, not the penalty's.

### H2 — B2 cheaper at equal welfare → ⚠️ axis-dependent (the key finding)

- **Welfare is equal across all three arms** (0.62–0.64, CIs fully overlap) → the "at equal welfare"
  precondition genuinely holds.
- **On generation cost (out tokens) B2 is cheapest: 298 vs 381 (B0) / 368 (B1)** — CIs barely/don't
  overlap. So on the axis λ actually targets, **B2 is ~22% cheaper to *talk* at equal welfare → H2 holds.**
- **On total tokens B2 is NOT cheaper** (2553 ≈ B1 2568 > B0 2225): the shared blackboard adds **~500
  input tokens every round**. **The shared protocol shifts cost from output to input, it doesn't net-reduce
  tokens.** Even price-weighted (output ~3–4× input), B2's ~83-token output saving (×4 ≈ 330) doesn't
  offset its ~500-token input overhead → B2 ≈ break-even-to-slightly-worse on $ in this toy regime.

### Bonus — cleanest cross-seed effect: penalty breaks cooperation, memory heals it

Agreement: **B1 33% vs B0 55% and B2 57%.** B1 is consistently lowest on every seed (27–37%), non-
overlapping with B0/B2. The token penalty alone makes agents stingy and they fail to close deals; the
shared blackboard restores agreement to baseline. This is the most statistically solid separation in M2.

### Welfare unaffected by compression (Q4)

Message length fell ~4× (B0→B2) with no welfare drop (ratio flat ~0.63 across arms) → in this regime
compression is **~free on quality**.

### Honest thesis read (for [[chatterecon|M5]])

Emergent shorthand is real and robust (H1) and makes agents cheaper to *talk* without hurting welfare
(H2 on output) — but the shared memory that carries the code costs tokens to inject every round, which
cancels the net token saving. **The code compresses communication; whether that's a *net* win depends on
the cost model and on making the protocol cheap to carry.** Exactly the "where it works / where it's
theater" result the project is after.

### Metric flags exposed (fix before M3 frontier)

1. `net_payoff` penalizes **total** tokens — dominated by the ~1800-token fixed prompt boilerplate the
   agents can't control → net is hugely negative and uninformative. **λ should penalize out/message
   tokens** (what agents control and what the shorthand reduces).
2. The shared-protocol carrying cost should be charged honestly but also **minimized** (only inject notes
   that get reused, or summarize) so B2's communication win isn't auto-erased by its memory overhead.

## Next

- ✅ **Cost model fixed (2026-06-01):** λ now taxes `tokens_out` only — `net_payoff = realized −
  λ·tokens_out` (see `repeated.py`); the boilerplate `tokens_in` no longer drowns the signal.
- ✅ **Protocol carrying cost trimmed (2026-06-01):** `SharedProtocol` de-duplicates notes — a
  reaffirmed convention is stored once, not re-injected every round.
- 🔨 **M3 harness built:** PRICE (offers only) + A (designed compact code) baselines (`baselines.py`),
  full-frontier driver `run_m3.py`. **Pending the live sweep** → place B2★ between PRICE (comm. lower
  bound) and A (designed-cheap ceiling) on the welfare-vs-`tokens_out` plane.
- Possibly a stronger local model — the 7B welfare ceiling (~0.63) caps the signal.

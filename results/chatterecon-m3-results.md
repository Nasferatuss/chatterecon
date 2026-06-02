---
type: project
tags: [project, chatterecon, results, pareto, emergent-communication, experiment]
sources: [decision-doc]
updated: 2026-06-02
status: Plan C + confirm run DONE. Strong model flips the bundle verdict and it REPLICATES across two labs (claude-sonnet-4-6 + deepseek-chat): B2★ emergent shorthand Pareto-DOMINATES every axis (welfare 1.000±0, cheapest). Full 5 arms show emergence BEATS hand-designed A, and shared memory is the active ingredient (B1→B2 jump). 7B collapse was model weakness. Two-sided story publishable. Next: M4 (emergence/transfer), M5 (writeup)
---

# ChatterEcon — M3 results: the full welfare-vs-cost frontier

First full [[pareto-welfare-vs-cost|Pareto frontier]] across all five arms, local backend (RTX 4070,
`qwen2.5:7b`), **5 arms × 3 seeds × 20 rounds**, λ=0.02 for B1/B2. Cost axis = **`tokens_out`** (the
generation cost λ presses and a shorthand reduces; total is boilerplate-dominated — see
[[chatterecon-m2-results]]). Mean ± rough 95% CI over seeds.

| arm | welfare ratio | **out-tok (cost)** | total-tok | agreement | message len |
|-----|---------------|--------------------|-----------|-----------|-------------|
| **PRICE** (no language) | 0.670 ± 0.099 | **194 ± 21** | 1395 | 88% | 0 (none) |
| **A** (designed compact code) | 0.641 ± 0.132 | 253 ± 26 | 1870 | 67% | ~3 |
| **B2★** (emergent shorthand) | 0.634 ± 0.135 | 309 ± 47 | 2686 | 58% | ~16, falling |
| **B1** (penalty, no memory) | 0.589 ± 0.040 | 372 ± 79 | 2573 | 30% | ~32, flat |
| **B0** (free language) | 0.618 ± 0.119 | 380 ± 152 | 2226 | 65% | ~60, flat |

## Result 1 — the cost ordering is exactly as predicted

Welfare is statistically equal across all arms (~0.64, CIs all overlap). At that equal welfare, the
generation-cost ladder is monotone in the predicted order:

> **PRICE (194) < A (253) < B2★ (309) < B1 (372) ≈ B0 (380)**

- **PRICE** cheapest — pure numeric offers, the communication lower bound. ✓
- **A** next — a hand-designed compact code, cheap by design. ✓
- **B2★ lands squarely between A and B0/B1** — the *emergent* shorthand is cheaper than free language
  (B0) and than penalty-without-memory (B1), and approaches the *designed* protocol (A). It **recovers
  ~56% of the free-language→designed gap** ((380−309)/(380−253)) with **no design**. The B2 < B1 < B0
  output ordering matches the M2 5-seed run (298 < 368 < 381) → robust. Within the language arms, the
  mechanism works: H1 (B2 say-len falls 27→11) and H2-on-output both hold.

## Result 2 — but PRICE dominates the whole frontier → first honest "theater" verdict

**PRICE is cheapest on output AND highest-welfare AND highest-agreement (88%).** It strictly dominates
every other arm. On this simple complementary 2-item game, **just sending numeric offers beats talking.**
Any language — including the emergent shorthand — is a ~115-output-token *premium* over PRICE with no
welfare gain. So the answer to "does emergent shorthand dominate free-form NL?" ([[chatterecon|Q2]]) is:
it beats free NL, but **the whole language family is dominated by not-talking for a task this easy.**
This is the project's first scientifically-honest **"where it's theater"** finding (see
[[reproducibility-and-calibration]]): the task doesn't make communication pay for itself.

## Caveats

- **On total tokens B2 is the most expensive** (2686): the shared blackboard's injected notes add input
  tokens even after de-duplication → the output↔input cost shift from [[chatterecon-m2-results]] persists.
- **7B leaves welfare on the table** (~0.64 for *all* arms; optimal = 1.0). The weak model caps the
  signal and may itself be why language doesn't help — a stronger negotiator might use language better.

## Implication for the roadmap

M3 delivers both a validation (arms order correctly on cost) and an honest negative (on an easy task,
language is theater vs. price-only). The scientifically interesting next move is **harder scenarios
where offers alone are insufficient** — hidden/complex structure, more items, asymmetric info that must
be *explained* not just proposed — to give language a fair chance to beat PRICE. Plus possibly a stronger
model. Feeds [[chatterecon|M4]] (emergence/transfer analysis) and [[chatterecon|M5]] (the honest writeup).

> [!note] (A) testbed built — 2026-06-01. Added a **6-item "bundle" scenario family** (`scenarios.py`):
> two stable item families (A-family wood/grain/stone, B-family ore/cloth/spice), so the optimal deal
> recurs in *type* every round while quantities vary — a learned shorthand can name the recurring
> bundle, whereas PRICE must restate a six-item vector each round. A's compact code generalized to any
> item set (kept-units CSV in item order). Run with `--scenario bundle` on `run_m2.py`/`run_m3.py`.
> 51 tests. **Open question this targets:** does a high-dimensional recurring deal let language (B2)
> finally close the cost gap to / beat PRICE, or is PRICE's no-language floor still unbeatable?

## Bundle-family frontier (2026-06-01, 6-item, 3 seeds × 20 rounds, qwen2.5:7b)

| arm | welfare ratio | out-tok (cost) | total-tok | agreement |
|-----|---------------|----------------|-----------|-----------|
| **PRICE** | **0.570 ± 0.009** | **452 ± 36** | 2325 | **90%** |
| B0 (free language) | 0.282 ± 0.089 | 560 ± 74 | 3204 | 32% |
| B1 (penalty, no mem) | 0.182 ± 0.085 | 513 ± 15 | 3747 | 7% |
| B2★ (emergent) | 0.256 ± 0.114 | 467 ± 86 | 3748 | 22% |
| A (designed code) | 0.281 ± 0.025 | 663 ± 93 | 3647 | 33% |

### (A) hypothesis REFUTED — the gap widened, didn't close

Making deals high-dimensional did the opposite of the hope: **PRICE's dominance grew.** PRICE keeps
welfare 0.57 (rock-steady ±0.009) and 90% agreement while **every language arm collapses to ~0.18–0.28
welfare (≈half of PRICE) and 7–33% agreement** — and PRICE is still the cheapest (out-tok 452, total
2325). A (designed code) is now the *priciest* (663 out-tok): with no agreement it burns rounds re-proposing.

### The real finding (sharper than "theater")

It is **not** that the task was "too easy." It is that **structured numeric offers scale with deal
complexity while LLM language negotiation does not — at least at 7B.** The model reliably emits a valid
6-item offer (PRICE), but cannot run a coherent 6-item *natural-language* haggle: coordination and
agreement crater. Compression still happens (B2 say-len 38→15, notes form) but is **decoupled from
welfare** — agents compress the chatter while failing the actual split. Memory still helps marginally
(B2 0.256 > B1 0.182; agree 22% > 7%), but everything sits far below PRICE. Across *both* task
complexities (2-item M3 and 6-item bundle), the structured protocol dominates language for this model,
and the gap grows with dimensionality.

### Open confound → next experiment

Is this **7B weakness** or is **language genuinely unnecessary** here? To disambiguate, re-run a
(reduced) frontier on a stronger model — GLM `glm-4.5-flash` hit welfare 1.000 at M1. If a capable
negotiator makes language competitive, the verdict was a capability artifact; if "theater" survives a
strong model, the task structure (offers suffice) is the real story → then move to scenarios that
*require* communication (hidden info that must be explained, plan B). Feeds [[chatterecon|M4]]/[[chatterecon|M5]].

## Plan C — strong-model frontier (2026-06-02): the confound resolves, and the verdict FLIPS

The bundle confound above ("7B weak vs language unneeded") is now **decided**. Re-ran the reduced
bundle frontier (**PRICE / B0 / B2★, 8 rounds × 2 seeds, λ=0.02**) on a genuinely strong negotiator:
Anthropic **`claude-sonnet-4-6`** via its OpenAI-compatible endpoint (new `anthropic` backend in
`llm.py`; GLM paid balance never landed, free tier capped — so we switched providers). Cost ≈ $3.

| arm | welfare ratio | **out-tok (cost)** | total-tok | agreement | say-len |
|-----|---------------|--------------------|-----------|-----------|---------|
| PRICE (no language) | 0.962 ± 0.296 | 516 ± 1099 | 1816 | 100% | 0 → 0 |
| B0 (free language) | 0.985 ± 0.038 | 627 ± 109 | 1667 | 100% | 196 → 211 |
| **B2★ (emergent shorthand)** | **1.000 ± 0.000** | **170 ± 204** | **1333** | 100% | **35→11, 47→8** |

### B2★ Pareto-dominates — best welfare AND cheapest, on both axes

On the same 6-item bundle where 7B's language arms *collapsed*, the strong model **inverts the whole
result**: B2★ hits the welfare optimum every round (1.000) **and** is the cheapest arm on output tokens
(170 vs PRICE 516, B0 627) **and** on total tokens (1333 — the blackboard overhead is now repaid by
faster resolution). The dominance is **consistent per-seed**, not a wide-CI artifact: B2 out-tok
186/154 ≪ B0 636/618 and PRICE 602/429; B2 ratio 1.0/1.0 ≥ every other seed. (CIs are wide only
because n=2; B2's welfare CI is exactly 0.)

### Side-by-side: same task, weak vs strong model

| metric | qwen2.5:7b (2026-06-01) | claude-sonnet-4-6 (2026-06-02) |
|--------|-------------------------|--------------------------------|
| PRICE welfare / agree | 0.570 / 90% | 0.962 / 100% |
| B2★ welfare / agree | 0.256 / 22% | **1.000 / 100%** |
| language arms vs PRICE | **collapsed** (0.18–0.28) | **beat / match** PRICE |
| cheapest arm (out-tok) | PRICE (452) | **B2★ (170)** |

### What this settles

- **The confound is resolved in favour of capability, not theater.** The 7B collapse was a *model
  weakness*, not evidence that language is unnecessary. A capable negotiator runs a coherent 6-item
  natural-language haggle, reaches the optimum, and — under λ — compresses it into a cheap shorthand.
- **H1 confirmed** (say-len ~40 → ~10 under λ; notes accumulate 5/3) and **H2 confirmed** (B2★ cheaper
  at *equal-or-better* welfare). Crucially, here compression is **coupled** to welfare (agree stays
  100%, welfare 1.0) — the opposite of the 7B run, where compression was decoupled from a collapsing split.
- **The "theater" verdict lifts for capable models.** On 7B, PRICE dominated and language was theater;
  on Sonnet, the *emergent shorthand* dominates PRICE. The headline sharpens to:
  **emergent trade shorthand pays off once the model is strong enough to negotiate — and the cost
  penalty then buys real, welfare-preserving compression.** This is the project's first clean positive.

> [!warning] Calibration. **n=2 seeds × 8 rounds** → treat as a strong *signal*, not a final number.
> B1 (λ>0, no memory) and A (designed code) were not run, so the frontier is incomplete (we can't yet
> place B2★ vs the designed ceiling on this model). Single strong backend. **Confirm** with B1+A and
> ≥3 seeds before the M5 writeup leans on it. Per [[reproducibility-and-calibration]], the dominance
> claim rests on per-seed consistency, which holds — but the magnitudes will move.

## Confirmation run — full 5-arm frontier on DeepSeek-V3 (2026-06-02): replicated + mechanism decomposed

The n=2 / 3-arm Sonnet diagnostic is now **confirmed on a second strong model from a different lab**:
**`deepseek-chat` (DeepSeek-V3)** via the new generic `openai` backend (`OpenAICompatClient` — any
OpenAI-compatible provider from env). **Full 5 arms × 3 seeds × 20 rounds, λ=0.02, bundle.** Total
cost **$0.08** (DeepSeek prompt-caching makes the repeated boilerplate near-free).

| arm | welfare ratio | **out-tok (cost)** | total-tok | agreement |
|-----|---------------|--------------------|-----------|-----------|
| PRICE (no language) | 0.817 ± 0.163 | 310 ± 16 | 1841 | 93% |
| B0 (free language) | 0.910 ± 0.074 | 499 ± 140 | 2196 | 98% |
| B1 (λ, no memory) | 0.842 ± 0.108 | 326 ± 113 | 1574 | 100% |
| **B2★ (emergent shorthand)** | **1.000 ± 0.000** | **164 ± 29** | **1149** | 100% |
| A (designed code) | 0.680 ± 0.112 | 365 ± 60 | 2308 | 83% |

### B2★ Pareto-dominates on every axis — and the CI is now tight

B2★ hits the welfare optimum on all 3 seeds (1.000 ± 0.000) **and** is cheapest on output tokens
(164 vs next-best PRICE 310) **and** on total tokens (1149). Matches the Sonnet diagnostic (1.000 /
170) — **the flip is not Anthropic-specific.** Two strong models from two labs, same verdict.

### New finding 1 — emergent shorthand BEATS the hand-designed protocol (A), doesn't just match it

The full arm set finally places **A** (the designed-cheap *ceiling*) — and it is the **worst** arm on
welfare (0.680) with the lowest agreement (83%). The rigid hand-coded protocol can't adapt: agents
forced into a fixed compact code fail to settle 17% of the time, and it's pricier than B2★ on every
axis. So Q2 ([[chatterecon]]) resolves emphatically: **emergent shorthand dominates the designed one
(B2★ 1.000/164 ≫ A 0.680/365).** "Design via an imposed language code" is in fact *counterproductive* —
worse than just sending structured offers (PRICE 0.817). Adaptivity beats specification.

### New finding 2 — shared memory is what makes the cost penalty pay off (B0→B1→B2 decomposition)

With B1 (penalty, **no** memory) now present, the mechanism decomposes cleanly:

| step | welfare | out-tok | what it shows |
|------|---------|---------|----------------|
| B0 (free language) | 0.910 | 499 | verbose, no pressure |
| B1 (penalty, no memory) | 0.842 | 326 | penalty **compresses** (−35% out) but **welfare dips** — compression without coordination memory costs quality |
| **B2 (penalty + memory)** | **1.000** | **164** | shared blackboard → stable shorthand (notes 2–4) → compresses **more** (−50% vs B1) **and** lifts welfare to optimal |

> **Shared memory converts the λ penalty from welfare-*harming* (B1) into welfare-*preserving* (B2).**
> Penalty alone squeezes the words but breaks the deal quality; penalty + a persistent shared protocol
> lets agents agree a compact code *once* and reuse it, getting both the compression and the optimum.
> This is the cleanest articulation yet of *why* B2★ is the emergent-communication sweet spot.

### What it settles

- **Replicated** across two strong models (Sonnet, DeepSeek) → the verdict flip is a *capability*
  property, not a single-model artifact. CIs are now tight (B2 welfare 1.000 ± 0 across 3 seeds).
- **Emergence > design** (B2★ ≫ A) and **memory is the active ingredient** (B1→B2 jump). Both H1 and H2
  hold with margin; compression stays *coupled* to welfare on capable models.
- The two-sided headline is now publishable: **on weak models (7B) price-only dominates and language is
  theater; on strong models emergent trade shorthand Pareto-dominates everything — including the
  hand-designed protocol — because a persistent shared code lets the cost penalty buy compression
  without sacrificing welfare. Capability is the hinge.**

### Next

- **M4 (emergence/transfer)** — now well-motivated: inspect the B2 blackboards (what shorthand emerged,
  how stable across seeds), test H3 (shared-code convergence) and H4 (transfer to held-out games).
- **M5 (writeup)** — the Habr/paper story is complete and two-sided. Optional extra robustness point:
  a third strong model or an Opus run, but two labs already carry the claim.
- Possible **plan B** (scenarios that *require* communication — hidden info that must be explained)
  remains interesting as a *generalization* test, but is no longer needed to rescue the result.

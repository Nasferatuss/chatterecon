---
type: project
tags: [project, chatterecon, results, pareto, emergent-communication, experiment]
sources: [decision-doc]
updated: 2026-06-01
status: M3 frontier run (qwen2.5:7b, 5 arms × 3 seeds × 20 rounds) — predicted cost ordering confirmed; PRICE dominates → first honest "theater" verdict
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

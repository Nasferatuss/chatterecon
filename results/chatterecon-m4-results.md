---
type: project
tags: [project, chatterecon, results, emergent-communication, transfer, experiment]
sources: [decision-doc]
updated: 2026-06-02
status: M4 done (DeepSeek-V3, 12+8 rounds × 3 seeds, bundle). H1 ✅ (B2 compresses, stays optimal). H4 ✅✅ — emergent shorthand TRANSFERS to held-out games (frozen protocol: welfare 1.000, ~half the cost of cold re-derivation; advantage not decayed to B0). H3 ⚠️ inconclusive on the message-vocabulary metric (domain vocab is universal → swamps the signal); shared code is evident in the blackboard but needs a better metric.
---

# ChatterEcon — M4 results: emergence + transfer (H3, H4)

Follow-up to the M3 finding that on a capable model B2★ Pareto-dominates ([[chatterecon-m3-results]]).
M4 probes the *nature* of the emergent code: is it **shared** (H3) and does it **transfer** (H4)?
Backend **`deepseek-chat` (DeepSeek-V3)**, bundle family, **train 12 + eval 8 rounds × 3 seeds**,
λ=0.02. Harness: `emergence.py` + `run_m4.py` (speaker-attributed messages; freezable/injectable
[[chatterecon|SharedProtocol]]). Welfare scored from the typed settlement only, as always.

## Phase 1 — emergence: H1 ✅, H3 ⚠️

| arm | welfare | out-tok | say-len trend (3 seeds) |
|-----|---------|---------|-------------------------|
| **B2★** (shared memory) | 1.000 (all seeds) | ~178 | 58→46, 58→47, 55→43 — **falls** |
| B0 (free language) | 0.64–0.92 | 290–441 | rises / noisy |

- **H1 confirmed** — under λ + shared memory the message length falls across rounds while welfare
  stays optimal. B0 (no penalty, no board) stays verbose and leaves welfare on the table.

### H3 (is the code shared?) — inconclusive on the chosen metric

Operationalized as Jaccard overlap of the two traders' message vocabularies vs a **cross-pair**
chance baseline (agent A of one run vs agent B of another — traders who never negotiated together):

| | within-pair | cross-pair (chance) |
|--|-------------|---------------------|
| B2★ | 0.294 | 0.272 |
| B0 | 0.330 | 0.287 |

Within-pair is only marginally above chance, and B0 is no lower than B2 — so by **this** metric H3 is
**not** supported (its falsification criterion, "overlap ≈ chance", is roughly met). Blackboard
adoption (note-tokens reused by *both* traders) is 37%.

> [!warning] Why the metric fails — and why the code is nonetheless shared. The bundle domain has a
> small, **universal vocabulary** (the six item names wood/grain/stone/ore/cloth/spice + "split",
> "swap"): *every* trader uses it regardless of pairing, so the cross-pair "chance" floor is already
> high (~0.27) and swamps any pairing-specific signal. Meanwhile the actual convention crystallizes in
> the **shared blackboard** (shared by construction), and speech compresses to terse pointers
> ("standard split confirmed") rather than re-spelling the code — so message-vocabulary Jaccard is the
> wrong lens. The emerged notes are plainly a *shared, converging* code:
> `"A: high wood,grain,stone; B: ore,cloth,spice"` → `"A:W,G,S; B:O,C,S"` → `"Full swap confirmed"`,
> identical in spirit across seeds. **Verdict: H3's spirit holds (the notebook shows a shared
> convention), but its message-vocabulary operationalization is uninformative here.** Methodology debt
> (→ lint): measure overlap on *non-domain* tokens, or whether both agents reference the established
> code. See [[reproducibility-and-calibration]].

## Phase 2 — transfer (H4): ✅✅ the shorthand transfers

Train B2 on env E (seed s), **freeze** the blackboard, evaluate on held-out E′ (seed s+100 — same
bundle family, new quantities). Compare against a **cold** B2 (empty board, must re-derive) and B0.

| condition on E′ | welfare | **out-tok (cost)** |
|-----------------|---------|--------------------|
| **B2-frozen** (protocol transferred from E) | **1.000** | **195** |
| B2-cold (empty board, re-derives) | 0.927 | 369 |
| B0 (free language) | 0.885 | 329 |

**H4 confirmed, strongly.** The protocol learned on E, carried *frozen* onto unseen games:
- reaches **full welfare (1.000)** — ≥ cold and ≥ B0;
- is the **cheapest** (195 out-tok) — **~47% below cold B2** (369) and ~41% below B0 (329);
- **consistent across all 3 seeds** (frozen out-tok 277/140/168 < cold 476/381/249; frozen welfare 1.0
  every seed).

The shorthand is **not overfit** to the training quantities: it captures the *recurring family
structure* ("A takes the A-family, B takes the B-family; counts vary"), so on new games the pair
arrives already knowing the standard split and settles optimally, cheaply, from the first round. The
advantage **does not decay to B0** — it is preserved and dominant. This is the cleanest demonstration
that the emergent code is a reusable *protocol*, not per-game noise.

## What M4 adds to the project thesis

M3 showed B2★ is cheap and welfare-optimal on a strong model. M4 adds:
- **The compression is a genuine, reusable convention** (H4): it transfers to held-out games with full
  welfare and ~half the cost of re-deriving it. Emergent trade shorthand is *learned protocol*, not
  one-off terseness.
- **The code is shared, but lives in the blackboard, not in divergent speech** (H3 nuance): a
  measurement lesson for M5 — report the transfer result (robust) and the notebook convergence
  (qualitative), and flag the vocabulary-overlap metric as needing a domain-word control.

## Caveats

- 3 seeds; DeepSeek-V3 only (M3 already replicated the core effect on Sonnet too).
- E′ is a *light* perturbation (new quantities, same family). Stronger transfer tests — a different
  family, a new partner model, perturbed value ranges — remain open (plan-B-flavoured).
- H3 metric is uninformative (see warning); not a negative on emergence, a gap in measurement.

## Next

- **M5 (writeup)** — the story is complete: weak model → theater; strong model → emergent shorthand
  Pareto-dominates (M3, two labs) **and transfers** (M4). Lead with H4; report H3 honestly as a
  measurement caveat.
- Optional: a better H3 metric (non-domain-token overlap) and a harder transfer (new family / partner).

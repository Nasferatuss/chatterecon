# ChatterEcon — emergent trade shorthand under token-cost pressure

[![CI](https://github.com/Nasferatuss/chatterecon/actions/workflows/ci.yml/badge.svg)](https://github.com/Nasferatuss/chatterecon/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Two LLM agents play a repeated trading game. Talking costs tokens, and tokens cost money.
Give them a shared, persistent place to write notes and a penalty proportional to what they
say — **do they invent a cheaper private code, without losing coordination quality?**

No weight training. The shorthand, if it appears, has to emerge in context.

## Headline result

**Model capability is the hinge, and the answer flips across it.**

On a 7B model the whole thing is theater: the arm that simply *prices* communication wins, and
the "emergent protocol" is decoration. On frontier models the picture inverts — the emergent
shorthand **Pareto-dominates every other arm**, reaching optimal welfare (1.000 ± 0) at the
lowest cost, and it **beats a hand-designed compact protocol** written for the same task. The
active ingredient is the shared memory, not the penalty.

It also **transfers**: freeze the protocol the agents evolved, drop it into games they have never
seen, and they reach optimal welfare at roughly half the cost of deriving a code from scratch.
That makes it a reusable artifact rather than per-game noise.

![Pareto frontier on DeepSeek-V3 — the emergent shorthand reaches optimal deal quality at the lowest token cost, while the hand-designed code underperforms](docs/pareto-frontier.gif)

Both findings replicated across **two independent model families** (Claude Sonnet and DeepSeek-V3,
2026-06-02).

## Results by milestone

| Milestone | Question | Outcome |
| --- | --- | --- |
| **M0** | Is the scoring trustworthy before any model is wired in? | Deterministic non-LLM harness: exact welfare oracle, strict settlement parser, bracketing agents |
| **M1** | Can two LLM traders settle by agreement over a metered channel? | Yes — first live run hit the optimum (ratio 1.000) |
| **M2** | Does message length fall under a token penalty? (H1) | **H1 ✅.** H2 is axis-dependent: the shorthand arm is cheaper on output, not uniformly. λ-grid, 5 seeds, confidence intervals |
| **M3** | Where does each arm sit on the welfare-vs-cost Pareto frontier? | **Capability is the hinge.** 7B → PRICE dominates. Frontier models → emergent shorthand Pareto-dominates and beats the hand-designed protocol; shared memory is the active ingredient |
| **M4** | Does the evolved shorthand survive on held-out games? (H4) | **H4 ✅✅** — frozen protocol reaches welfare 1.000 at ~half the cost of cold re-derivation. H3 inconclusive on the message-vocabulary metric: domain vocabulary stays universal, the compression lives in the blackboard |

Full write-ups with numbers, seeds and intervals: [`results/`](results/).

## Method

The discipline is inherited from an earlier project on Growing Neural Cellular Automata:
**Decision Doc → pre-experiment gate → gotchas catalog → reproducible manifest.**

- [`DECISION_DOC.md`](DECISION_DOC.md) is the **pre-registration**, written before the first run:
  falsifiable hypotheses H1–H4, the metric, the arms, the scope, and an explicit list of ways the
  experiment could fool us.
- Each milestone has a **gate** — a stated condition that must hold before spending money on the
  next one. The gates are the test suite, not a promise.
- Welfare is read only from a strict typed settlement channel. **Never from an LLM judge.**

**Arms:** `PRICE` (penalty only) · `B0` (no penalty, no memory) · `B1` (penalty, no memory) ·
`B2★` (penalty + shared protocol memory — the emergence arm) · `A` (hand-designed compact protocol).

### One terminological trap, stated up front

MCP is an **agent↔tool** protocol. This project is about **agent↔agent** communication, so the
comparison is against free-form natural language, structured messages and a hand-designed compact
protocol — not against MCP. The claim is "agents under cost pressure evolve communication cheaper
than natural language at equal success", not "we invented something cheaper than MCP."

## Reproduce

The whole test suite runs **offline against a mock LLM** — no API key, no cost, no network:

```bash
uv sync --extra dev
uv run pytest -q          # 59 tests, ~0.2 s
uv run python run_m0.py   # deterministic smoke run, no LLM
```

Live runs need an OpenAI-compatible endpoint. Copy `.env.example` to `.env` and fill in a key —
the example file is the only thing committed, and it ships empty on purpose.

```bash
uv run python run_m2.py --arm B2 --rounds 20
uv run python run_m3.py
uv run python run_m4.py
```

For bulk runs without an API bill, [`docs/LOCAL_BACKEND.md`](docs/LOCAL_BACKEND.md) walks through
pointing the same client at a local model served by Ollama.

## Layout

| Path | What |
| --- | --- |
| `DECISION_DOC.md` | Pre-registration: hypotheses, metric, arms, gates, gotchas |
| `chatterecon/` | The engine: trading environment, welfare oracle, settlement parser, negotiation loop, shared protocol blackboard, metrics |
| `run_m0.py` … `run_m4.py` | Milestone drivers |
| `run_emotion_probe_accuracy.py` | Spin-off lead: does induced affect move accuracy on verifiable puzzles? (it does not) |
| `run_emotion_probe_subjective.py` | The follow-up on subjective judgement, where the literature's effects live — explored, then shelved |
| `tests/` | 59 tests, fully offline |
| `results/` | Findings per milestone, with numbers |

## Status

**Closed 2026-06-04.** M0–M4 complete; the story is finished and two-sided, so the project was
wound down deliberately rather than left to rot. The affect-probe spin-off is shelved, not
abandoned.

Requires Python 3.12+. The engine itself has no runtime dependencies.

## License

MIT — see [LICENSE](LICENSE).

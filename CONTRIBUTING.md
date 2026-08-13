# Contributing to ChatterEcon

Thanks for looking. This is an experiment, not a library, and that changes what
a good contribution looks like. Two things are worth knowing before you start:
**running the real arms costs money**, and **the hypotheses were registered
before the first run and are not edited afterwards**.

## The one rule: the pre-registration is frozen

[`DECISION_DOC.md`](DECISION_DOC.md) was written before any model was wired in.
It states H1–H4, the metric, the arms and an explicit list of ways the
experiment could fool us. It is the reason the results mean anything.

- **Do not edit a hypothesis to match a result.** If a run contradicts H3, the
  finding is "H3 did not hold", and that is a result worth having. The M4
  write-up says H3 is inconclusive; that sentence is the point, not a defect.
- **New hypotheses go in as new entries, dated, before the run that tests
  them.** Adding H5 after seeing H5's data is not a contribution.
- Changing the welfare metric, the arms or the settlement format is a change to
  the pre-registration. Open an issue first — every earlier milestone is
  anchored to those definitions, and silently moving them invalidates the whole
  results table at once.

## Welfare never comes from an LLM

Deal quality is read from a **strict typed settlement channel**, parsed
deterministically. Never from a model judging its own transcript.

A PR that scores an outcome by asking a model "was this a good deal?" will be
rejected regardless of how well it correlates. The independence of the metric
from the thing being measured is the only reason a cost-vs-welfare frontier is
readable at all.

## Running things

```bash
uv sync --extra dev
uv run ruff check .
uv run pytest -q            # whole suite, mock LLM: no key, no network, no cost
uv run python run_m0.py     # deterministic non-LLM harness
```

**The test suite must stay free and offline.** It runs against a mock LLM, and
CI has no API key. If a change can only be tested by calling a real model, the
test belongs in a milestone run, not in `tests/`.

`run_m0.py` is the deterministic harness the welfare oracle is anchored to. CI
runs it on every push for exactly one reason: if M0 drifts, every later
milestone has quietly drifted with it. If your change moves M0's output, say so
in the PR and explain why the new output is the correct one.

Real runs (`run_m1.py` … `run_m4.py`) call paid APIs. Nobody expects you to
fund them to submit a patch — see below.

## Claims need seeds and intervals

Any statement about an arm being better needs the numbers behind it:

- how many seeds, and which
- the confidence interval, not just the point estimate
- which model family — the headline finding is that **capability is the hinge**,
  and a 7B result and a frontier result can point in opposite directions. A
  number without its model is not interpretable.

Write-ups go in [`results/`](results/) in the shape of the existing milestone
files. If you cannot afford the run, open an issue with the design instead:
a well-specified experiment somebody else can execute is a real contribution.

## What a good PR looks like

- **One concern per PR.**
- **Say what breaks if you are wrong.** The commit body is where the reasoning
  and the alternative you rejected belong.
- **A test that would have failed before**, for anything in
  `chatterecon/settlement.py`, `metrics.py` or `oracle.py` — those three decide
  what every number in the repository means.
- **English in source and commit messages.**
- **If you used an AI assistant, say so in the PR description** and confirm you
  read and ran the result yourself. Assisted code is welcome; unreviewed
  generated code is not.

## Licence

MIT — see [LICENSE](LICENSE). By contributing you agree your work ships under it.

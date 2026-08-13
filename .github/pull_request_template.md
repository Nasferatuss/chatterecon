## What this changes

<!-- One paragraph. What is different after this PR, and why. -->

## Why this way

<!-- The reasoning, the alternative you rejected, and anything you are unsure
     about. Delete this section only if the change is genuinely obvious. -->

## How it was tested

<!-- Commands you actually ran, and what they printed. -->

- [ ] `uv run ruff check .`
- [ ] `uv run pytest -q` — passes against the mock LLM, no API key needed
- [ ] `uv run python run_m0.py` — deterministic harness unchanged (or: changed,
      and the PR explains why the new output is the correct one)

## Does this touch the pre-registration?

<!-- DECISION_DOC.md is frozen: hypotheses are not edited to match results.
     Changing the welfare metric, the arms or the settlement format re-anchors
     every milestone at once. If this PR does any of that, say so here and link
     the issue where it was agreed. -->

- [ ] No hypothesis was edited after seeing a result
- [ ] Welfare is still read from the typed settlement channel, never from a
      model judging a transcript

## If this reports a result

<!-- Delete if not applicable. -->

- Model family and version:
- Seeds:
- Confidence interval:
- Write-up added to `results/`:

## AI usage

<!-- Required. "None", or which assistant and for what. Assisted code is fine;
     unreviewed generated code is not. -->

- [ ] I have read and run every line I am submitting

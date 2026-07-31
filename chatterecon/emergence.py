"""Emergence analysis (M4). Turns a B2★ run's dialogue into the H3 metric: *is the emergent code
shared between the two traders, or private noise?*

H3 (DECISION_DOC §8): the shorthand is **shared** — both agents reuse the same tokens — not each
agent talking to itself. *Falsification:* the two agents' vocabularies overlap no more than chance.

We operationalize "chance" two ways, both reported by ``shared_code_report``:
1. **Cross-pair baseline** — overlap between agent A of one run and agent B of a *different* run
   (two traders who never negotiated together). Within-pair overlap ≫ cross-pair ⇒ the code is a
   property of the *pairing*, not just shared domain vocabulary.
2. **Free-language baseline (B0)** — within-pair overlap when there is no shared blackboard. If B2
   (shared memory) overlaps more than B0, the blackboard is what drives convergence.

Everything here is pure and deterministic (no LLM, no RNG), so it is unit-tested offline.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# Content tokens: words/codes of ≥2 alphanumerics, keeping hyphen/slash/underscore-joined codes
# (so emergent shorthand like "1w-2o", "w2o4", "a_fam" survives as a single token). Lowercased.
_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-_/][a-z0-9]+)*")

# Function words carry no protocol content; dropping them keeps the overlap signal about the code,
# not shared English glue. Deliberately small — over-filtering would hide a genuinely shared code.
_STOPWORDS = frozenset([
    "the", "a", "an", "and", "or", "to", "of", "for", "i", "you", "we", "it", "is", "be",
    "are", "will", "can", "do", "my", "your", "our", "this", "that", "these", "those", "in",
    "on", "at", "as", "so", "if", "no", "yes", "ok", "okay", "with", "me", "us", "them",
    "they", "he", "she", "him", "her", "then", "than", "but", "not", "have", "has", "want",
    "need", "take", "give", "get", "deal", "trade", "offer", "accept", "propose", "round",
    "let", "s", "re", "ll"
])


def tokenize(text: str) -> list[str]:
    """Lowercase content tokens, stopwords removed. Pure numbers are kept (quantities/codes)."""
    return [t for t in _TOKEN_RE.findall((text or "").lower()) if t not in _STOPWORDS and len(t) >= 2]


def vocab(texts: list[str]) -> set[str]:
    """Set of distinct content tokens across many messages."""
    out: set[str] = set()
    for t in texts:
        out.update(tokenize(t))
    return out


def jaccard(a: set[str], b: set[str]) -> float:
    """|A∩B| / |A∪B|; 0 when both empty (no shared code to speak of)."""
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


@dataclass
class SpeakerCorpus:
    """One run's messages split by trader name (e.g. {"A": [...], "B": [...]})."""

    by_speaker: dict[str, list[str]]

    @classmethod
    def from_run(cls, run) -> SpeakerCorpus:
        """Collect per-speaker `say` strings across every round of a RunResult."""
        acc: dict[str, list[str]] = {}
        for rr in run.rounds:
            ep = rr.episode
            for spk, say in zip(ep.speakers, ep.says, strict=True):
                acc.setdefault(spk, []).append(say)
        return cls(acc)

    def vocabs(self) -> dict[str, set[str]]:
        return {spk: vocab(msgs) for spk, msgs in self.by_speaker.items()}

    def within_pair_jaccard(self) -> float:
        """Overlap between the two traders' vocabularies in THIS run."""
        vs = list(self.vocabs().values())
        return jaccard(vs[0], vs[1]) if len(vs) == 2 else 0.0


def code_adoption_rate(notes: list[str], corpus: SpeakerCorpus) -> float:
    """Share of blackboard-note tokens that are actually reused in *both* traders' speech — i.e. the
    written protocol is adopted by the pair, not just deposited and ignored. 0 if the board is empty."""
    note_tokens = vocab(notes)
    if not note_tokens:
        return 0.0
    vs = corpus.vocabs()
    # tokens from the notebook that appear in every speaker's vocabulary
    in_every = {t for t in note_tokens if all(t in v for v in vs.values())} if vs else set()
    return len(in_every) / len(note_tokens)


def shared_code_report(b2_runs: list, b0_runs: list | None = None) -> dict:
    """H3 verdict. ``b2_runs``/``b0_runs`` are lists of RunResult (shared-memory / free-language).

    Returns within-pair vs cross-pair (chance) Jaccard for B2, the same for B0 if given, and the
    blackboard adoption rate. H3 holds when within-pair ≫ cross-pair (and B2 ≥ B0)."""
    def _within(runs):
        xs = [SpeakerCorpus.from_run(r).within_pair_jaccard() for r in runs]
        return sum(xs) / len(xs) if xs else 0.0

    def _cross(runs):
        # pair agent A of run i with agent B of run j (i≠j): traders who never met → chance overlap
        corpora = [SpeakerCorpus.from_run(r) for r in runs]
        vs = [c.vocabs() for c in corpora]
        scores = []
        for i in range(len(vs)):
            for j in range(len(vs)):
                if i == j:
                    continue
                a = vs[i].get("A", set())
                b = vs[j].get("B", set())
                scores.append(jaccard(a, b))
        return sum(scores) / len(scores) if scores else 0.0

    rep = {
        "b2_within_pair": _within(b2_runs),
        "b2_cross_pair": _cross(b2_runs),
        "b2_adoption": (
            sum(code_adoption_rate(r.protocol_notes, SpeakerCorpus.from_run(r)) for r in b2_runs)
            / len(b2_runs) if b2_runs else 0.0
        ),
    }
    if b0_runs:
        rep["b0_within_pair"] = _within(b0_runs)
        rep["b0_cross_pair"] = _cross(b0_runs)
    return rep

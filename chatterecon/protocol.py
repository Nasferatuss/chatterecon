"""Shared protocol memory (M2). The substrate where an emergent shorthand can crystallize.

Across repeated rounds the two traders may write short notes to a common blackboard and read it
back on later rounds. This is the ONE structural difference between arm B1 (token penalty, no
shared memory) and arm B2★ (penalty + shared memory): if a cheap convention pays off, B2 is where
it has somewhere to live. See [[emergent-communication]] and [[pareto-welfare-vs-cost]].

Cost is *not* free: the rendered blackboard is injected into each agent's prompt, so a bloated
protocol shows up directly as higher ``tokens_in``. That tension — a protocol useful enough to
raise welfare but terse enough to stay cheap — is exactly what the λ penalty prices.

Carrying cost is minimized two ways (2026-06-01): identical notes are **de-duplicated** (re-writing
a convention already on the board is a no-op, not a new line — early runs showed the same memo, e.g.
``1W-2O``, written 6× and paid for 6× in prompt tokens), and the board stays bounded to
``max_notes``. So the injected protocol holds *distinct* conventions only.

Welfare is still read only from the typed settlement channel, never from these notes (channel
separation, DECISION_DOC §10). The blackboard influences *behaviour*, not the *score*.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SharedProtocol:
    """A bounded, append-only-ish blackboard shared by both traders across rounds."""

    notes: list[str] = field(default_factory=list)
    max_notes: int = 8  # keep the rendered prompt bounded so token cost can't run away
    frozen: bool = False  # M4 (H4 transfer): when True, the board is read-only — appends are no-ops

    def render(self) -> str:
        """Human/LLM-readable view injected into prompts."""
        if not self.notes:
            return "(empty — no shared protocol agreed yet)"
        return "\n".join(f"- {n}" for n in self.notes)

    def append(self, note: str) -> bool:
        """Add a *new* note (trimmed); drops oldest beyond ``max_notes``. Returns True if anything
        stuck. Empty/whitespace and exact duplicates of a note already on the board are no-ops
        (False) — a convention is stored once, not re-paid for every round it is reaffirmed."""
        if self.frozen:  # H4 transfer eval: protocol learned on E is carried onto E′ unchanged
            return False
        note = (note or "").strip()
        if not note or note in self.notes:
            return False
        self.notes.append(note)
        if len(self.notes) > self.max_notes:
            self.notes = self.notes[-self.max_notes :]
        return True

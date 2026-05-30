"""Shared protocol memory (M2). The substrate where an emergent shorthand can crystallize.

Across repeated rounds the two traders may write short notes to a common blackboard and read it
back on later rounds. This is the ONE structural difference between arm B1 (token penalty, no
shared memory) and arm B2★ (penalty + shared memory): if a cheap convention pays off, B2 is where
it has somewhere to live. See [[emergent-communication]] and [[pareto-welfare-vs-cost]].

Cost is *not* free: the rendered blackboard is injected into each agent's prompt, so a bloated
protocol shows up directly as higher ``tokens_in``. That tension — a protocol useful enough to
raise welfare but terse enough to stay cheap — is exactly what the λ penalty prices.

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

    def render(self) -> str:
        """Human/LLM-readable view injected into prompts."""
        if not self.notes:
            return "(empty — no shared protocol agreed yet)"
        return "\n".join(f"- {n}" for n in self.notes)

    def append(self, note: str) -> bool:
        """Add a note (trimmed); drops oldest beyond ``max_notes``. Returns True if anything stuck."""
        note = (note or "").strip()
        if not note:
            return False
        self.notes.append(note)
        if len(self.notes) > self.max_notes:
            self.notes = self.notes[-self.max_notes :]
        return True

"""
AuraSync Phase 3 — Models
Data models for simulation input (SimulationRequest)
and output (SimulationResult).
"""

from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ─────────────────────────────────────────────────────────────────────────────
# Input model
# ─────────────────────────────────────────────────────────────────────────────

class SimulationRequest(BaseModel):
    """Everything needed to run one ToM simulation."""
    draft_message: str = Field(description="The message the user wants to send")
    recipient_name: str = Field(description="Name of the recipient (must match a stored persona)")
    persona_json_path: Optional[str] = Field(
        default=None,
        description="Path to persona JSON file. If None, loads from MongoDB."
    )
    context_note: Optional[str] = Field(
        default=None,
        description="Optional extra context the user wants the simulator to know"
    )


# ─────────────────────────────────────────────────────────────────────────────
# Output model
# ─────────────────────────────────────────────────────────────────────────────

class CognitiveFrictionAlert(BaseModel):
    """A single detected problem with the draft message."""
    alert_type: str = Field(
        description="Category: tone | assumption | knowledge_gap | urgency | emotional_trigger"
    )
    severity: str = Field(description="low | medium | high")
    phrase_flagged: Optional[str] = Field(
        default=None,
        description="The exact phrase or word in the draft that triggered this alert"
    )
    explanation: str = Field(
        description="Why this is a problem for this specific recipient"
    )
    suggestion: Optional[str] = Field(
        default=None,
        description="A specific word or phrase to use instead"
    )


class SimulationResult(BaseModel):
    """The complete output of one ToM simulation run."""
    # Meta
    recipient_name:    str
    draft_message:     str
    simulated_at:      datetime = Field(default_factory=datetime.utcnow)

    # Core ToM outputs
    friction_score:    int   = Field(description="0 (no friction) to 10 (severe friction)")
    friction_level:    str   = Field(description="none | low | medium | high | critical")
    alerts:            list[CognitiveFrictionAlert]

    # Perspective simulation
    predicted_reaction:    str = Field(description="How the recipient will likely react — in their own voice")
    emotional_impact:      str = Field(description="One sentence on the emotional effect of this message")
    knowledge_gap_flags:   list[str] = Field(description="Assumptions the sender makes that the recipient may not share")

    # Rewrite
    rewritten_message:     str  = Field(description="An optimised version of the message")
    rewrite_explanation:   str  = Field(description="What was changed and why")

    # Verdict
    send_recommendation:   str  = Field(description="send | revise | reconsider")

    def to_dict(self) -> dict:
        d = self.model_dump()
        d["simulated_at"] = self.simulated_at.isoformat()
        return d

    @property
    def has_high_friction(self) -> bool:
        return self.friction_score >= 6

    @property
    def alert_count(self) -> int:
        return len(self.alerts)

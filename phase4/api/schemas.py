"""
AuraSync Phase 4 — API Schemas
All Pydantic models used for FastAPI request and response bodies.
Separating these from Phase 2/3 models keeps the API contract clean
and independent of internal implementation details.
"""

from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ─────────────────────────────────────────────────────────────────────────────
# Health
# ─────────────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    llm_provider: str
    llm_model: str


# ─────────────────────────────────────────────────────────────────────────────
# Persona endpoints
# ─────────────────────────────────────────────────────────────────────────────

class PersonaUploadResponse(BaseModel):
    """Returned after uploading a chat export and extracting a persona."""
    recipient_name:       str
    confidence:           str
    source_message_count: int
    one_line_summary:     str
    persona_json_path:    str
    mongo_saved:          bool
    chunk_count:          int
    message:              str


class PersonaSummary(BaseModel):
    """Compact persona info for the list endpoint."""
    recipient_name:       str
    confidence:           str
    one_line_summary:     str
    formality_level:      str
    known_stressors:      list[str]
    dos:                  list[str]
    donts:                list[str]
    generated_at:         str
    source_message_count: int


# ─────────────────────────────────────────────────────────────────────────────
# Simulation endpoint
# ─────────────────────────────────────────────────────────────────────────────

class SimulateRequest(BaseModel):
    """Request body for POST /simulate."""
    draft_message:  str            = Field(description="The message to evaluate")
    recipient_name: str            = Field(description="Must match a stored persona")
    context_note:   Optional[str]  = Field(default=None, description="Optional extra context")


class AlertResponse(BaseModel):
    """One cognitive friction alert."""
    alert_type:     str
    severity:       str
    phrase_flagged: Optional[str]
    explanation:    str
    suggestion:     Optional[str]


class SimulateResponse(BaseModel):
    """Full response from POST /simulate."""
    recipient_name:      str
    draft_message:       str
    friction_score:      int
    friction_level:      str
    alerts:              list[AlertResponse]
    predicted_reaction:  str
    emotional_impact:    str
    knowledge_gap_flags: list[str]
    rewritten_message:   str
    rewrite_explanation: str
    send_recommendation: str
    simulated_at:        str


# ─────────────────────────────────────────────────────────────────────────────
# Error
# ─────────────────────────────────────────────────────────────────────────────

class ErrorResponse(BaseModel):
    detail: str
    error_type: Optional[str] = None

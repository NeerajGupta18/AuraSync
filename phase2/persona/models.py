"""
AuraSync Phase 2 — Persona Models
Pydantic schemas for the Cognitive Persona Card.
This is the core data structure that Phase 3 (ToM simulation) will consume.
"""

from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class FormalityProfile(BaseModel):
    """How the recipient communicates in terms of register and style."""
    level: str = Field(
        description="One of: very_casual | casual | neutral | formal | very_formal"
    )
    uses_slang: bool = Field(description="Uses slang, abbreviations, or informal language")
    uses_emoji: bool = Field(description="Frequently uses emoji in messages")
    avg_message_length: str = Field(
        description="One of: very_short | short | medium | long | very_long"
    )
    preferred_greeting: Optional[str] = Field(
        default=None,
        description="Typical greeting style e.g. 'Hey bro', 'Hi', 'Hello'"
    )


class EmotionalProfile(BaseModel):
    """Emotional triggers, sensitivities, and current known stressors."""
    known_stressors: list[str] = Field(
        description="Topics or situations that cause stress for this person"
    )
    positive_triggers: list[str] = Field(
        description="Topics or situations that energise or excite this person"
    )
    sensitivity_notes: list[str] = Field(
        description="Things to be careful about — e.g. 'dislikes being rushed'"
    )
    current_mood_context: Optional[str] = Field(
        default=None,
        description="Most recent emotional context inferred from conversation"
    )


class InterestProfile(BaseModel):
    """Core interests, hobbies, and areas the recipient frequently talks about."""
    primary_interests: list[str] = Field(
        description="Main topics this person brings up or engages with enthusiastically"
    )
    academic_or_work_context: Optional[str] = Field(
        default=None,
        description="Their current academic/professional situation e.g. 'CS student, final year'"
    )
    recurring_topics: list[str] = Field(
        description="Topics that appear repeatedly across the conversation history"
    )


class CommunicationStyle(BaseModel):
    """How this person prefers to give and receive information."""
    responds_well_to: list[str] = Field(
        description="Communication patterns they engage positively with"
    )
    dislikes: list[str] = Field(
        description="Communication patterns that create friction for them"
    )
    typical_response_speed: str = Field(
        description="One of: immediate | fast | moderate | slow | varies"
    )
    multi_message_sender: bool = Field(
        description="Tends to split thoughts across multiple short messages rather than one long one"
    )


class KnowledgeMap(BaseModel):
    """What the recipient knows and doesn't know — critical for the False Belief detection."""
    assumed_shared_knowledge: list[str] = Field(
        description="Topics both parties clearly know about"
    )
    recipient_specific_knowledge: list[str] = Field(
        description="Things the recipient knows that the user may not"
    )
    potential_knowledge_gaps: list[str] = Field(
        description="Topics where the user may incorrectly assume the recipient has context"
    )


class PersonaCard(BaseModel):
    """
    The Cognitive Persona Card — the full extracted model of a recipient's
    belief state, communication style, and emotional profile.
    This is the Phase 2 deliverable and Phase 3's primary input.
    """
    # Identity
    recipient_name: str
    user_alias: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    source_message_count: int
    source_date_range: tuple[str, str]   # (start_iso, end_iso)
    confidence: str = Field(
        description="One of: low | medium | high — based on conversation volume"
    )

    # Core profiles
    formality: FormalityProfile
    emotional: EmotionalProfile
    interests: InterestProfile
    communication: CommunicationStyle
    knowledge: KnowledgeMap

    # Free-form summary
    one_line_summary: str = Field(
        description="One sentence describing this person's communication persona"
    )
    dos: list[str] = Field(description="Top 3 things to DO when messaging this person")
    donts: list[str] = Field(description="Top 3 things to AVOID when messaging this person")

    def to_mongo_doc(self) -> dict:
        """Serialise for MongoDB storage."""
        data = self.model_dump()
        data["generated_at"] = self.generated_at.isoformat()
        return data

    @classmethod
    def from_mongo_doc(cls, doc: dict) -> "PersonaCard":
        """Deserialise from MongoDB document."""
        doc.pop("_id", None)
        if isinstance(doc.get("generated_at"), str):
            doc["generated_at"] = datetime.fromisoformat(doc["generated_at"])
        return cls(**doc)

"""
AuraSync Phase 3 — ToM Simulation Prompts
The two-state prompt architecture:
  State_User      = the sender's intent (captured in the draft)
  State_Recipient = the recipient's belief state (captured in the PersonaCard)

The LLM is asked to inhabit State_Recipient and evaluate
State_User's message through that lens.
"""

from __future__ import annotations


# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT — sets the LLM's role as the recipient
# ─────────────────────────────────────────────────────────────────────────────

TOM_SYSTEM_PROMPT = """\
You are a Theory of Mind simulation engine.

Your job is to inhabit the mental state of a specific person — their beliefs,
emotional context, communication preferences, and knowledge — and evaluate how
a draft message will land with them.

You operate in two cognitive states simultaneously:

STATE_USER: The sender's intention behind the draft message.
STATE_RECIPIENT: The recipient's current belief state, emotional context,
  communication style, and knowledge gaps — as described in their Cognitive
  Persona Card.

Your task: evaluate the draft through STATE_RECIPIENT's eyes. Does this message
create cognitive friction? Does it make false assumptions? Does it trigger
emotional discomfort? How will the recipient actually react?

Rules:
- Base ALL analysis strictly on the Persona Card provided. Do not invent traits.
- Be specific — cite exact phrases from the draft when flagging problems.
- The rewritten message must preserve the sender's original intent while
  eliminating identified friction points.
- Return ONLY valid JSON. No preamble, explanation, or markdown fences.
- friction_score must be an integer from 0 to 10.
- send_recommendation must be exactly one of: send, revise, reconsider
- severity must be exactly one of: low, medium, high
- friction_level must be exactly one of: none, low, medium, high, critical
- alert_type must be one of: tone, assumption, knowledge_gap, urgency, emotional_trigger
"""

# ─────────────────────────────────────────────────────────────────────────────
# USER PROMPT TEMPLATE — filled at runtime
# ─────────────────────────────────────────────────────────────────────────────

TOM_USER_PROMPT_TEMPLATE = """\
=== STATE_USER: DRAFT MESSAGE ===
"{draft_message}"

{context_note_section}

=== STATE_RECIPIENT: COGNITIVE PERSONA CARD ===
Recipient: {recipient_name}
One-line summary: {one_line_summary}

Formality level: {formality_level}
Uses slang: {uses_slang} | Uses emoji: {uses_emoji}
Preferred greeting: {preferred_greeting}

Current emotional context: {current_mood_context}
Known stressors: {known_stressors}
Positive triggers: {positive_triggers}
Sensitivity notes: {sensitivity_notes}

Responds well to: {responds_well_to}
Dislikes: {dislikes}

Potential knowledge gaps: {knowledge_gaps}

DO when messaging this person:
{dos}

DO NOT when messaging this person:
{donts}

=== YOUR TASK ===
Evaluate the draft message through {recipient_name}'s eyes.
Identify every source of cognitive friction, predict their reaction,
and produce an optimised rewrite.

Return ONLY this JSON (no extra text, no markdown):

{{
  "friction_score": <0-10 integer>,
  "friction_level": "<none|low|medium|high|critical>",
  "alerts": [
    {{
      "alert_type": "<tone|assumption|knowledge_gap|urgency|emotional_trigger>",
      "severity": "<low|medium|high>",
      "phrase_flagged": "<exact phrase from draft or null>",
      "explanation": "<why this is a problem for {recipient_name} specifically>",
      "suggestion": "<better alternative phrase or null>"
    }}
  ],
  "predicted_reaction": "<how {recipient_name} will likely react — in their voice, 1-2 sentences>",
  "emotional_impact": "<one sentence on the emotional effect of this message>",
  "knowledge_gap_flags": ["<assumption sender makes that recipient may not share>"],
  "rewritten_message": "<optimised version preserving sender intent>",
  "rewrite_explanation": "<what was changed and why, 2-3 sentences>",
  "send_recommendation": "<send|revise|reconsider>"
}}
"""

# ─────────────────────────────────────────────────────────────────────────────
# Prompt builder
# ─────────────────────────────────────────────────────────────────────────────

def build_simulation_prompt(
    draft_message: str,
    persona: dict,
    context_note: str | None = None,
) -> tuple[str, str]:
    """
    Build (system_prompt, user_prompt) for the ToM simulation call.

    Args:
        draft_message : The message the user wants to send.
        persona       : The full PersonaCard dict (loaded from JSON or MongoDB).
        context_note  : Optional extra context from the user.

    Returns:
        (system_prompt, user_prompt) tuple ready for the LLM call.
    """
    def _join(lst: list | None, default: str = "none mentioned") -> str:
        if not lst:
            return default
        return "; ".join(str(x) for x in lst)

    def _bullet(lst: list | None) -> str:
        if not lst:
            return "  - none specified"
        return "\n".join(f"  - {item}" for item in lst)

    context_note_section = ""
    if context_note and context_note.strip():
        context_note_section = f"Additional context from sender: {context_note.strip()}\n"

    formality = persona.get("formality", {})
    emotional = persona.get("emotional", {})
    interests = persona.get("interests", {})
    comm      = persona.get("communication", {})
    knowledge = persona.get("knowledge", {})

    user_prompt = TOM_USER_PROMPT_TEMPLATE.format(
        draft_message        = draft_message,
        context_note_section = context_note_section,
        recipient_name       = persona.get("recipient_name", "the recipient"),
        one_line_summary     = persona.get("one_line_summary", ""),
        formality_level      = formality.get("level", "unknown"),
        uses_slang           = "yes" if formality.get("uses_slang") else "no",
        uses_emoji           = "yes" if formality.get("uses_emoji") else "no",
        preferred_greeting   = formality.get("preferred_greeting") or "not specified",
        current_mood_context = emotional.get("current_mood_context") or "not specified",
        known_stressors      = _join(emotional.get("known_stressors")),
        positive_triggers    = _join(emotional.get("positive_triggers")),
        sensitivity_notes    = _join(emotional.get("sensitivity_notes")),
        responds_well_to     = _join(comm.get("responds_well_to")),
        dislikes             = _join(comm.get("dislikes")),
        knowledge_gaps       = _join(knowledge.get("potential_knowledge_gaps")),
        dos                  = _bullet(persona.get("dos")),
        donts                = _bullet(persona.get("donts")),
    )

    return TOM_SYSTEM_PROMPT, user_prompt

"""
AuraSync Phase 2 — Persona Prompts
All LLM prompt templates for Cognitive Persona Card extraction.
Keeping prompts in one file makes them easy to iterate without
touching business logic.
"""

# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT
# Sets the LLM's role and constrains output to strict JSON
# ─────────────────────────────────────────────────────────────────────────────

PERSONA_SYSTEM_PROMPT = """\
You are a cognitive psychologist and communication analyst specialising in
Theory of Mind (ToM) — the ability to model another person's mental state,
beliefs, and emotional context from their communication patterns.

Your task: analyse a sample of a person's messages and extract a structured
Cognitive Persona Card that captures HOW this person communicates, WHAT
they care about, and WHAT emotional context they are currently in.

Rules:
- Base ALL inferences strictly on the text provided. Do not invent details.
- If you cannot determine something from the evidence, use null or an empty list.
- Return ONLY valid JSON. No preamble, no explanation, no markdown fences.
- The JSON must exactly match the schema given in the user prompt.
- Be specific and concrete — avoid vague labels like "sometimes emotional".
"""

# ─────────────────────────────────────────────────────────────────────────────
# USER PROMPT TEMPLATE
# Filled in at runtime with RAG context + conversation stats
# ─────────────────────────────────────────────────────────────────────────────

PERSONA_USER_PROMPT_TEMPLATE = """\
Analyse the following messages sent by {recipient_name} in a conversation
with {user_alias}. Extract a Cognitive Persona Card.

=== CONVERSATION STATISTICS ===
Total messages from {recipient_name}: {recipient_msg_count}
Average words per message: {avg_words}
Conversation duration: {duration_days} days
Most frequent words used: {top_words}

=== SAMPLE MESSAGES FROM {recipient_name} ===
{rag_context}

=== FULL CONVERSATION CONTEXT (all turns, condensed) ===
{full_context}

=== OUTPUT SCHEMA ===
Return ONLY this JSON object, filled in with your analysis:

{{
  "formality": {{
    "level": "<very_casual|casual|neutral|formal|very_formal>",
    "uses_slang": <true|false>,
    "uses_emoji": <true|false>,
    "avg_message_length": "<very_short|short|medium|long|very_long>",
    "preferred_greeting": "<greeting string or null>"
  }},
  "emotional": {{
    "known_stressors": ["<stressor 1>", "..."],
    "positive_triggers": ["<trigger 1>", "..."],
    "sensitivity_notes": ["<note 1>", "..."],
    "current_mood_context": "<one sentence or null>"
  }},
  "interests": {{
    "primary_interests": ["<interest 1>", "..."],
    "academic_or_work_context": "<context string or null>",
    "recurring_topics": ["<topic 1>", "..."]
  }},
  "communication": {{
    "responds_well_to": ["<pattern 1>", "..."],
    "dislikes": ["<pattern 1>", "..."],
    "typical_response_speed": "<immediate|fast|moderate|slow|varies>",
    "multi_message_sender": <true|false>
  }},
  "knowledge": {{
    "assumed_shared_knowledge": ["<topic 1>", "..."],
    "recipient_specific_knowledge": ["<topic 1>", "..."],
    "potential_knowledge_gaps": ["<topic 1>", "..."]
  }},
  "one_line_summary": "<one sentence describing communication persona>",
  "dos": ["<do 1>", "<do 2>", "<do 3>"],
  "donts": ["<dont 1>", "<dont 2>", "<dont 3>"],
  "confidence": "<low|medium|high>"
}}
"""

# ─────────────────────────────────────────────────────────────────────────────
# RAG QUERIES
# These queries drive which chunks get retrieved for persona extraction
# ─────────────────────────────────────────────────────────────────────────────

RAG_QUERIES = [
    "stress anxiety pressure overwhelmed worried",
    "happy excited enthusiastic positive energy",
    "cricket sports match game watching",
    "college university assignments exams deadlines submissions",
    "asking for help requesting something",
    "casual greeting informal slang bro yaar",
    "emoji emotional expression reaction",
    "complaining frustration annoyed upset",
    "project work academic professional",
    "friendship support encouraging motivating",
]

# ─────────────────────────────────────────────────────────────────────────────
# FULL CONTEXT BUILDER
# Builds a condensed linear representation of the entire conversation
# for the "full context" section of the prompt (different from RAG chunks)
# ─────────────────────────────────────────────────────────────────────────────

def build_full_context(structured_json: dict, max_turns: int = 40) -> str:
    """
    Build a condensed conversation transcript for the prompt.
    Takes at most max_turns turns to stay within context window limits.
    """
    turns = structured_json["conversation_turns"]

    # If too many turns, sample proportionally: first 25%, middle 25%, last 50%
    if len(turns) > max_turns:
        n_last   = max(1, max_turns // 2)
        n_first  = max(1, max_turns // 4)
        n_middle = max_turns - n_first - n_last
        mid_start = max(n_first, len(turns) // 2 - n_middle // 2)
        selected = (
            turns[:n_first]
            + turns[mid_start : mid_start + n_middle]
            + turns[-n_last:]
        )[:max_turns]   # hard cap
    else:
        selected = turns

    lines = []
    for turn in selected:
        role   = "YOU" if turn["sender_role"] == "user" else turn["sender"].upper()
        # Truncate very long turns
        text = turn["combined_text"]
        if len(text) > 300:
            text = text[:297] + "..."
        lines.append(f"{role}: {text}")

    return "\n".join(lines)


def build_persona_prompt(
    structured_json: dict,
    rag_context: str,
) -> tuple[str, str]:
    """
    Build the (system_prompt, user_prompt) pair for the persona extraction call.
    """
    meta  = structured_json["meta"]
    stats = structured_json["statistics"]

    user_prompt = PERSONA_USER_PROMPT_TEMPLATE.format(
        recipient_name    = meta["recipient_name"],
        user_alias        = meta["user_alias"],
        recipient_msg_count = stats["recipient"]["message_count"],
        avg_words         = stats["recipient"]["avg_words_per_message"],
        duration_days     = stats["duration_days"],
        top_words         = ", ".join(stats["recipient"]["top_words"][:8]),
        rag_context       = rag_context,
        full_context      = build_full_context(structured_json),
    )

    return PERSONA_SYSTEM_PROMPT, user_prompt

"""
AuraSync Phase 1 — Conversation Structurer
Takes a ParsedConversation and produces the final clean JSON
that Phase 2 (persona extraction) will consume.

Output schema
─────────────
{
  "meta": { ... },
  "messages": [ { ... }, ... ],
  "conversation_turns": [              ← grouped sender turns for RAG chunking
    {
      "turn_index": 0,
      "sender_role": "recipient",
      "messages": [ ... ],
      "combined_text": "...",           ← all messages in turn joined
      "nlp_text": "...",               ← cleaned version for NLP
    },
    ...
  ],
  "statistics": { ... }
}
"""

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .parser import ParsedConversation, Message, clean_text_for_nlp


# ---------------------------------------------------------------------------
# Turn grouping
# ---------------------------------------------------------------------------

@dataclass
class ConversationTurn:
    """
    A consecutive run of messages from the same sender.
    E.g. if the recipient sends 3 messages in a row, that's one turn.
    """
    turn_index: int
    sender_role: str          # "user" | "recipient"
    sender: str
    messages: list[Message] = field(default_factory=list)

    @property
    def combined_text(self) -> str:
        return " ".join(m.text for m in self.messages)

    @property
    def nlp_text(self) -> str:
        return clean_text_for_nlp(self.combined_text)

    @property
    def message_count(self) -> int:
        return len(self.messages)

    def to_dict(self) -> dict:
        return {
            "turn_index": self.turn_index,
            "sender_role": self.sender_role,
            "sender": self.sender,
            "message_count": self.message_count,
            "combined_text": self.combined_text,
            "nlp_text": self.nlp_text,
            "messages": [m.to_dict() for m in self.messages],
        }


def group_into_turns(messages: list[Message]) -> list[ConversationTurn]:
    """Group consecutive messages from the same sender into turns."""
    if not messages:
        return []

    turns: list[ConversationTurn] = []
    current_turn: Optional[ConversationTurn] = None

    for msg in messages:
        if current_turn is None or msg.sender_role != current_turn.sender_role:
            current_turn = ConversationTurn(
                turn_index=len(turns),
                sender_role=msg.sender_role,
                sender=msg.sender,
            )
            turns.append(current_turn)
        current_turn.messages.append(msg)

    return turns


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def compute_statistics(conv: ParsedConversation, turns: list[ConversationTurn]) -> dict:
    """Compute descriptive statistics about the conversation."""
    user_msgs = conv.user_messages
    rec_msgs = conv.recipient_messages

    def avg_words(msgs: list[Message]) -> float:
        if not msgs:
            return 0.0
        return round(sum(m.word_count for m in msgs) / len(msgs), 2)

    def avg_chars(msgs: list[Message]) -> float:
        if not msgs:
            return 0.0
        return round(sum(m.char_count for m in msgs) / len(msgs), 2)

    # Most common words per sender (simple, no stopword removal — Phase 2 handles NLP)
    def top_words(msgs: list[Message], n: int = 10) -> list[str]:
        all_words = " ".join(
            clean_text_for_nlp(m.text) for m in msgs
        ).split()
        # Remove trivial short words
        filtered = [w for w in all_words if len(w) > 2]
        return [w for w, _ in Counter(filtered).most_common(n)]

    # Response gap: avg messages user sends before recipient replies
    def avg_burst_length(turns: list[ConversationTurn], role: str) -> float:
        bursts = [t.message_count for t in turns if t.sender_role == role]
        if not bursts:
            return 0.0
        return round(sum(bursts) / len(bursts), 2)

    start, end = conv.date_range
    duration_days = None
    if start and end:
        duration_days = (end - start).days

    return {
        "total_messages": conv.total_messages,
        "total_turns": len(turns),
        "duration_days": duration_days,
        "user": {
            "message_count": len(user_msgs),
            "avg_words_per_message": avg_words(user_msgs),
            "avg_chars_per_message": avg_chars(user_msgs),
            "avg_burst_length": avg_burst_length(turns, "user"),
            "top_words": top_words(user_msgs),
        },
        "recipient": {
            "message_count": len(rec_msgs),
            "avg_words_per_message": avg_words(rec_msgs),
            "avg_chars_per_message": avg_chars(rec_msgs),
            "avg_burst_length": avg_burst_length(turns, "recipient"),
            "top_words": top_words(rec_msgs),
        },
    }


# ---------------------------------------------------------------------------
# Main structurer
# ---------------------------------------------------------------------------

def structure_conversation(conv: ParsedConversation) -> dict:
    """
    Takes a ParsedConversation and returns the full structured JSON dict
    that is the Phase 1 deliverable.
    """
    turns = group_into_turns(conv.messages)
    stats = compute_statistics(conv, turns)

    return {
        "meta": conv.to_dict()["meta"],
        "statistics": stats,
        "messages": [m.to_dict() for m in conv.messages],
        "conversation_turns": [t.to_dict() for t in turns],
    }


def save_structured_json(data: dict, output_path: str | Path) -> Path:
    """Save the structured conversation dict to a JSON file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    return output_path

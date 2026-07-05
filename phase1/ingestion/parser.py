"""
AuraSync Phase 1 — Chat Parser
Parses WhatsApp .txt exports into structured conversation turns.
Handles both 12-hour and 24-hour time formats, multi-line messages,
and mixed-language / emoji-heavy text.
"""

import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class Message:
    """A single parsed message turn."""
    index: int
    timestamp: datetime
    sender: str                  # raw sender name as it appears in the export
    sender_role: str             # "user" | "recipient"
    text: str
    char_count: int = field(init=False)
    word_count: int = field(init=False)

    def __post_init__(self):
        self.char_count = len(self.text)
        self.word_count = len(self.text.split())

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "timestamp": self.timestamp.isoformat(),
            "sender": self.sender,
            "sender_role": self.sender_role,
            "text": self.text,
            "char_count": self.char_count,
            "word_count": self.word_count,
        }


@dataclass
class ParsedConversation:
    """Full parsed result of one chat export file."""
    user_alias: str                        # the name the user goes by in this chat
    recipient_name: str                    # the other person's name
    messages: list[Message] = field(default_factory=list)
    parse_warnings: list[str] = field(default_factory=list)

    # --- convenience properties ---

    @property
    def total_messages(self) -> int:
        return len(self.messages)

    @property
    def user_messages(self) -> list[Message]:
        return [m for m in self.messages if m.sender_role == "user"]

    @property
    def recipient_messages(self) -> list[Message]:
        return [m for m in self.messages if m.sender_role == "recipient"]

    @property
    def date_range(self) -> tuple[Optional[datetime], Optional[datetime]]:
        if not self.messages:
            return None, None
        return self.messages[0].timestamp, self.messages[-1].timestamp

    def to_dict(self) -> dict:
        start, end = self.date_range
        return {
            "meta": {
                "user_alias": self.user_alias,
                "recipient_name": self.recipient_name,
                "total_messages": self.total_messages,
                "user_message_count": len(self.user_messages),
                "recipient_message_count": len(self.recipient_messages),
                "date_start": start.isoformat() if start else None,
                "date_end": end.isoformat() if end else None,
                "parse_warnings": self.parse_warnings,
            },
            "messages": [m.to_dict() for m in self.messages],
        }


# ---------------------------------------------------------------------------
# Regex patterns — covers the two main WhatsApp export formats
# ---------------------------------------------------------------------------

# Format A:  DD/MM/YYYY, HH:MM AM/PM - Sender: text   (12-hour, common on Android)
# Format B:  DD/MM/YYYY, HH:MM - Sender: text          (24-hour, common on iOS)
# Both use U+202F (narrow no-break space) or regular space before AM/PM

_TIMESTAMP_PATTERN_12H = (
    r"^(\d{1,2}/\d{1,2}/\d{2,4})"   # date
    r",\s+"                           # comma + space
    r"(\d{1,2}:\d{2}(?::\d{2})?"     # time HH:MM or HH:MM:SS
    r"[\u202f\s][APap][Mm])"          # AM/PM (narrow-space or regular space)
    r"\s*-\s+"                        # separator
    r"(.+?):\s"                       # sender name
    r"([\s\S]*)"                      # message body (greedy, captures newlines)
)

_TIMESTAMP_PATTERN_24H = (
    r"^(\d{1,2}/\d{1,2}/\d{2,4})"
    r",\s+"
    r"(\d{1,2}:\d{2}(?::\d{2})?)"    # 24-hour HH:MM or HH:MM:SS
    r"\s*-\s+"
    r"(.+?):\s"
    r"([\s\S]*)"
)

# Compiled versions (MULTILINE so ^ matches start of each line)
_RE_12H = re.compile(_TIMESTAMP_PATTERN_12H, re.MULTILINE)
_RE_24H = re.compile(_TIMESTAMP_PATTERN_24H, re.MULTILINE)

# System messages WhatsApp injects (encryption notice, group events, etc.)
_SYSTEM_MESSAGE_PATTERNS = [
    re.compile(p, re.IGNORECASE) for p in [
        r"messages and calls are end-to-end encrypted",
        r"created group",
        r"added .+",
        r"removed .+",
        r"changed the subject",
        r"changed this group",
        r"left",
        r"your security code",
        r"missed (voice|video) call",
        r"<media omitted>",
        r"this message was deleted",
        r"you deleted this message",
    ]
]

# Aliases WhatsApp uses for the chat owner in some locales
_YOU_ALIASES = {"you", "я", "tu", "tú", "ich", "moi"}


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _parse_timestamp(date_str: str, time_str: str) -> datetime:
    """Try multiple date/time format combinations robustly."""
    time_str_clean = time_str.replace("\u202f", " ").strip()

    formats_12h = [
        "%d/%m/%Y %I:%M %p",
        "%d/%m/%Y %I:%M:%S %p",
        "%m/%d/%Y %I:%M %p",
        "%m/%d/%Y %I:%M:%S %p",
        "%d/%m/%y %I:%M %p",
        "%m/%d/%y %I:%M %p",
    ]
    formats_24h = [
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y %H:%M:%S",
        "%m/%d/%Y %H:%M",
        "%d/%m/%y %H:%M",
        "%m/%d/%y %H:%M",
    ]

    combined = f"{date_str} {time_str_clean}"
    all_formats = formats_12h + formats_24h

    for fmt in all_formats:
        try:
            return datetime.strptime(combined, fmt)
        except ValueError:
            continue

    raise ValueError(f"Cannot parse timestamp: '{combined}'")


def _is_system_message(text: str) -> bool:
    return any(p.search(text) for p in _SYSTEM_MESSAGE_PATTERNS)


def _normalise_text(text: str) -> str:
    """Light normalisation: strip leading/trailing whitespace, collapse internal newlines."""
    # Collapse multiple consecutive newlines into a single space
    text = re.sub(r"\n+", " ", text)
    # Collapse multiple spaces
    text = re.sub(r"  +", " ", text)
    return text.strip()


def _detect_user_alias(senders: list[str]) -> str:
    """
    Heuristic: WhatsApp marks the chat owner as 'You' (or locale equivalent).
    Falls back to the sender with fewer unique names if 'You' isn't present.
    """
    for s in senders:
        if s.lower() in _YOU_ALIASES:
            return s
    # If no 'You' alias, return most common sender as a best-guess (unusual case)
    from collections import Counter
    counts = Counter(senders)
    return counts.most_common(1)[0][0]


# ---------------------------------------------------------------------------
# Core parsing logic
# ---------------------------------------------------------------------------

def _split_into_raw_entries(raw_text: str) -> list[tuple[str, str, str, str]]:
    """
    Split the raw file text into (date, time, sender, body) tuples.
    Handles multi-line messages by collecting continuation lines.
    Returns list of (date_str, time_str, sender, body).
    """
    entries = []
    current_entry = None

    for line in raw_text.splitlines():
        # Try matching 12-hour format first, then 24-hour
        match = _RE_12H.match(line) or _RE_24H.match(line)

        if match:
            # Save previous entry before starting a new one
            if current_entry:
                entries.append(current_entry)
            date_str, time_str, sender, body = match.groups()
            current_entry = (date_str.strip(), time_str.strip(), sender.strip(), body)
        else:
            # Continuation of a multi-line message
            if current_entry:
                d, t, s, b = current_entry
                current_entry = (d, t, s, b + "\n" + line)
            # Lines before any message (file header) are silently dropped

    if current_entry:
        entries.append(current_entry)

    return entries


def parse_chat(
    file_path: str | Path,
    user_alias: Optional[str] = None,
    recipient_name: Optional[str] = None,
) -> ParsedConversation:
    """
    Parse a WhatsApp .txt chat export.

    Args:
        file_path:      Path to the exported .txt file.
        user_alias:     The sender name that represents YOU in the chat.
                        If None, auto-detected (works for English exports).
        recipient_name: Override for the recipient's display name.
                        If None, inferred as the non-user sender.

    Returns:
        ParsedConversation with all structured message data.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Chat file not found: {path}")
    if path.suffix.lower() != ".txt":
        raise ValueError(f"Expected a .txt file, got: {path.suffix}")

    raw_text = path.read_text(encoding="utf-8", errors="replace")
    warnings: list[str] = []

    raw_entries = _split_into_raw_entries(raw_text)
    if not raw_entries:
        raise ValueError("No parseable messages found. Check the file format.")

    # Collect all unique sender names for alias detection
    all_senders = [e[2] for e in raw_entries]

    # Determine user alias
    detected_alias = _detect_user_alias(all_senders)
    if user_alias is None:
        user_alias = detected_alias
        if detected_alias.lower() not in _YOU_ALIASES:
            warnings.append(
                f"Could not find 'You' alias. Guessed user as '{detected_alias}'. "
                "Pass user_alias= explicitly if this is wrong."
            )

    # Determine recipient name (first sender that isn't the user)
    if recipient_name is None:
        others = [s for s in all_senders if s.lower() != user_alias.lower()]
        if not others:
            raise ValueError("All messages appear to be from the same sender. Check user_alias.")
        from collections import Counter
        recipient_name = Counter(others).most_common(1)[0][0]

    # Build Message objects
    messages: list[Message] = []
    skipped_system = 0
    skipped_parse_error = 0

    for idx, (date_str, time_str, sender, body) in enumerate(raw_entries):
        body_clean = _normalise_text(body)

        # Skip empty or system messages
        if not body_clean or _is_system_message(body_clean):
            skipped_system += 1
            continue

        try:
            ts = _parse_timestamp(date_str, time_str)
        except ValueError as e:
            skipped_parse_error += 1
            warnings.append(f"Row {idx}: timestamp parse failed — {e}")
            continue

        role = "user" if sender.lower() == user_alias.lower() else "recipient"

        messages.append(Message(
            index=len(messages),
            timestamp=ts,
            sender=sender,
            sender_role=role,
            text=body_clean,
        ))

    if skipped_system:
        warnings.append(f"Skipped {skipped_system} system/empty message(s).")
    if skipped_parse_error:
        warnings.append(f"Skipped {skipped_parse_error} message(s) due to timestamp errors.")
    if not messages:
        raise ValueError("No valid messages after filtering. The file may be empty or malformed.")

    return ParsedConversation(
        user_alias=user_alias,
        recipient_name=recipient_name,
        messages=messages,
        parse_warnings=warnings,
    )


# ---------------------------------------------------------------------------
# Text cleaner (used by downstream phases)
# ---------------------------------------------------------------------------

def clean_text_for_nlp(text: str) -> str:
    """
    Produces a cleaner version of message text suitable for NLP processing.
    - Removes URLs
    - Removes emoji (Unicode symbol ranges)
    - Strips excess punctuation runs
    - Lowercases
    """
    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    # Remove emoji (broad Unicode ranges)
    text = re.sub(
        r"[\U0001F600-\U0001F64F"   # emoticons
        r"\U0001F300-\U0001F5FF"    # symbols & pictographs
        r"\U0001F680-\U0001F6FF"    # transport & map
        r"\U0001F1E0-\U0001F1FF"    # flags
        r"\U00002700-\U000027BF"    # dingbats
        r"\U0001FA00-\U0001FA6F"    # chess / other
        r"\u2600-\u26FF"            # misc symbols
        r"\u2700-\u27BF]+",         # dingbats
        "",
        text,
    )
    # Collapse repeated punctuation (e.g. "!!!" → "!")
    text = re.sub(r"([!?.]){2,}", r"\1", text)
    # Lowercase
    text = text.lower()
    # Final whitespace cleanup
    text = re.sub(r"\s+", " ", text).strip()
    return text

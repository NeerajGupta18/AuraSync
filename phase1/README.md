# AuraSync — Phase 1: Data Ingestion & Parsing

Parses WhatsApp `.txt` chat exports into a clean, structured JSON file
that Phase 2 (persona extraction) will consume.

---

## What this phase produces

For every chat export, Phase 1 outputs one JSON file with this shape:

```
{
  "meta": {
    "user_alias": "You",
    "recipient_name": "Arjun Mehta",
    "total_messages": 42,
    "user_message_count": 20,
    "recipient_message_count": 22,
    "date_start": "2024-01-12T10:23:00",
    "date_end":   "2024-01-16T16:13:00",
    "parse_warnings": []
  },

  "statistics": {
    "total_messages": 42,
    "total_turns": 18,
    "duration_days": 4,
    "user":      { "message_count": 20, "avg_words_per_message": 8.3, "top_words": [...] },
    "recipient": { "message_count": 22, "avg_words_per_message": 11.2, "top_words": [...] }
  },

  "messages": [
    {
      "index": 0,
      "timestamp": "2024-01-12T10:23:00",
      "sender": "You",
      "sender_role": "user",
      "text": "Hey bro what's up",
      "char_count": 18,
      "word_count": 4
    },
    ...
  ],

  "conversation_turns": [
    {
      "turn_index": 0,
      "sender_role": "recipient",
      "sender": "Arjun Mehta",
      "message_count": 3,
      "combined_text": "...",
      "nlp_text": "...",        ← cleaned text for Phase 2 RAG
      "messages": [ ... ]
    },
    ...
  ]
}
```

---

## How to export a WhatsApp chat

1. Open any WhatsApp chat
2. Tap ⋮ (menu) → **More** → **Export chat**
3. Choose **Without media**
4. Save the `.txt` file

---

## Project structure

```
phase1/
├── ingestion/
│   ├── __init__.py        ← public API
│   ├── parser.py          ← regex parser, Message & ParsedConversation models
│   └── structurer.py      ← turn grouping, statistics, JSON output
├── sample_data/
│   └── chat_whatsapp.txt  ← example export for testing
├── tests/
│   └── test_phase1.py     ← 27 unit + integration tests
├── run_phase1.py          ← CLI entrypoint
└── requirements.txt
```

---

## Running Phase 1

```bash
# Basic usage (output goes to output/<filename>.json)
python run_phase1.py --input sample_data/chat_whatsapp.txt

# With preview of first 8 parsed messages
python run_phase1.py --input sample_data/chat_whatsapp.txt --preview

# Specify output path
python run_phase1.py --input chat.txt --output my_output/arjun.json

# Override sender names (useful if your WhatsApp is not in English)
python run_phase1.py --input chat.txt --user "Rahul" --recipient "Priya"
```

---

## Running tests

```bash
# Simple — no dependencies needed
python tests/test_phase1.py

# Or with pytest
pip install pytest
pytest tests/ -v
```

---

## Supported export formats

| Format | Example | Source |
|--------|---------|--------|
| 12-hour AM/PM | `12/01/2024, 10:23 AM - You: text` | Android |
| 24-hour | `12/01/2024, 22:05 - You: text` | iOS |
| With seconds | `12/01/2024, 10:23:45 AM - You: text` | Some locales |
| Narrow no-break space before AM/PM | `10:23 AM` (U+202F) | Some exports |

Multi-line messages and emoji-heavy / mixed-language text are handled automatically.

---

## Phase 2 handoff

The `conversation_turns` array is the key output for Phase 2.
Each turn contains a `nlp_text` field (emoji-stripped, URL-free, lowercased)
that gets chunked and fed into ChromaDB for RAG-based persona extraction.

# AuraSync — Phase 2: Persona Extraction

Takes the Phase 1 JSON, chunks it into ChromaDB, retrieves relevant context
via RAG, calls an LLM, and produces a structured **Cognitive Persona Card**.

---

## Project structure

```
phase2/
├── persona/
│   ├── __init__.py       ← public API
│   ├── config.py         ← .env loader + validation
│   ├── models.py         ← Pydantic PersonaCard schema
│   ├── chunker.py        ← chunking + ChromaDB ingest + RAG retrieval
│   ├── llm_client.py     ← OpenAI / Groq / Gemini wrapper
│   ├── prompts.py        ← all LLM prompt templates
│   ├── extractor.py      ← orchestrator (main pipeline)
│   └── store.py          ← MongoDB + JSON file persistence
├── sample_data/
│   └── chat_whatsapp.json   ← Phase 1 output (your input)
├── tests/
│   └── test_phase2.py    ← 22 tests (no API key needed)
├── .env.example          ← copy to .env and fill in keys
├── run_phase2.py         ← CLI entrypoint
└── requirements.txt
```

---

## Setup

### 1. Create and activate venv (inside phase2/)
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up your API key
```bash
cp .env.example .env
```
Open `.env` and fill in your key. **Recommended for students: use Groq (free)**

**Groq setup** (free at console.groq.com):
```env
OPENAI_API_KEY=gsk_your_groq_key_here
OPENAI_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama3-70b-8192
```

**OpenAI setup:**
```env
OPENAI_API_KEY=sk-your_openai_key_here
LLM_MODEL=gpt-4o-mini
```

### 4. Check config
```bash
python run_phase2.py --check-config
```

### 5. Install MongoDB (optional — used for persistence)
```bash
brew install mongodb-community
brew services start mongodb-community
```
If you skip this, personas are saved to JSON files only.

---

## Running Phase 2

```bash
# Full pipeline (reads Phase 1 JSON → produces Persona Card)
python run_phase2.py --input sample_data/chat_whatsapp.json

# Without MongoDB
python run_phase2.py --input sample_data/chat_whatsapp.json --no-mongo

# List stored personas
python run_phase2.py --list
```

---

## Running tests (no API key needed)

```bash
python tests/test_phase2.py
```

22 tests covering chunking, ChromaDB (in-memory), Pydantic models,
prompt building, and JSON file store — all without calling any LLM API.

---

## Persona Card output

```json
{
  "recipient_name": "Arjun Mehta",
  "confidence": "high",
  "one_line_summary": "Casual cricket-loving CS student who communicates best with empathy and humour.",
  "formality": {
    "level": "casual",
    "uses_slang": true,
    "uses_emoji": true,
    "avg_message_length": "short",
    "preferred_greeting": "Hey bro"
  },
  "emotional": {
    "known_stressors": ["assignment deadlines", "exam pressure"],
    "positive_triggers": ["cricket", "good marks"],
    "current_mood_context": "Currently stressed about college submissions"
  },
  "dos":   ["Use casual language", "Acknowledge their stress", "Reference cricket"],
  "donts": ["Demand things", "Add time pressure", "Use formal language"]
}
```

---

## Phase 3 handoff

The `PersonaCard` object (or its JSON file) is passed directly into Phase 3
(ToM Simulation Engine) which uses it as `State_Recipient` when evaluating
draft messages.

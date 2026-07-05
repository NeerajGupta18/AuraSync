# AuraSync — Phase 3: Theory of Mind Simulation Engine

Takes a draft message and a Persona Card (from Phase 2), runs a
two-state Theory of Mind simulation via LLM, and returns a full
Cognitive Friction Report with alerts, predicted reaction, and
an optimised rewrite.

---

## What Phase 3 does

When you type "Send me your architecture notes immediately", Phase 3:

1. Loads Arjun's Persona Card (built by Phase 2)
2. Builds a two-state prompt:
   - **State_User** = your intent behind the draft
   - **State_Recipient** = Arjun's emotional context, communication style, stressors
3. Tells the LLM to *inhabit Arjun's perspective* and evaluate the message
4. Returns:
   - **Friction score** (0–10) and level (none/low/medium/high/critical)
   - **Alerts** — exact phrases flagged with explanations and alternatives
   - **Predicted reaction** — what Arjun would actually think/feel
   - **Rewritten message** — an optimised version that achieves your intent
   - **Send recommendation** — send / revise / reconsider

---

## Project structure

```
phase3/
├── simulation/
│   ├── __init__.py        ← public API
│   ├── config.py          ← .env loader
│   ├── models.py          ← Pydantic models (SimulationRequest, SimulationResult)
│   ├── prompts.py         ← two-state ToM prompt templates
│   ├── llm_client.py      ← OpenAI / Groq / Gemini wrapper
│   ├── persona_loader.py  ← loads persona from JSON or MongoDB
│   ├── simulator.py       ← main orchestrator (simulate / check_aura)
│   └── formatter.py       ← colour-coded terminal output
├── sample_data/
│   ├── persona_arjun_mehta.json   ← sample Phase 2 output
│   └── batch_drafts.txt           ← sample batch file
├── tests/
│   └── test_phase3.py     ← 25 tests (no API key needed)
├── .env.example           ← copy to .env
├── run_phase3.py          ← CLI entrypoint
└── requirements.txt
```

---

## Setup

### 1. Create and activate venv
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Create .env
```bash
cp .env.example .env
# Fill in your API key — same as Phase 2
```

### 3. Check config
```bash
python run_phase3.py --check-config
```

---

## Running Phase 3

### Single message check
```bash
python run_phase3.py \
  --recipient "Arjun Mehta" \
  --persona sample_data/persona_arjun_mehta.json \
  --draft "Send me your notes immediately"
```

### Interactive mode — type messages one by one
```bash
python run_phase3.py \
  --recipient "Arjun Mehta" \
  --persona sample_data/persona_arjun_mehta.json \
  --interactive
```

### Batch mode — evaluate multiple drafts at once
```bash
python run_phase3.py \
  --recipient "Arjun Mehta" \
  --persona sample_data/persona_arjun_mehta.json \
  --batch sample_data/batch_drafts.txt
```

### With MongoDB (if Phase 2 already stored the persona)
```bash
# No --persona needed — auto-loads from MongoDB
python run_phase3.py --recipient "Arjun Mehta" --draft "Hey can you help?"
```

---

## Running tests (no API key needed)

```bash
python tests/test_phase3.py
```

25 tests covering: config, Pydantic models, prompt builder, persona
loader, simulator helpers, and formatter — all without any LLM call.

---

## Sample output

```
══════════════════════════════════════════════════════════════
  AuraSync — Cognitive Friction Report
══════════════════════════════════════════════════════════════
  Recipient : Arjun Mehta
  Draft     : "Send me your notes immediately"

  Friction  : 8/10  ████████████████████████████████░░░░░░░░  HIGH
  Verdict   : RECONSIDER

  Cognitive Alerts (2)
  ────────────────────────────────────────────────────────────
  1. [HIGH] urgency
     Flagged  : "immediately"
     Why      : Arjun is currently stressed about 3 assignments — this word adds pressure
     Instead  : "when you get a chance"

  2. [MEDIUM] tone
     Flagged  : "Send me"
     Why      : Demanding phrasing with no greeting or empathy
     Instead  : "Hey bro, could you share"

  Predicted reaction
  ────────────────────────────────────────────────────────────
  "Bhai seriously? I'm drowning here and now this. Might just ignore it."

  Emotional impact: Creates resentment and adds to already high stress levels.

  Suggested rewrite
  ────────────────────────────────────────────────────────────
  "Hey bro, I know you're swamped but when you get a chance
   could you share the architecture notes? No rush at all!"
══════════════════════════════════════════════════════════════
```

---

## Phase 4 handoff

The `check_aura()` function in `simulation/simulator.py` is the clean API
that Phase 4 (FastAPI backend) will call. It takes a draft string and
recipient name, returns a `SimulationResult` object, done.

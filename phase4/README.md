# AuraSync — Phase 4: FastAPI Backend

REST API that wraps Phases 1–3 into clean HTTP endpoints.
The React frontend (Phase 5) calls this API.

---

## Endpoints

| Method | Path | What it does |
|--------|------|-------------|
| GET | `/` | Health check |
| GET | `/health` | Health check |
| POST | `/personas/upload` | Upload .txt chat export → extract + store persona |
| GET | `/personas` | List all stored personas |
| GET | `/personas/{name}` | Get full Persona Card |
| DELETE | `/personas/{name}` | Delete a persona |
| POST | `/simulate` | Run ToM simulation on a draft message |
| GET | `/simulate/history/{name}` | List past simulations for a recipient |

Full interactive docs at **http://localhost:8000/docs** once running.

---

## Structure

```
phase4/
├── api/
│   ├── __init__.py
│   ├── app.py           ← FastAPI app factory, CORS, routers
│   ├── config.py        ← .env loader
│   ├── schemas.py       ← Pydantic request/response models
│   ├── llm_client.py    ← LLM wrapper (OpenAI/Groq/Gemini)
│   └── routers/
│       ├── __init__.py
│       ├── personas.py  ← /personas endpoints
│       └── simulate.py  ← /simulate endpoints
├── sample_data/
│   └── persona_arjun_mehta.json
├── tests/
│   └── test_phase4.py   ← 17 tests (mocked — no API key needed)
├── .env.example
├── run_phase4.py        ← server entrypoint
└── requirements.txt
```

---

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill in your API key (same as Phase 2/3)
```

## Running

```bash
# Start the server
python run_phase4.py

# Validate config first
python run_phase4.py --check-config

# Custom port
python run_phase4.py --port 9000
```

Server starts at **http://localhost:8000**
Swagger UI at **http://localhost:8000/docs**

## Testing (no API key needed)

```bash
python tests/test_phase4.py
```

## Example API calls

```bash
# Health check
curl http://localhost:8000/health

# Upload a chat (replace with your real .txt file)
curl -X POST http://localhost:8000/personas/upload \
  -F "file=@sample_data/my_chat.txt" \
  -F "user_alias=You"

# List personas
curl http://localhost:8000/personas

# Run a simulation
curl -X POST http://localhost:8000/simulate \
  -H "Content-Type: application/json" \
  -d '{"draft_message": "Send me your notes immediately", "recipient_name": "Arjun Mehta"}'

# Simulation history
curl http://localhost:8000/simulate/history/Arjun%20Mehta
```

# 🧠 AuraSync: LLM-powered Cognitive Persona Extraction & Conversational AI

<div align="center">

### 💬 Theory of Mind-Driven Framework for Predictive Conversational Modelling in Instant Messaging

![PYTHON](https://img.shields.io/badge/PYTHON-3.12-blue?style=flat-square&logo=python)
![FASTAPI](https://img.shields.io/badge/FASTAPI-0.110-009688?style=flat-square&logo=fastapi)
![REACT](https://img.shields.io/badge/REACT-18-61DAFB?style=flat-square&logo=react)
![CHROMADB](https://img.shields.io/badge/CHROMADB-0.5-orange?style=flat-square)
![MONGODB](https://img.shields.io/badge/MONGODB-7.0-47A248?style=flat-square&logo=mongodb)
![LLM](https://img.shields.io/badge/LLM-Llama--3_70B-purple?style=flat-square)
![STATUS](https://img.shields.io/badge/STATUS-COMPLETED-brightgreen?style=flat-square)

</div>

---

## 📌 Overview

**AuraSync** is a full-stack AI system that predicts how your message will land **before you send it**.

Most writing tools fix the sender's text in isolation — they check grammar, soften aggressive tone, suggest rephrasing. None of them know anything about the person on the other end. AuraSync takes a completely different approach: it reads through your actual WhatsApp conversation history, builds a structured **Cognitive Persona Card** of the recipient, and evaluates any draft message against that profile using a **Theory of Mind simulation**.

The output is a **friction score from 0–10**, phrase-level cognitive alerts, a predicted reaction in the recipient's voice, and an optimised rewrite — all delivered through a clean React web application backed by a FastAPI server.

It combines:

- 🧬 **Cognitive Psychology** (Theory of Mind, False Belief Detection)
- 🔍 **Retrieval-Augmented Generation** (ChromaDB + LLM)
- ⚡ **Real-time Simulation** (Two-state prompt architecture)
- 🌐 **Full-Stack Deployment** (FastAPI REST + React 18 SPA)

---

## 🏗️ System Architecture

AuraSync runs as a **sequential 5-phase pipeline**. Each phase produces a structured output consumed by the next.

```
WhatsApp .txt Export
        │
        ▼
┌─────────────────────┐
│  Phase 1            │  ← regex · dataclass · datetime
│  Chat Parser        │    Parses raw .txt → structured JSON
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Phase 2            │  ← ChromaDB · all-MiniLM-L6-v2 · LLM · Pydantic
│  Persona Extraction │    RAG pipeline → Cognitive Persona Card
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Phase 3            │  ← Two-state prompt · LLM T=0.4 · Pydantic
│  ToM Simulation     │    State_User vs State_Recipient → friction report
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Phase 4            │  ← FastAPI · Uvicorn · CORS · MongoDB
│  REST Backend       │    Exposes full pipeline over HTTP
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Phase 5            │  ← React 18 · Vite · React Router 6
│  React Web App      │    4-page SPA — Upload, Personas, Compose
└────────┬────────────┘
         │
         ▼
  Friction Report in Browser
```

---

## 🔬 Workflow

### 🗂️ Phase 1 — WhatsApp Chat Parsing

- Two compiled regex patterns handle Android (12h AM/PM) and iOS (24h) timestamp formats
- Extracts 4 groups per line: date · time · sender name · message body
- Multi-line messages handled by appending non-matching lines to previous entry
- Dual text output: `raw_text` (preserves emoji/slang) + `nlp_text` (cleaned for embedding)
- Consecutive same-sender messages grouped into `ConversationTurn` objects

### 🧬 Phase 2 — Cognitive Persona Extraction (RAG)

- Chunks conversation turns into 400-word windows with 50-word overlap
- Indexes into **ChromaDB** using `all-MiniLM-L6-v2` → 384-dimensional embeddings (fully local)
- Issues **10 semantic queries** across psychological dimensions (stress, affect, interests, conflict, register...)
- Retrieves top-6 chunks per query by cosine similarity → deduplicates → assembles in turn order
- Submits context to LLM at **T=0.2** with strict JSON schema → validated via Pydantic
- Writes result to MongoDB + local JSON file

**Cognitive Persona Card fields extracted:**

| Field | Description |
|---|---|
| `FORMALITY` | very_casual · casual · neutral · formal · very_formal |
| `EMOJI USE` | yes / no |
| `SLANG` | yes / no |
| `MSG LENGTH` | short · medium · long |
| `INTERESTS` | Recurring topics from conversation history |
| `STRESSORS` | Known pressure points (deadlines, health, delays) |
| `POSITIVE TRIGGERS` | What generates warm responses |
| `CURRENT MOOD` | Inferred emotional state from recent messages |
| `DO` | Recommended communication actions |
| `AVOID` | Patterns that cause friction or irritation |
| `FALSE BELIEF FLAGS` | Context the recipient likely does NOT know |

### 🧠 Phase 3 — Theory of Mind Simulation Engine

The core intellectual contribution of AuraSync. Frames message evaluation as a **relational problem** rather than a text quality assessment.

**Two-state architecture:**

```
State_User                    State_Recipient
─────────────────────────     ────────────────────────────────
The sender's intent           The recipient's belief state
Captured in draft text        Loaded from Cognitive Persona Card
What sender wants to achieve  How recipient processes messages
Assumptions about shared      Emotional context, knowledge gaps,
context                       stressors, communication style
        │                              │
        └──────────┬───────────────────┘
                   ▼
          Gap Analysis (LLM T=0.4)
          Inhabits State_Recipient to evaluate draft
                   │
                   ▼
        ┌──────────────────────┐
        │  friction_score 0–10 │
        │  friction_level      │
        │  alerts[]            │
        │  predicted_reaction  │
        │  knowledge_gap_flags │
        │  rewritten_message   │
        │  send_recommendation │
        └──────────────────────┘
```

**False Belief Detection** — operationalises the Wimmer-Perner False Belief task. Surfaces KnowledgeMap gaps into the simulation prompt so the model explicitly knows what the recipient does NOT know, rather than relying on inference alone.

### 🔌 Phase 4 — FastAPI REST Backend

| Endpoint | Method | Description |
|---|---|---|
| `/personas/upload` | POST | Upload .txt → triggers Phase 1 + 2 |
| `/personas` | GET | List all stored Persona Cards |
| `/personas/{name}` | GET | Full Persona Card by recipient name |
| `/personas/{name}` | DELETE | Remove a Persona Card |
| `/simulate` | POST | Run ToM simulation → friction report |
| `/simulate/history/{name}` | GET | Past simulation results |
| `/docs` | GET | Auto-generated Swagger UI |

- CORS configured for React frontend on port 3000
- Storage paths resolve relative to source file (no CWD issues)
- Phase 1 ingestion bundled inside Phase 4 directory (self-contained)

### 🌐 Phase 5 — React Web Application

Four pages covering the full user workflow:

| Page | Description |
|---|---|
| **Home** | Theory of Mind explainer, 4-step workflow, key stats |
| **Upload Chat** | Drag-and-drop .txt export → builds Persona Card |
| **Personas** | Expandable Cognitive Persona Cards with full profile |
| **Compose** | Multi-turn drafting thread — Check Aura → result cards |

- Sticky header + persona bar + scrollable history + sticky bottom composer
- Each Check Aura call **appends** a result card without clearing previous ones
- "Tweak this rewrite" prefills the draft box with the optimised message
- Vite dev server proxies `/api/*` → FastAPI

---

## 📊 Evaluation Results

| Metric | Result |
|---|---|
| Pearson Correlation (system vs human friction ratings) | **r = 0.84** |
| Evaluation dataset | 467 messages · 999 days |
| Persona extraction — Formality accuracy | 4.3 / 5 |
| Persona extraction — Communication Style | 4.2 / 5 |
| Persona extraction — Interests | 4.1 / 5 |
| Persona extraction — Emotional Profile | 3.9 / 5 |
| Persona extraction — Knowledge Map | 3.4 / 5 |
| Phase 2 extraction time | 20–35 seconds |
| Phase 3 simulation time per message | 3–6 seconds |
| Peak memory (Phase 2) | ~380 MB |
| GPU required | ❌ None — CPU only |

**Friction score scale:**

| Level | Score | Recommendation |
|---|---|---|
| None | 0 | Send immediately |
| Low | 1–2 | Safe to send |
| Medium | 3–5 | Minor revision advised |
| High | 6–7 | Revise before sending |
| Critical | 8–10 | Reconsider entirely |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| LLM | Llama-3 70B via Groq API (OpenAI-compatible endpoint) |
| Vector Store | ChromaDB 0.5 |
| Embeddings | all-MiniLM-L6-v2 (384-dim, runs locally) |
| Database | MongoDB 7.0 |
| Backend | FastAPI + Uvicorn |
| Validation | Pydantic v2 |
| Frontend | React 18 + Vite 5.2 + React Router 6 |
| Dev Environment | macOS Apple M3 |

---

## 🚀 Setup & Run

### Prerequisites

- Python 3.12+
- Node.js 18+
- MongoDB running locally
- Groq API key → [console.groq.com](https://console.groq.com)

### Phase 1 & 2 — Parser + Persona Extraction

```bash
cd phase2
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

Create `.env` in `phase2/`:
```env
OPENAI_API_KEY=gsk_your_groq_key_here
OPENAI_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama3-70b-8192
```

```bash
python run_phase2.py --input sample_data/chat_whatsapp.json
```

### Phase 4 — FastAPI Backend

```bash
cd phase4
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python run_phase4.py
# API running at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### Phase 5 — React Frontend

```bash
cd phase5
npm install
npm run dev
# App running at http://localhost:3000
```

---

## 📁 Project Structure

```
AuraSync/
├── phase1/              # WhatsApp chat parser
│   ├── parser.py        # Regex engine + text processing
│   ├── structurer.py    # Turn grouping + statistics
│   └── run_phase1.py    # CLI entry point
│
├── phase2/              # Persona extraction pipeline
│   ├── chunker.py       # Overlapping word windows
│   ├── embedder.py      # ChromaDB indexing
│   ├── retriever.py     # 10-query RAG retrieval
│   ├── extractor.py     # LLM extraction + Pydantic validation
│   └── run_phase2.py
│
├── phase3/              # Theory of Mind simulation
│   ├── simulator.py     # Two-state prompt architecture
│   ├── prompts.py       # System + user prompt templates
│   └── run_phase3.py
│
├── phase4/              # FastAPI REST backend
│   ├── routers/
│   │   ├── personas.py  # Upload, list, get, delete
│   │   └── simulate.py  # Simulate + history
│   ├── ingestion/       # Phase 1+2 bundled (self-contained)
│   └── run_phase4.py
│
└── phase5/              # React SPA
    ├── src/
    │   ├── pages/       # HomePage, ComposePage, PersonasPage, UploadPage
    │   ├── components/  # FrictionMeter, AlertCard, RewriteCard, Spinner
    │   └── api/         # client.js — Fetch API wrapper
    └── vite.config.js
```

---

## 👥 Team

| Name | PRN | Phase Ownership |
|---|---|---|
| Neeraj Gupta | 1032232796 | Phase 1 (Parser) + Phase 2 (Persona Extraction) |
| Krishna Renuse | 1032232790 | Phase 3 (Theory of Mind Simulation Engine) |
| Soham Satpute | 1032232863 | Phase 4 (FastAPI REST Backend) |
| Pratiyush Sharma | 1032232854 | Phase 5 (React Web Application) |

**Guide:** Prof. Suja Panickar
**Institution:** MIT World Peace University, Pune
**Subject:** Cognitive Computing and NLP Processing

---

## 📚 Key References

- Premack & Woodruff (1978) — Theory of Mind
- Wimmer & Perner (1983) — False Belief experiments
- Lewis et al. (2020) — Retrieval-Augmented Generation
- Rabinowitz et al. (2018) — Machine Theory of Mind (ToMnet)
- Chen et al. (2024) — ToM evaluation in LLMs (ACL 2024)
- Asai et al. (2024) — Self-RAG (ICLR 2024)

---

<div align="center">

**Built for the CCNLP course · MIT World Peace University · 2025–2026**

</div>

<p align="center"><img src="web/public/icon-512.png" width="96" alt="AuraSync logo" /></p>

<h1 align="center">🧠 AuraSync — Theory of Mind Message Checker</h1>

<p align="center"><em>Know how your message will land before you hit send.</em></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React_18-TypeScript-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React 18 + TypeScript" />
  <img src="https://img.shields.io/badge/Three.js-R3F-000000?style=for-the-badge&logo=threedotjs&logoColor=white" alt="Three.js + React Three Fiber" />
  <img src="https://img.shields.io/badge/PostgreSQL-Neon-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL (Neon)" />
  <img src="https://img.shields.io/badge/ChromaDB-RAG-FF6F00?style=for-the-badge" alt="ChromaDB" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/AI-Groq_gpt--oss--120b-F55036?style=for-the-badge" alt="AI: Groq gpt-oss-120b" />
  <img src="https://img.shields.io/badge/Tests-pytest_+_browser-2EA44F?style=for-the-badge&logo=pytest&logoColor=white" alt="pytest + browser walk-through" />
  <img src="https://img.shields.io/badge/Deploy-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Deploy: Vercel" />
  <img src="https://img.shields.io/badge/Apps-Web_|_Android-3DDC84?style=for-the-badge&logo=android&logoColor=white" alt="Apps: Web and Android" />
  <img src="https://img.shields.io/badge/STATUS-LIVE-brightgreen?style=for-the-badge" alt="Status: live" />
</p>

<p align="center">
  🌐 <a href="https://aura-sync-sage.vercel.app">aura-sync-sage.vercel.app</a> &nbsp;·&nbsp;
  🎮 <a href="https://aura-sync-sage.vercel.app/try">Try it with a demo persona</a> &nbsp;·&nbsp;
  📱 <a href="https://github.com/NeerajGupta18/AuraSync/releases/latest/download/aurasync.apk">Download the Android APK</a>
</p>

---

## 📌 Overview

**AuraSync** predicts how a message will land **before you send it**.

Most writing tools fix the sender's text on its own: grammar, tone, rephrasing. None of them know anything about the person on the other end. AuraSync reads your WhatsApp chat history with someone, builds a **Cognitive Persona Card** of that person, and then checks any draft against that card with a **Theory of Mind simulation**.

For each draft you get a **friction score from 0 to 10**, phrase-level alerts, a predicted reaction in the recipient's voice, the things they probably don't know yet, and an improved rewrite.

It started as a five-phase Python pipeline for the CCNLP course. **v2** turns it into a live product: a web app on Vercel with accounts and a 3D landing page, plus an Android app.

<p align="center"><img src="docs/live-landing.png" width="800" alt="AuraSync landing page with the 3D scene" /></p>

---

## ✅ What's built

**Live app (v2)**

| # | Module | What it does | Code |
|---|---|---|---|
| 1 | 🚀 **Live backend** | FastAPI on Vercel with Postgres (Neon): accounts, persona upload, Theory of Mind simulation and history. It imports the Phase 1 parser and the Phase 2 prompts, RAG queries and `PersonaCard` model directly | `server/` |
| 2 | 🎨 **Web app** | React + TypeScript + Vite + Tailwind, with an interactive **3D landing page** (Three.js / React Three Fiber), a CSS 3D persona flip card, and Upload, Personas, Compose and Settings screens | `web/` |
| 3 | 🎮 **Try without an account** | Demo personas built from made-up chats, open to anyone at `/try` | `server/demo.py` · `web/public/demo-chats/` |
| 4 | 🔒 **Privacy controls** | Chats processed in memory and never stored, contact details removed before AI calls, data export and account deletion | `server/pipeline.py` · `web/src/pages/Settings.tsx` |
| 5 | 📱 **Android app** | Capacitor app that opens the live site, built and published by GitHub Actions, with a QR download section on the website | `android-app/` |

**Original pipeline (v1, unchanged)**

| # | Phase | What it does | Code |
|---|---|---|---|
| 1 | 🗂️ **Chat parser** | Turns a WhatsApp `.txt` export (Android 12h and iOS 24h formats) into structured JSON turns | `phase1/ingestion/` |
| 2 | 🧬 **Persona extraction (RAG)** | Chunks the chat into ChromaDB, runs a set of psychology-based queries, and has the LLM fill a validated Persona Card | `phase2/persona/` |
| 3 | 🧠 **Theory of Mind simulation** | Compares the sender's intent with the recipient's belief state and returns a friction report | `phase3/simulation/` |
| 4 | 🔌 **REST backend** | FastAPI app that wraps phases 1 to 3, stores personas and keeps simulation history | `phase4/api/` |
| 5 | 🌐 **Web app** | React 18 + Vite single-page app: Home, Upload Chat, Personas and Compose | `phase5/src/` |

Each phase has its own `README.md`, `requirements.txt` and test suite (phases 1 to 4).

---

## 📸 Screens

<p align="center">
  <img src="docs/live-persona.png" width="720" alt="A persona card and a checked draft in the live app" />
</p>

---

## 📱 Android app

- **Download:** scan the QR code in the **Get the app** section of the website, or get the [latest APK](https://github.com/NeerajGupta18/AuraSync/releases/latest/download/aurasync.apk) directly. It uses the same account and personas as the website.
- **How it works:** the app is a Capacitor shell that loads the live site, so every web deploy updates the app without a new APK.
- **Builds:** the **Android app** workflow builds the APK and publishes it as the latest GitHub release whenever `android-app/` changes on `main`. The APK is debug-signed. A repository variable `APP_URL` changes the site the app opens.
- **QR link:** `/get-app/android` always redirects to the newest APK, so the QR code on the site never changes.
- **iPhone:** open the site in Safari, tap Share, then **Add to Home Screen**. The site ships a web app manifest and icons.

---

## 🔒 Privacy and security

- Uploaded chats are processed in memory and **never stored**. Only the persona card is saved.
- Phone numbers, emails and links are removed before any text is sent to the AI.
- Each account sees only its own personas and history.
- Passwords are hashed with scrypt, and sessions use HTTP-only cookies.
- Settings lets you **export your data** or **delete your account** with everything in it.
- Uploading a chat needs an account and a ticked consent box, and files are capped at 2 MB.
- After 8 failed logins in 15 minutes, sign-in for that email pauses for 15 minutes, and change requests must carry the app's own header, which blocks cross-site form posts.

---

## 🏗️ System architecture

The live app (`server/` + `web/`) runs phases 1 and 2 in the cloud and checks drafts in one FastAPI function. Phase 2 retrieval uses TF-IDF cosine similarity there instead of ChromaDB embeddings, so it fits a serverless function.

The original pipeline runs as a **sequential 5-phase pipeline**. Each phase produces a structured output that the next one reads.

```
WhatsApp .txt export
        │
        ▼
┌─────────────────────┐
│  Phase 1            │  regex · dataclasses · datetime
│  Chat parser        │  raw .txt → structured JSON
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Phase 2            │  ChromaDB · all-MiniLM-L6-v2 · LLM · Pydantic
│  Persona extraction │  RAG pipeline → Cognitive Persona Card
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Phase 3            │  two-state prompt · LLM (T = 0.4) · Pydantic
│  ToM simulation     │  State_User vs State_Recipient → friction report
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Phase 4            │  FastAPI · Uvicorn · CORS · MongoDB
│  REST backend       │  whole pipeline over HTTP
└────────┬────────────┘
         ▼
┌─────────────────────┐
│  Phase 5            │  React 18 · Vite · React Router 6
│  Web app            │  Upload → Personas → Compose
└─────────────────────┘
```

---

## 🔬 How each phase works

### 🗂️ Phase 1 — WhatsApp chat parsing

- Two compiled regex patterns handle Android (12h AM/PM) and iOS (24h) timestamps
- Pulls out date, time, sender and message body from each line
- Lines that don't match are appended to the previous message, so multi-line messages stay whole
- Keeps two versions of every message: `raw_text` (emoji and slang intact) and `nlp_text` (cleaned for embedding)
- Groups back-to-back messages from the same sender into conversation turns

### 🧬 Phase 2 — Cognitive Persona extraction (RAG)

- Splits turns into 400-word windows with a 50-word overlap (`CHUNK_SIZE`, `CHUNK_OVERLAP`)
- Indexes them in **ChromaDB** with `all-MiniLM-L6-v2` embeddings, which run locally with no API key
- Runs a fixed set of RAG queries across psychological dimensions (stress, affect, interests, conflict, register and more)
- Sends the retrieved context to the LLM with a strict JSON schema, validated by Pydantic
- Saves the card to MongoDB and to a local JSON file (`--no-mongo` skips MongoDB)

**Persona Card fields:**

| Field | Description |
|---|---|
| `FORMALITY` | very_casual · casual · neutral · formal · very_formal |
| `EMOJI USE` | yes / no |
| `SLANG` | yes / no |
| `MSG LENGTH` | short · medium · long |
| `INTERESTS` | Recurring topics in the chat history |
| `STRESSORS` | Known pressure points (deadlines, health, delays) |
| `POSITIVE TRIGGERS` | What gets warm responses |
| `CURRENT MOOD` | Emotional state inferred from recent messages |
| `DO` | Recommended ways to communicate |
| `AVOID` | Patterns that cause friction |
| `FALSE BELIEF FLAGS` | Context the recipient probably does **not** know |

### 🧠 Phase 3 — Theory of Mind simulation engine

The core idea of AuraSync: judge a message as a **relationship problem**, not a text-quality problem.

```
State_User                      State_Recipient
──────────────────────────      ─────────────────────────────────
What the sender means           What the recipient believes
(from the draft)                (from the Persona Card)
        │                                │
        └───────────────┬────────────────┘
                        ▼
            Gap analysis (LLM, T = 0.4)
                        ▼
        ┌────────────────────────────┐
        │  friction_score 0–10       │
        │  friction_level            │
        │  alerts[]                  │
        │  predicted_reaction        │
        │  knowledge_gap_flags       │
        │  rewritten_message         │
        │  send_recommendation       │
        └────────────────────────────┘
```

**False belief detection** follows the Wimmer–Perner false-belief task: the gaps in the recipient's knowledge are put into the prompt directly, so the model knows what they don't know instead of guessing.

### 🔌 Phase 4 — FastAPI backend

| Endpoint | Method | Description |
|---|---|---|
| `/` , `/health` | GET | Health check |
| `/personas/upload` | POST | Upload a `.txt` export → runs phases 1 and 2 |
| `/personas` | GET | List stored Persona Cards |
| `/personas/{recipient_name}` | GET | Full Persona Card |
| `/personas/{recipient_name}` | DELETE | Remove a Persona Card |
| `/simulate` | POST | Run the ToM simulation → friction report |
| `/simulate/history/{recipient_name}` | GET | Past simulation results |
| `/docs` | GET | Swagger UI |

- CORS is set up for the React app on port 3000
- Phase 1 parsing is bundled in `phase4/ingestion/`, so the backend is self-contained

### 🌐 Phase 5 — React web app

| Page | What it does |
|---|---|
| **Home** | Theory of Mind explainer and the 4-step workflow |
| **Upload Chat** | Drag and drop a `.txt` export to build a Persona Card |
| **Personas** | Expandable Persona Cards with the full profile |
| **Compose** | Drafting thread: **Check Aura** adds a result card each time |

- Components: `FrictionMeter`, `AlertCard`, `RewriteCard`, `Spinner`
- "Tweak this rewrite" puts the improved message back in the draft box
- The Vite dev server proxies `/api/*` to FastAPI on port 8000

---

## 📊 Evaluation results

From the project's evaluation for the CCNLP course.

| Metric | Result |
|---|---|
| Pearson correlation (system vs human friction ratings) | **r = 0.84** |
| Evaluation dataset | 467 messages · 999 days |
| Persona extraction — Formality | 4.3 / 5 |
| Persona extraction — Communication style | 4.2 / 5 |
| Persona extraction — Interests | 4.1 / 5 |
| Persona extraction — Emotional profile | 3.9 / 5 |
| Persona extraction — Knowledge map | 3.4 / 5 |
| Phase 2 extraction time | 20–35 s |
| Phase 3 simulation time per message | 3–6 s |
| Peak memory (Phase 2) | ~380 MB |
| GPU required | ❌ None, CPU only |

**Friction scale:**

| Level | Score | Recommendation |
|---|---|---|
| None | 0 | Send now |
| Low | 1–2 | Safe to send |
| Medium | 3–5 | Small revision advised |
| High | 6–7 | Revise before sending |
| Critical | 8–10 | Rethink it |

---

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 · TypeScript |
| LLM | Live app: Groq, default `openai/gpt-oss-120b` (`LLM_MODEL`). Pipeline: any OpenAI-compatible API through the `openai` SDK (default `gpt-4o-mini`; the Phase 4 example uses Llama 3 70B on Groq) |
| Retrieval | Live app: TF-IDF cosine similarity · Pipeline: ChromaDB (≥ 0.5, on disk) |
| Embeddings | all-MiniLM-L6-v2 (384-dim, local) |
| Database | Live app: PostgreSQL on Neon (psycopg 3) · Pipeline: MongoDB |
| Backend | FastAPI + Uvicorn |
| Validation | Pydantic v2 |
| Frontend | Live app: React 18 + TypeScript + Vite + Tailwind 4 + Three.js / React Three Fiber · Pipeline: React 18 + Vite 5 + React Router 6 |
| Mobile | Capacitor 7 (Android) |
| Hosting | Vercel (web app on the CDN, FastAPI as a Python function) |
| Tests | pytest (+ httpx for the API) · browser walk-through · GitHub Actions |

---

## 1. Quick start

### Live app (v2)

You need Python 3.12+, Node.js 20+, a Postgres database and a Groq API key.

```bash
pip install ".[dev]"
cp .env.example .env            # DATABASE_URL, AUTH_SECRET, GROQ_API_KEY
(cd web && npm install && npm run build)
uvicorn server.main:app --reload    # open http://localhost:8000
```

For frontend work, run `npm run dev` in `web/` too; it forwards `/api` to port 8000.

### Deploy on Vercel

Import the repository, set `DATABASE_URL`, `AUTH_SECRET` and `GROQ_API_KEY`, and deploy. `vercel.json` builds the web app, and `pyproject.toml` points Vercel at `server.main:app`.

### Original pipeline (v1)

#### Prerequisites

- Python 3.12+
- Node.js 18+
- MongoDB running locally (optional for the CLI with `--no-mongo`)
- An API key for an OpenAI-compatible LLM, such as Groq

#### Phase 1 — Parse a chat

```bash
cd phase1
python run_phase1.py --input sample_data/chat_whatsapp.txt
```

#### Phase 2 — Build a Persona Card

```bash
cd phase2
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # add your key, model and MongoDB settings
python run_phase2.py --input sample_data/chat_whatsapp.json
```

#### Phase 3 — Check a draft from the command line

```bash
cd phase3
pip install -r requirements.txt
cp .env.example .env
python run_phase3.py --recipient "Arjun Mehta" --interactive
python run_phase3.py --recipient "Arjun Mehta" --batch sample_data/batch_drafts.txt
```

#### Phase 4 — Start the API

```bash
cd phase4
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run_phase4.py
# API:     http://localhost:8000
# Swagger: http://localhost:8000/docs
```

#### Phase 5 — Start the web app

```bash
cd phase5
npm install
npm run dev
# App: http://localhost:3000
```

---

## 2. Environment variables

**Live app** (`.env` at the repo root, and the same names in Vercel):

| Variable | What it is |
|---|---|
| `DATABASE_URL` | Postgres connection string, e.g. Neon with `sslmode=require` |
| `AUTH_SECRET` | Any long random text, e.g. `openssl rand -base64 32` |
| `GROQ_API_KEY` | Groq API key |
| `LLM_MODEL` | `openai/gpt-oss-120b` (default) |

**Original pipeline** (each phase's own `.env`):

| Variable | Used in | Example |
|---|---|---|
| `OPENAI_API_KEY` | 2, 3, 4 | your OpenAI or Groq key |
| `OPENAI_BASE_URL` | 2, 3, 4 | `https://api.groq.com/openai/v1` for Groq |
| `LLM_MODEL` | 2, 3, 4 | `gpt-4o-mini` (default) |
| `MONGODB_URI` / `MONGODB_DB` | 2, 3, 4 | `mongodb://localhost:27017` / `aurasync` |
| `CHROMA_MODE` / `CHROMA_PATH` | 2, 4 | `disk` / `./chroma_store` |
| `SIM_TEMPERATURE` | 3, 4 | `0.4` |
| `FRICTION_THRESHOLD` | 4 | `6` |
| `HOST` / `PORT` / `RELOAD` | 4 | `0.0.0.0` / `8000` / `true` |

Copy each phase's `.env.example` to `.env`. Never commit `.env`.

---

## 3. Tests

**Live app:** `pytest` runs 10 API tests in `server/tests/` (demo personas, accounts and lockout, private personas, redaction, export and deletion, the Android download link). They need a throwaway local Postgres. `e2e/test_browser.py` walks through the whole site in a browser against a fake AI server (`e2e/fake_ai_server.py`). The **Live app** workflow runs the API tests and the web build on every push and pull request.

**Original pipeline:** phases 1 to 4 each have a pytest suite, 92 test cases in all (28 + 22 + 25 + 17).

```bash
cd phase1 && pytest
cd ../phase2 && pytest
cd ../phase3 && pytest
cd ../phase4 && pytest
```

---

## 📁 Project structure

```
AuraSync/
├── server/                     # Live backend (FastAPI on Vercel)
│   ├── main.py                 # /api routes · /get-app/android redirect
│   ├── pipeline.py             # cloud Phase 1 + 2 (TF-IDF retrieval, redaction)
│   ├── auth.py · db.py · llm.py · demo.py · config.py
│   └── tests/test_api.py
│
├── web/                        # Live web app (React + TS + Vite + Tailwind)
│   ├── src/pages/              # Landing · Try · Login · Personas · PersonaDetail · Upload · Settings · Privacy
│   ├── src/components/         # Hero · Compose · PersonaFlipCard · FrictionGauge · AppDownload
│   ├── src/scene/MindsScene.tsx  # 3D landing scene
│   └── public/                 # demo chats · icons · web app manifest
│
├── android-app/                # Capacitor Android app (loads the live site)
├── e2e/                        # browser walk-through + fake AI server
├── docs/                       # screenshots
├── vercel.json · pyproject.toml · .env.example
│
├── phase1/                     # WhatsApp chat parser
│   ├── ingestion/              # parser.py (regex engine) · structurer.py (turns + stats)
│   ├── sample_data/            # sample .txt exports
│   ├── tests/test_phase1.py
│   └── run_phase1.py
│
├── phase2/                     # Persona extraction
│   ├── persona/                # config · models · chunker (ChromaDB + RAG) · llm_client
│   │                           # prompts · extractor · store (MongoDB + JSON)
│   ├── sample_data/            # Phase 1 JSON outputs
│   ├── tests/test_phase2.py
│   └── run_phase2.py
│
├── phase3/                     # Theory of Mind simulation
│   ├── simulation/             # simulator · prompts · models · persona_loader · formatter
│   ├── sample_data/            # sample personas + batch drafts
│   ├── tests/test_phase3.py
│   └── run_phase3.py
│
├── phase4/                     # FastAPI backend
│   ├── api/                    # app.py · config · schemas · llm_client
│   │   └── routers/            # personas.py · simulate.py
│   ├── ingestion/              # Phase 1 parser bundled in
│   ├── tests/test_phase4.py
│   └── run_phase4.py
│
└── phase5/                     # React app
    ├── src/
    │   ├── pages/              # HomePage · UploadPage · PersonasPage · ComposePage
    │   ├── components/         # FrictionMeter · AlertCard · RewriteCard · Spinner
    │   └── api/client.js       # fetch wrapper
    └── vite.config.js
```

---

## 👥 Team

| Name | PRN | Phase ownership |
|---|---|---|
| Neeraj Gupta | 1032232796 | Phase 1 (Parser) + Phase 2 (Persona extraction) |
| Krishna Renuse | 1032232790 | Phase 3 (Theory of Mind simulation engine) |
| Soham Satpute | 1032232863 | Phase 4 (FastAPI backend) |
| Pratiyush Sharma | 1032232854 | Phase 5 (React web app) |

**Guide:** Prof. Suja Panickar · **Institution:** MIT World Peace University, Pune · **Course:** Cognitive Computing and NLP Processing

---

## 📚 Key references

- Premack & Woodruff (1978) — Theory of Mind
- Wimmer & Perner (1983) — False-belief experiments
- Lewis et al. (2020) — Retrieval-Augmented Generation
- Rabinowitz et al. (2018) — Machine Theory of Mind (ToMnet)
- Chen et al. (2024) — ToM evaluation in LLMs (ACL 2024)
- Asai et al. (2024) — Self-RAG (ICLR 2024)

---

## 🚦 Project status

**Live (v2.0.0).** The web app runs at [aura-sync-sage.vercel.app](https://aura-sync-sage.vercel.app), and the Android app is published as a GitHub release.

The original five phases were completed as the CCNLP course project (2025–2026) and still work end to end on a laptop, CPU only.

---

<p align="center">Built with ☕ and 🧠 by <a href="https://github.com/NeerajGupta18">Neeraj Sudesh Gupta</a></p>

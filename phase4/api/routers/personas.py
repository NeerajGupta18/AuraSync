"""
AuraSync Phase 4 — Persona Router
Handles all /personas endpoints:
  POST /personas/upload   — upload a .txt chat export, extract + store persona
  GET  /personas          — list all stored personas
  GET  /personas/{name}   — get full persona card for one recipient
  DELETE /personas/{name} — delete a persona
"""

from __future__ import annotations
import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse

from ..config import Config
from ..schemas import PersonaUploadResponse, PersonaSummary

router = APIRouter(prefix="/personas", tags=["Personas"])

# Where persona JSON files are stored — always relative to phase4 root
_ROOT       = Path(__file__).parent.parent.parent
PERSONA_DIR = _ROOT / "persona_store"
PERSONA_DIR.mkdir(exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _safe_name(name: str) -> str:
    """Convert a recipient name to a safe filename slug."""
    return re.sub(r"[^a-z0-9_]", "_", name.lower().strip())


def _persona_path(recipient_name: str) -> Path:
    return PERSONA_DIR / f"persona_{_safe_name(recipient_name)}.json"


def _load_persona_dict(recipient_name: str) -> dict:
    path = _persona_path(recipient_name)
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No persona found for '{recipient_name}'. Run /personas/upload first."
        )
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _run_phase1(txt_content: str) -> dict:
    """Run the Phase 1 parser inline — no subprocess needed."""
    import sys
    # Add phase4 root so 'ingestion' package is importable
    phase4_root = str(Path(__file__).parent.parent.parent)
    if phase4_root not in sys.path:
        sys.path.insert(0, phase4_root)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt",
                                     delete=False, encoding="utf-8") as f:
        f.write(txt_content)
        tmp_path = f.name

    try:
        from ingestion import parse_chat, structure_conversation
        conv = parse_chat(tmp_path)
        return structure_conversation(conv)
    finally:
        os.unlink(tmp_path)


def _run_phase2(structured_json: dict) -> dict:
    """Run the Phase 2 persona extraction inline."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))

    # Write structured JSON to a temp file for Phase 2
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json",
                                     delete=False, encoding="utf-8") as f:
        json.dump(structured_json, f)
        tmp_path = f.name

    try:
        # Override Phase 2 config with Phase 4 config values
        os.environ["OPENAI_API_KEY"]  = Config.OPENAI_API_KEY
        os.environ["OPENAI_BASE_URL"] = Config.OPENAI_BASE_URL
        os.environ["LLM_MODEL"]       = Config.LLM_MODEL
        os.environ["CHROMA_MODE"]     = Config.CHROMA_MODE
        os.environ["CHROMA_PATH"]     = Config.CHROMA_PATH
        os.environ["MONGODB_URI"]     = Config.MONGODB_URI

        from phase2.persona.extractor import extract_persona
        result = extract_persona(
            phase1_json_path=tmp_path,
            output_dir=str(PERSONA_DIR),
            use_mongodb=True,
            verbose=False,
        )
        # Also save to our persona store
        out_path = _persona_path(result.card.recipient_name)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result.card.to_mongo_doc(), f, ensure_ascii=False, indent=2, default=str)
        return result
    finally:
        os.unlink(tmp_path)


def _run_phase2_standalone(structured_json: dict) -> dict:
    """
    Standalone Phase 2 that doesn't require the phase2 package.
    Uses the API's own llm_client and a simplified RAG pipeline.
    This is used when Phase 2 package is not on the path.
    """
    from ..llm_client import llm_complete_json

    meta  = structured_json["meta"]
    stats = structured_json["statistics"]

    # Build a condensed context from turns
    turns = structured_json["conversation_turns"]
    recipient_turns = [t for t in turns if t["sender_role"] == "recipient"]
    context = "\n".join(
        f"[Turn {t['turn_index']}] {t['combined_text'][:200]}"
        for t in recipient_turns[:30]
    )

    system = (
        "You are a cognitive psychologist specialising in Theory of Mind. "
        "Analyse the recipient's messages and return ONLY valid JSON — no preamble."
    )
    user = f"""
Recipient: {meta['recipient_name']}
Messages from them: {stats['recipient']['message_count']}
Avg words/msg: {stats['recipient']['avg_words_per_message']}
Top words: {', '.join(stats['recipient']['top_words'][:8])}

Sample messages:
{context}

Return this JSON:
{{
  "formality": {{"level":"<very_casual|casual|neutral|formal>","uses_slang":true,"uses_emoji":true,"avg_message_length":"<short|medium|long>","preferred_greeting":"<string or null>"}},
  "emotional": {{"known_stressors":[],"positive_triggers":[],"sensitivity_notes":[],"current_mood_context":"<string or null>"}},
  "interests": {{"primary_interests":[],"academic_or_work_context":"<string or null>","recurring_topics":[]}},
  "communication": {{"responds_well_to":[],"dislikes":[],"typical_response_speed":"fast","multi_message_sender":true}},
  "knowledge": {{"assumed_shared_knowledge":[],"recipient_specific_knowledge":[],"potential_knowledge_gaps":[]}},
  "one_line_summary": "<one sentence>",
  "dos": ["<do1>","<do2>","<do3>"],
  "donts": ["<dont1>","<dont2>","<dont3>"],
  "confidence": "<low|medium|high>"
}}"""

    raw = llm_complete_json(system, user, temperature=0.2, max_tokens=2000)

    # Enrich with metadata
    raw["recipient_name"]       = meta["recipient_name"]
    raw["user_alias"]           = meta["user_alias"]
    raw["generated_at"]         = datetime.utcnow().isoformat()
    raw["source_message_count"] = stats["total_messages"]
    raw["source_date_range"]    = [
        meta.get("date_start", "")[:10],
        meta.get("date_end",   "")[:10],
    ]

    # Save to persona store
    out_path = _persona_path(meta["recipient_name"])
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=2)

    return raw


# ─────────────────────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/upload", response_model=PersonaUploadResponse,
             summary="Upload a WhatsApp .txt export and extract a persona")
async def upload_chat(
    file: UploadFile = File(..., description="WhatsApp .txt export file"),
    user_alias: str  = Form(default="You", description="Your sender name in the chat"),
    recipient_name: str = Form(default="", description="Override recipient name (optional)"),
):
    """
    Upload a WhatsApp .txt chat export.
    Phase 1 parsing runs first, then Phase 2 persona extraction.
    The resulting Persona Card is stored and returned.
    """
    if not file.filename.endswith(".txt"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only .txt WhatsApp export files are supported."
        )

    content_bytes = await file.read()
    try:
        txt_content = content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        txt_content = content_bytes.decode("latin-1")

    # ── Phase 1: Parse ────────────────────────────────────────────────────
    try:
        structured = _run_phase1(txt_content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Phase 1 parsing failed: {str(e)}"
        )

    # Override recipient name if provided
    if recipient_name.strip():
        structured["meta"]["recipient_name"] = recipient_name.strip()

    # ── Phase 2: Extract persona ──────────────────────────────────────────
    try:
        persona = _run_phase2_standalone(structured)
        mongo_saved = False
        chunk_count = len(structured["conversation_turns"])
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="LLM returned invalid JSON. Check your API key and model name."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Persona extraction failed: {str(e)}"
        )

    saved_path = _persona_path(persona["recipient_name"])

    return PersonaUploadResponse(
        recipient_name       = persona["recipient_name"],
        confidence           = persona.get("confidence", "medium"),
        source_message_count = persona.get("source_message_count", 0),
        one_line_summary     = persona.get("one_line_summary", ""),
        persona_json_path    = str(saved_path),
        mongo_saved          = mongo_saved,
        chunk_count          = chunk_count,
        message              = f"Persona for '{persona['recipient_name']}' extracted and stored successfully.",
    )


@router.get("", response_model=list[PersonaSummary],
            summary="List all stored personas")
async def list_personas():
    """Return a summary of every stored persona."""
    personas = []
    for path in sorted(PERSONA_DIR.glob("persona_*.json")):
        try:
            with open(path, encoding="utf-8") as f:
                p = json.load(f)
            personas.append(PersonaSummary(
                recipient_name       = p.get("recipient_name", "Unknown"),
                confidence           = p.get("confidence", "?"),
                one_line_summary     = p.get("one_line_summary", ""),
                formality_level      = p.get("formality", {}).get("level", "?"),
                known_stressors      = p.get("emotional", {}).get("known_stressors", []),
                dos                  = p.get("dos", []),
                donts                = p.get("donts", []),
                generated_at         = str(p.get("generated_at", "")),
                source_message_count = p.get("source_message_count", 0),
            ))
        except Exception:
            continue
    return personas


@router.get("/{recipient_name}", response_model=dict,
            summary="Get full persona card for a recipient")
async def get_persona(recipient_name: str):
    """Return the full Persona Card JSON for a given recipient."""
    return _load_persona_dict(recipient_name)


@router.delete("/{recipient_name}", summary="Delete a stored persona")
async def delete_persona(recipient_name: str):
    """Delete the persona card for a recipient."""
    path = _persona_path(recipient_name)
    if not path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No persona found for '{recipient_name}'"
        )
    path.unlink()
    return {"message": f"Persona for '{recipient_name}' deleted successfully."}

"""
AuraSync Phase 2 — Persona Extractor
Orchestrates the full pipeline:
  1. Load Phase 1 JSON
  2. Chunk + ingest into ChromaDB
  3. RAG retrieval
  4. LLM persona extraction
  5. Validate with Pydantic
  6. Persist to MongoDB + JSON file
"""

from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path

from .chunker  import load_and_ingest, build_rag_context
from .llm_client import llm_complete_json
from .models   import PersonaCard
from .prompts  import RAG_QUERIES, build_persona_prompt
from .store    import save_persona, save_persona_json


# ─────────────────────────────────────────────────────────────────────────────
# Result container
# ─────────────────────────────────────────────────────────────────────────────

class ExtractionResult:
    def __init__(
        self,
        card: PersonaCard,
        json_path: Path,
        mongo_saved: bool,
        chunk_count: int,
        rag_chunk_count: int,
    ):
        self.card           = card
        self.json_path      = json_path
        self.mongo_saved    = mongo_saved
        self.chunk_count    = chunk_count
        self.rag_chunk_count = rag_chunk_count


# ─────────────────────────────────────────────────────────────────────────────
# Main extraction function
# ─────────────────────────────────────────────────────────────────────────────

def extract_persona(
    phase1_json_path: str | Path,
    output_dir: str | Path = "./output",
    use_mongodb: bool = True,
    verbose: bool = True,
) -> ExtractionResult:
    """
    Full Phase 2 pipeline. Given a Phase 1 JSON file, produces and
    persists a Cognitive Persona Card.

    Args:
        phase1_json_path : Path to the Phase 1 structured JSON output.
        output_dir       : Where to save the persona JSON file.
        use_mongodb      : Try to save to MongoDB. Falls back to JSON-only if fails.
        verbose          : Print progress to stdout.

    Returns:
        ExtractionResult with the PersonaCard and metadata.
    """

    def log(msg: str):
        if verbose:
            print(f"  {msg}")

    phase1_json_path = Path(phase1_json_path)

    # ── Step 1: Load Phase 1 JSON ─────────────────────────────────────────
    log("Step 1/5 — Loading Phase 1 JSON...")
    with open(phase1_json_path, encoding="utf-8") as f:
        structured = json.load(f)

    meta  = structured["meta"]
    stats = structured["statistics"]
    log(f"         Recipient: {meta['recipient_name']} | "
        f"{stats['recipient']['message_count']} recipient messages | "
        f"{stats['duration_days']} days")

    # ── Step 2: Chunk + Ingest into ChromaDB ─────────────────────────────
    log("Step 2/5 — Chunking and ingesting into ChromaDB...")
    collection, _, chunk_count = load_and_ingest(phase1_json_path)
    log(f"         {chunk_count} chunks ingested into ChromaDB "
        f"(collection: {collection.name})")

    # ── Step 3: RAG Retrieval ─────────────────────────────────────────────
    log("Step 3/5 — Retrieving relevant context via RAG...")
    rag_context = build_rag_context(
        collection=collection,
        queries=RAG_QUERIES,
        n_per_query=6,
    )
    rag_lines = rag_context.strip().split("\n")
    log(f"         {len(rag_lines)} unique chunks retrieved across {len(RAG_QUERIES)} queries")

    # ── Step 4: LLM Extraction ────────────────────────────────────────────
    log("Step 4/5 — Calling LLM for persona extraction...")
    system_prompt, user_prompt = build_persona_prompt(structured, rag_context)

    try:
        raw_json = llm_complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=2500,
        )
    except json.JSONDecodeError as e:
        raise ValueError(
            f"LLM returned non-JSON output. Check your API key and model name.\n"
            f"JSON error: {e}"
        )

    # ── Step 5: Validate + Enrich with Pydantic ───────────────────────────
    log("Step 5/5 — Validating persona card...")

    # Add top-level fields that the LLM doesn't generate
    raw_json["recipient_name"]     = meta["recipient_name"]
    raw_json["user_alias"]         = meta["user_alias"]
    raw_json["generated_at"]       = datetime.utcnow().isoformat()
    raw_json["source_message_count"] = stats["total_messages"]
    raw_json["source_date_range"]  = (
        meta.get("date_start", "")[:10],
        meta.get("date_end",   "")[:10],
    )

    card = PersonaCard(**raw_json)
    log(f"         Persona card validated — confidence: {card.confidence}")

    # ── Persist ───────────────────────────────────────────────────────────
    mongo_saved = False
    if use_mongodb:
        try:
            save_persona(card)
            mongo_saved = True
            log("         Saved to MongoDB")
        except ConnectionError as e:
            log(f"         MongoDB unavailable — skipping ({e.__class__.__name__})")

    json_path = save_persona_json(card, output_dir)
    log(f"         Persona JSON saved → {json_path}")

    return ExtractionResult(
        card=card,
        json_path=json_path,
        mongo_saved=mongo_saved,
        chunk_count=chunk_count,
        rag_chunk_count=len(rag_lines),
    )

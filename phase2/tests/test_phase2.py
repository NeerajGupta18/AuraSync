"""
AuraSync Phase 2 — Test Suite
Tests everything that does NOT require an API key:
  - Chunking logic
  - ChromaDB ingestion + retrieval (in-memory)
  - Pydantic models
  - Prompt building
  - JSON store (file-based)
  - Config loading

Run with:  python tests/test_phase2.py
or:        pytest tests/ -v
"""

import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# Force in-memory ChromaDB for tests (no disk writes)
os.environ["CHROMA_MODE"] = "memory"
os.environ["OPENAI_API_KEY"] = "test-key-placeholder"   # satisfies config validation
os.environ["LLM_MODEL"] = "gpt-4o-mini"


# ── Load sample Phase 1 JSON ──────────────────────────────────────────────────

SAMPLE_JSON_PATH = Path(__file__).parent.parent / "sample_data" / "chat_whatsapp.json"

def _load_sample() -> dict:
    with open(SAMPLE_JSON_PATH, encoding="utf-8") as f:
        return json.load(f)


# ── Minimal valid PersonaCard dict ───────────────────────────────────────────

def _sample_persona_dict(recipient_name: str = "Arjun Mehta") -> dict:
    return {
        "recipient_name": recipient_name,
        "user_alias": "You",
        "generated_at": datetime.utcnow(),
        "source_message_count": 56,
        "source_date_range": ("2024-01-12", "2024-01-16"),
        "confidence": "high",
        "formality": {
            "level": "casual",
            "uses_slang": True,
            "uses_emoji": True,
            "avg_message_length": "short",
            "preferred_greeting": "Hey bro",
        },
        "emotional": {
            "known_stressors": ["assignment deadlines", "exam pressure"],
            "positive_triggers": ["cricket", "good marks"],
            "sensitivity_notes": ["dislikes being rushed"],
            "current_mood_context": "Stressed about college submissions",
        },
        "interests": {
            "primary_interests": ["cricket", "computer science"],
            "academic_or_work_context": "CS student with heavy workload",
            "recurring_topics": ["assignments", "exams", "cricket"],
        },
        "communication": {
            "responds_well_to": ["casual tone", "empathy", "humour"],
            "dislikes": ["demanding language", "being pressured"],
            "typical_response_speed": "fast",
            "multi_message_sender": True,
        },
        "knowledge": {
            "assumed_shared_knowledge": ["cricket rules", "shared courses"],
            "recipient_specific_knowledge": ["architecture module notes"],
            "potential_knowledge_gaps": ["user may not know about Arjun's specific deadlines"],
        },
        "one_line_summary": "Casual, cricket-loving CS student who communicates best with empathy and humour.",
        "dos": ["Use casual language", "Acknowledge their stress", "Reference shared interests"],
        "donts": ["Use demanding language", "Add pressure", "Send long formal texts"],
    }


# ─────────────────────────────────────────────────────────────────────────────
# Tests — Config
# ─────────────────────────────────────────────────────────────────────────────

def test_config_loads():
    from persona.config import Config
    assert Config.LLM_MODEL == "gpt-4o-mini"
    assert Config.CHROMA_MODE == "memory"
    print("  ✓ Config: loads correctly")

def test_config_provider_openai():
    from persona.config import Config
    assert Config.llm_provider() == "openai"
    print("  ✓ Config: provider detection (openai)")

def test_config_validate_passes():
    from persona.config import Config
    errors = Config.validate()
    assert errors == [], f"Unexpected errors: {errors}"
    print("  ✓ Config: validate() passes with placeholder key")


# ─────────────────────────────────────────────────────────────────────────────
# Tests — Chunker
# ─────────────────────────────────────────────────────────────────────────────

def test_build_chunks_produces_chunks():
    from persona.chunker import build_chunks
    data = _load_sample()
    chunks = build_chunks(data, chunk_size=100, chunk_overlap=20)
    assert len(chunks) > 0
    print(f"  ✓ Chunker: build_chunks produced {len(chunks)} chunks")

def test_chunks_have_correct_roles():
    from persona.chunker import build_chunks
    data = _load_sample()
    chunks = build_chunks(data)
    roles = {c.sender_role for c in chunks}
    assert "recipient" in roles
    assert "user" in roles
    print("  ✓ Chunker: both 'user' and 'recipient' roles present")

def test_chunk_ids_unique():
    from persona.chunker import build_chunks
    data = _load_sample()
    chunks = build_chunks(data)
    ids = [c.chunk_id for c in chunks]
    assert len(ids) == len(set(ids)), "Duplicate chunk IDs found"
    print("  ✓ Chunker: all chunk IDs are unique")

def test_chunk_word_count_accurate():
    from persona.chunker import build_chunks
    data = _load_sample()
    chunks = build_chunks(data)
    for c in chunks[:10]:
        assert c.word_count == len(c.text.split())
    print("  ✓ Chunker: word counts accurate")

def test_small_chunk_size():
    from persona.chunker import build_chunks
    data = _load_sample()
    # Very small chunks — should produce many more chunks
    chunks_large = build_chunks(data, chunk_size=400, chunk_overlap=50)
    chunks_small = build_chunks(data, chunk_size=50,  chunk_overlap=10)
    assert len(chunks_small) > len(chunks_large)
    print("  ✓ Chunker: smaller chunk_size → more chunks")


# ─────────────────────────────────────────────────────────────────────────────
# Tests — ChromaDB (in-memory)
# ─────────────────────────────────────────────────────────────────────────────

def test_chroma_collection_created():
    from persona.chunker import get_chroma_client, get_or_create_collection
    client = get_chroma_client()
    col = get_or_create_collection(client, "Test Person")
    assert col is not None
    assert "test-person" in col.name or "test" in col.name
    print("  ✓ ChromaDB: collection created successfully")

def test_chroma_ingest_and_count():
    from persona.chunker import (
        get_chroma_client, get_or_create_collection,
        build_chunks, ingest_chunks
    )
    data = _load_sample()
    client = get_chroma_client()
    col = get_or_create_collection(client, "Ingest Test")
    chunks = build_chunks(data, chunk_size=100, chunk_overlap=20)
    count = ingest_chunks(chunks, col)
    assert count == len(chunks)
    assert col.count() == len(chunks)
    print(f"  ✓ ChromaDB: ingested {count} chunks, count matches")

def test_chroma_retrieval_returns_results():
    from persona.chunker import (
        get_chroma_client, get_or_create_collection,
        build_chunks, ingest_chunks, retrieve_relevant_chunks
    )
    data = _load_sample()
    client = get_chroma_client()
    col = get_or_create_collection(client, "Retrieval Test")
    chunks = build_chunks(data)
    ingest_chunks(chunks, col)

    results = retrieve_relevant_chunks("stress exam pressure", col, n_results=5)
    assert len(results) > 0
    assert "nlp_text" in results[0]
    assert "sender_role" in results[0]
    print(f"  ✓ ChromaDB: retrieved {len(results)} results for stress query")

def test_chroma_role_filter():
    from persona.chunker import (
        get_chroma_client, get_or_create_collection,
        build_chunks, ingest_chunks, retrieve_relevant_chunks
    )
    data = _load_sample()
    client = get_chroma_client()
    col = get_or_create_collection(client, "Filter Test")
    chunks = build_chunks(data)
    ingest_chunks(chunks, col)

    results = retrieve_relevant_chunks(
        "cricket match", col, n_results=5, sender_role_filter="recipient"
    )
    for r in results:
        assert r["sender_role"] == "recipient", f"Got sender_role={r['sender_role']}"
    print("  ✓ ChromaDB: sender_role filter works correctly")

def test_rag_context_deduplicated():
    from persona.chunker import (
        get_chroma_client, get_or_create_collection,
        build_chunks, ingest_chunks, build_rag_context
    )
    data = _load_sample()
    client = get_chroma_client()
    col = get_or_create_collection(client, "RAG Dedup Test")
    chunks = build_chunks(data)
    ingest_chunks(chunks, col)

    queries = ["stress", "stress pressure", "stressed exam"]  # overlapping queries
    context = build_rag_context(col, queries, n_per_query=3)
    lines = [l for l in context.split("\n") if l.strip()]
    # Check no exact duplicate lines
    assert len(lines) == len(set(lines)), "Duplicate lines found in RAG context"
    print(f"  ✓ ChromaDB: RAG context deduplicated ({len(lines)} unique lines)")


# ─────────────────────────────────────────────────────────────────────────────
# Tests — Pydantic Models
# ─────────────────────────────────────────────────────────────────────────────

def test_persona_card_validates():
    from persona.models import PersonaCard
    card = PersonaCard(**_sample_persona_dict())
    assert card.recipient_name == "Arjun Mehta"
    assert card.confidence == "high"
    print("  ✓ PersonaCard: Pydantic validation passes")

def test_persona_card_to_mongo_doc():
    from persona.models import PersonaCard
    card = PersonaCard(**_sample_persona_dict())
    doc = card.to_mongo_doc()
    assert isinstance(doc, dict)
    assert "recipient_name" in doc
    assert isinstance(doc["generated_at"], str)   # serialised to ISO string
    print("  ✓ PersonaCard: to_mongo_doc() serialises correctly")

def test_persona_card_roundtrip():
    from persona.models import PersonaCard
    card = PersonaCard(**_sample_persona_dict())
    doc  = card.to_mongo_doc()
    card2 = PersonaCard.from_mongo_doc(doc)
    assert card2.recipient_name == card.recipient_name
    assert card2.formality.level == card.formality.level
    assert card2.emotional.known_stressors == card.emotional.known_stressors
    print("  ✓ PersonaCard: to_mongo_doc → from_mongo_doc roundtrip")

def test_persona_card_missing_required_field():
    from persona.models import PersonaCard
    from pydantic import ValidationError
    bad = _sample_persona_dict()
    del bad["recipient_name"]
    try:
        PersonaCard(**bad)
        assert False, "Should have raised ValidationError"
    except ValidationError:
        print("  ✓ PersonaCard: ValidationError on missing required field")


# ─────────────────────────────────────────────────────────────────────────────
# Tests — Prompt building
# ─────────────────────────────────────────────────────────────────────────────

def test_prompt_build():
    from persona.prompts import build_persona_prompt, build_full_context
    data = _load_sample()
    context = build_full_context(data)
    system, user = build_persona_prompt(data, rag_context=context[:500])

    assert "Arjun Mehta" in user
    assert "formality" in user
    assert "emotional" in user
    assert "OUTPUT SCHEMA" in user
    assert len(system) > 100
    print("  ✓ Prompts: build_persona_prompt contains expected fields")

def test_full_context_truncated():
    from persona.prompts import build_full_context
    data = _load_sample()
    context = build_full_context(data, max_turns=5)
    lines = [l for l in context.split("\n") if l.strip()]
    assert len(lines) <= 5
    print("  ✓ Prompts: build_full_context respects max_turns")


# ─────────────────────────────────────────────────────────────────────────────
# Tests — JSON file store (no MongoDB needed)
# ─────────────────────────────────────────────────────────────────────────────

def test_save_and_load_json():
    from persona.models import PersonaCard
    from persona.store  import save_persona_json, load_persona_json

    card = PersonaCard(**_sample_persona_dict())
    with tempfile.TemporaryDirectory() as tmpdir:
        path = save_persona_json(card, tmpdir)
        assert path.exists()

        loaded = load_persona_json(path)
        assert loaded.recipient_name == "Arjun Mehta"
        assert loaded.formality.level == "casual"
        assert loaded.dos == card.dos
    print("  ✓ Store: save_persona_json + load_persona_json roundtrip")

def test_json_file_is_valid_json():
    from persona.models import PersonaCard
    from persona.store  import save_persona_json

    card = PersonaCard(**_sample_persona_dict())
    with tempfile.TemporaryDirectory() as tmpdir:
        path = save_persona_json(card, tmpdir)
        with open(path) as f:
            data = json.load(f)
        assert data["recipient_name"] == "Arjun Mehta"
    print("  ✓ Store: output file is valid JSON")

def test_save_creates_output_dir():
    from persona.models import PersonaCard
    from persona.store  import save_persona_json

    card = PersonaCard(**_sample_persona_dict())
    with tempfile.TemporaryDirectory() as tmpdir:
        new_dir = Path(tmpdir) / "deeply" / "nested" / "dir"
        path = save_persona_json(card, new_dir)
        assert path.exists()
    print("  ✓ Store: output directory created automatically")


# ─────────────────────────────────────────────────────────────────────────────
# Runner
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    tests = [
        # Config
        test_config_loads,
        test_config_provider_openai,
        test_config_validate_passes,
        # Chunker
        test_build_chunks_produces_chunks,
        test_chunks_have_correct_roles,
        test_chunk_ids_unique,
        test_chunk_word_count_accurate,
        test_small_chunk_size,
        # ChromaDB
        test_chroma_collection_created,
        test_chroma_ingest_and_count,
        test_chroma_retrieval_returns_results,
        test_chroma_role_filter,
        test_rag_context_deduplicated,
        # Models
        test_persona_card_validates,
        test_persona_card_to_mongo_doc,
        test_persona_card_roundtrip,
        test_persona_card_missing_required_field,
        # Prompts
        test_prompt_build,
        test_full_context_truncated,
        # Store
        test_save_and_load_json,
        test_json_file_is_valid_json,
        test_save_creates_output_dir,
    ]

    if not SAMPLE_JSON_PATH.exists():
        print(f"\n  ERROR: Sample JSON not found at {SAMPLE_JSON_PATH}")
        print("  Run Phase 1 first: cd ../phase1 && python run_phase1.py --input sample_data/chat_whatsapp.txt")
        sys.exit(1)

    print("\n" + "═" * 60)
    print("  AuraSync Phase 2 — Test Suite")
    print("═" * 60)

    passed = failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except Exception as e:
            print(f"  ✗ {t.__name__}: {e}")
            failed += 1

    print("═" * 60)
    print(f"  Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("  (LLM/API tests skipped — run run_phase2.py to test with a real key)")
    print("═" * 60 + "\n")
    sys.exit(0 if failed == 0 else 1)

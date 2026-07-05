"""
AuraSync Phase 2 — Chunker
Splits the Phase 1 conversation_turns into overlapping word-based chunks
and loads them into ChromaDB for semantic retrieval.
"""

from __future__ import annotations
import json
import re
from dataclasses import dataclass
from pathlib import Path

import chromadb

from .config import Config


# ─────────────────────────────────────────────────────────────────────────────
# Data model
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class Chunk:
    """A single text chunk ready for embedding."""
    chunk_id: str           # e.g. "arjun_mehta_r_0_c0"
    recipient_name: str
    sender_role: str        # "user" | "recipient"
    turn_index: int
    chunk_index: int
    text: str               # raw combined_text (preserves emoji/slang)
    nlp_text: str           # cleaned text (for embedding)
    word_count: int


# ─────────────────────────────────────────────────────────────────────────────
# ChromaDB client factory
# ─────────────────────────────────────────────────────────────────────────────

def get_chroma_client() -> chromadb.Client:
    """Return a ChromaDB client based on CHROMA_MODE config."""
    if Config.CHROMA_MODE == "memory":
        return chromadb.Client()
    else:
        Path(Config.CHROMA_PATH).mkdir(parents=True, exist_ok=True)
        return chromadb.PersistentClient(path=Config.CHROMA_PATH)


def get_or_create_collection(
    client: chromadb.Client,
    recipient_name: str,
) -> chromadb.Collection:
    """Get or create a ChromaDB collection scoped to one recipient."""
    # Collection names must be alphanumeric + hyphens, 3-63 chars
    safe_name = re.sub(r"[^a-z0-9-]", "-", recipient_name.lower()).strip("-")
    safe_name = re.sub(r"-+", "-", safe_name)[:60]
    collection_name = f"aura-{safe_name}"
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


# ─────────────────────────────────────────────────────────────────────────────
# Chunking logic
# ─────────────────────────────────────────────────────────────────────────────

def _word_chunks(text: str, size: int, overlap: int) -> list[str]:
    """Split text into overlapping word-window chunks."""
    words = text.split()
    if not words:
        return []
    chunks = []
    step = max(1, size - overlap)
    for i in range(0, len(words), step):
        chunk = " ".join(words[i : i + size])
        if chunk:
            chunks.append(chunk)
        if i + size >= len(words):
            break
    return chunks


def build_chunks(
    structured_json: dict,
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> list[Chunk]:
    """
    Build Chunk objects from the Phase 1 structured JSON.
    Chunks RECIPIENT turns separately from USER turns so the LLM
    can retrieve recipient-only speech when building the persona.
    """
    chunk_size    = chunk_size    or Config.CHUNK_SIZE
    chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP

    recipient_name = structured_json["meta"]["recipient_name"]
    all_chunks: list[Chunk] = []

    for turn in structured_json["conversation_turns"]:
        role        = turn["sender_role"]
        turn_idx    = turn["turn_index"]
        raw_text    = turn["combined_text"]
        clean_text  = turn["nlp_text"]

        # Produce overlapping chunks from the cleaned text
        role_code = "r" if role == "recipient" else "u"
        text_chunks  = _word_chunks(raw_text,   chunk_size, chunk_overlap)
        nlp_chunks   = _word_chunks(clean_text, chunk_size, chunk_overlap)

        # Zip together — they should have the same count
        for c_idx, (raw_c, nlp_c) in enumerate(zip(text_chunks, nlp_chunks)):
            name_slug = re.sub(r"\s+", "_", recipient_name.lower())
            chunk_id = f"{name_slug}_{role_code}_{turn_idx}_c{c_idx}"
            all_chunks.append(Chunk(
                chunk_id=chunk_id,
                recipient_name=recipient_name,
                sender_role=role,
                turn_index=turn_idx,
                chunk_index=c_idx,
                text=raw_c,
                nlp_text=nlp_c,
                word_count=len(raw_c.split()),
            ))

    return all_chunks


# ─────────────────────────────────────────────────────────────────────────────
# ChromaDB ingestion
# ─────────────────────────────────────────────────────────────────────────────

def ingest_chunks(
    chunks: list[Chunk],
    collection: chromadb.Collection,
    batch_size: int = 100,
) -> int:
    """
    Upsert chunks into ChromaDB.
    ChromaDB generates embeddings automatically using its default
    sentence-transformers model (all-MiniLM-L6-v2) — no API key needed.
    Returns the number of chunks ingested.
    """
    if not chunks:
        return 0

    # Process in batches to avoid memory spikes
    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        collection.upsert(
            ids=[c.chunk_id for c in batch],
            documents=[c.nlp_text for c in batch],   # text to embed
            metadatas=[{
                "sender_role":  c.sender_role,
                "turn_index":   c.turn_index,
                "chunk_index":  c.chunk_index,
                "raw_text":     c.text,               # stored for retrieval
                "word_count":   c.word_count,
                "recipient_name": c.recipient_name,
            } for c in batch],
        )
        total += len(batch)

    return total


# ─────────────────────────────────────────────────────────────────────────────
# RAG retrieval
# ─────────────────────────────────────────────────────────────────────────────

def retrieve_relevant_chunks(
    query: str,
    collection: chromadb.Collection,
    n_results: int = 10,
    sender_role_filter: str | None = None,   # "recipient" | "user" | None
) -> list[dict]:
    """
    Retrieve the top-N most semantically relevant chunks for a query.
    Optionally filter by sender role to retrieve only recipient speech.

    Returns list of dicts with keys: text, raw_text, sender_role, turn_index
    """
    where = None
    if sender_role_filter:
        where = {"sender_role": {"$eq": sender_role_filter}}

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    chunks_out = []
    if not results["documents"] or not results["documents"][0]:
        return chunks_out

    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks_out.append({
            "nlp_text":    doc,
            "raw_text":    meta.get("raw_text", doc),
            "sender_role": meta.get("sender_role"),
            "turn_index":  meta.get("turn_index"),
            "distance":    round(dist, 4),
        })

    return chunks_out


def build_rag_context(
    collection: chromadb.Collection,
    queries: list[str],
    n_per_query: int = 6,
) -> str:
    """
    Run multiple RAG queries and compile a single context string
    for the LLM persona extraction prompt.
    Deduplicates chunks by raw_text to avoid repetition.
    """
    seen: set[str] = set()
    all_chunks: list[dict] = []

    for query in queries:
        results = retrieve_relevant_chunks(
            query=query,
            collection=collection,
            n_results=n_per_query,
            sender_role_filter="recipient",   # we only care about recipient speech
        )
        for chunk in results:
            key = chunk["raw_text"][:80]
            if key not in seen:
                seen.add(key)
                all_chunks.append(chunk)

    # Sort by turn order for coherence
    all_chunks.sort(key=lambda c: c.get("turn_index", 0))

    lines = []
    for c in all_chunks:
        lines.append(f"[Turn {c['turn_index']}] {c['raw_text']}")

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# High-level helper: load JSON → chunk → ingest
# ─────────────────────────────────────────────────────────────────────────────

def load_and_ingest(json_path: str | Path) -> tuple[chromadb.Collection, dict]:
    """
    Full pipeline: load Phase 1 JSON → chunk → ingest into ChromaDB.
    Returns (collection, structured_json).
    """
    json_path = Path(json_path)
    with open(json_path, encoding="utf-8") as f:
        structured = json.load(f)

    client     = get_chroma_client()
    collection = get_or_create_collection(client, structured["meta"]["recipient_name"])

    chunks = build_chunks(structured)
    count  = ingest_chunks(chunks, collection)

    return collection, structured, count

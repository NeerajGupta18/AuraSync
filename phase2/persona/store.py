"""
AuraSync Phase 2 — Persona Store
MongoDB persistence layer for Cognitive Persona Cards.
Handles save, load, list, and delete operations.
Falls back gracefully if MongoDB is not running (dev mode).
"""

from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config import Config
from .models import PersonaCard


# ─────────────────────────────────────────────────────────────────────────────
# MongoDB helpers
# ─────────────────────────────────────────────────────────────────────────────

def _get_collection():
    """Return the MongoDB personas collection. Raises on connection failure."""
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
    try:
        client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")    # fast connection test
        db = client[Config.MONGODB_DB]
        col = db["personas"]
        # Ensure unique index on recipient_name
        col.create_index("recipient_name", unique=True)
        return col
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        raise ConnectionError(
            f"Cannot connect to MongoDB at {Config.MONGODB_URI}.\n"
            "  → Make sure MongoDB is running: brew services start mongodb-community\n"
            f"  → Original error: {e}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def save_persona(card: PersonaCard) -> str:
    """
    Upsert a PersonaCard into MongoDB.
    Returns the recipient_name used as the document key.
    """
    col = _get_collection()
    doc = card.to_mongo_doc()
    col.replace_one(
        {"recipient_name": card.recipient_name},
        doc,
        upsert=True,
    )
    return card.recipient_name


def load_persona(recipient_name: str) -> Optional[PersonaCard]:
    """
    Load a PersonaCard by recipient name.
    Returns None if not found.
    """
    col = _get_collection()
    doc = col.find_one({"recipient_name": recipient_name})
    if not doc:
        return None
    return PersonaCard.from_mongo_doc(doc)


def list_personas() -> list[dict]:
    """
    List all stored personas with summary info.
    Returns list of dicts with: recipient_name, generated_at, confidence, source_message_count
    """
    col = _get_collection()
    docs = col.find(
        {},
        {"recipient_name": 1, "generated_at": 1, "confidence": 1,
         "source_message_count": 1, "_id": 0}
    )
    return list(docs)


def delete_persona(recipient_name: str) -> bool:
    """Delete a persona by recipient name. Returns True if deleted."""
    col = _get_collection()
    result = col.delete_one({"recipient_name": recipient_name})
    return result.deleted_count > 0


# ─────────────────────────────────────────────────────────────────────────────
# JSON file fallback (no MongoDB needed)
# ─────────────────────────────────────────────────────────────────────────────

def save_persona_json(card: PersonaCard, output_dir: str | Path = "./output") -> Path:
    """
    Save a PersonaCard to a JSON file.
    Used as fallback when MongoDB is unavailable, and always as a human-readable export.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_name = card.recipient_name.lower().replace(" ", "_")
    out_path = output_dir / f"persona_{safe_name}.json"

    doc = card.to_mongo_doc()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, default=str)

    return out_path


def load_persona_json(json_path: str | Path) -> PersonaCard:
    """Load a PersonaCard from a JSON file."""
    with open(json_path, encoding="utf-8") as f:
        doc = json.load(f)
    return PersonaCard.from_mongo_doc(doc)

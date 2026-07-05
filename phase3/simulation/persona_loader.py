"""
AuraSync Phase 3 — Persona Loader
Loads a PersonaCard from a JSON file or MongoDB.
Phase 3 does not depend on Phase 2's full package — it reads
the persona JSON that Phase 2 already produced.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Optional


def load_persona_from_file(json_path: str | Path) -> dict:
    """Load a persona dict from a JSON file produced by Phase 2."""
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Persona file not found: {path}\n"
            "  → Run Phase 2 first to generate a persona card."
        )
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if "recipient_name" not in data:
        raise ValueError(f"Invalid persona file — missing 'recipient_name': {path}")
    return data


def load_persona_from_mongo(recipient_name: str) -> Optional[dict]:
    """Load a persona from MongoDB by recipient name."""
    try:
        from pymongo import MongoClient
        from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
        import os
        uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        db_name = os.getenv("MONGODB_DB", "aurasync")
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
        col = client[db_name]["personas"]
        doc = col.find_one({"recipient_name": recipient_name})
        if doc:
            doc.pop("_id", None)
            return doc
        return None
    except Exception:
        return None


def resolve_persona(
    recipient_name: str,
    json_path: Optional[str] = None,
    search_dir: str | Path = "./sample_data",
) -> dict:
    """
    Resolve a persona by trying in this order:
    1. Explicit json_path if provided
    2. MongoDB lookup
    3. Auto-discover JSON file in search_dir matching recipient name
    """
    # 1. Explicit path
    if json_path:
        return load_persona_from_file(json_path)

    # 2. MongoDB
    mongo_result = load_persona_from_mongo(recipient_name)
    if mongo_result:
        return mongo_result

    # 3. Auto-discover JSON file
    search_dir = Path(search_dir)
    safe_name = recipient_name.lower().replace(" ", "_")
    candidates = [
        search_dir / f"persona_{safe_name}.json",
        search_dir / f"{safe_name}.json",
        Path("./output") / f"persona_{safe_name}.json",
        Path("../phase2/output") / f"persona_{safe_name}.json",
    ]
    for candidate in candidates:
        if candidate.exists():
            return load_persona_from_file(candidate)

    raise FileNotFoundError(
        f"Could not find persona for '{recipient_name}'.\n"
        f"  Tried MongoDB and these paths: {[str(c) for c in candidates]}\n"
        "  → Run Phase 2 first, or pass --persona path/to/persona.json"
    )

"""
AuraSync Phase 2 — Config
Loads and validates environment variables from .env
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from phase2 root (where this file's package lives)
_ENV_PATH = Path(__file__).parent.parent / ".env"
load_dotenv(_ENV_PATH)


class Config:
    # ── LLM ──────────────────────────────────────────────────────────────────
    OPENAI_API_KEY: str  = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "")   # empty = default OpenAI
    LLM_MODEL: str       = os.getenv("LLM_MODEL", "gpt-4o-mini")

    GEMINI_API_KEY: str  = os.getenv("GEMINI_API_KEY", "")

    # ── MongoDB ───────────────────────────────────────────────────────────────
    MONGODB_URI: str     = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB: str      = os.getenv("MONGODB_DB", "aurasync")

    # ── ChromaDB ─────────────────────────────────────────────────────────────
    CHROMA_MODE: str     = os.getenv("CHROMA_MODE", "disk")   # "memory" | "disk"
    CHROMA_PATH: str     = os.getenv("CHROMA_PATH", "./chroma_store")

    # ── Chunking ─────────────────────────────────────────────────────────────
    CHUNK_SIZE: int      = int(os.getenv("CHUNK_SIZE", "400"))      # words per chunk
    CHUNK_OVERLAP: int   = int(os.getenv("CHUNK_OVERLAP", "50"))    # words overlap

    @classmethod
    def validate(cls) -> list[str]:
        """Return list of validation error strings. Empty = all good."""
        errors = []
        has_openai  = bool(cls.OPENAI_API_KEY)
        has_gemini  = bool(cls.GEMINI_API_KEY)
        if not has_openai and not has_gemini:
            errors.append(
                "No LLM API key found. Set OPENAI_API_KEY or GEMINI_API_KEY in .env"
            )
        return errors

    @classmethod
    def llm_provider(cls) -> str:
        if cls.GEMINI_API_KEY and not cls.OPENAI_API_KEY:
            return "gemini"
        return "openai"  # covers OpenAI + Groq (OpenAI-compatible)

    @classmethod
    def summary(cls) -> str:
        provider = cls.llm_provider()
        key_hint = (cls.OPENAI_API_KEY or cls.GEMINI_API_KEY)[:8] + "..."
        base = f" (base: {cls.OPENAI_BASE_URL})" if cls.OPENAI_BASE_URL else ""
        return (
            f"  LLM      : {provider} / {cls.LLM_MODEL}{base}\n"
            f"  API key  : {key_hint}\n"
            f"  MongoDB  : {cls.MONGODB_URI} → db={cls.MONGODB_DB}\n"
            f"  ChromaDB : mode={cls.CHROMA_MODE}"
            + (f", path={cls.CHROMA_PATH}" if cls.CHROMA_MODE == "disk" else "")
        )

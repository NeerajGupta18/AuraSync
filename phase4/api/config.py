"""
AuraSync Phase 4 — Config
Single config object shared across all API modules.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")


class Config:
    # LLM
    OPENAI_API_KEY:  str   = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL: str   = os.getenv("OPENAI_BASE_URL", "")
    LLM_MODEL:       str   = os.getenv("LLM_MODEL", "gpt-4o-mini")
    GEMINI_API_KEY:  str   = os.getenv("GEMINI_API_KEY", "")

    # MongoDB
    MONGODB_URI:     str   = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB:      str   = os.getenv("MONGODB_DB", "aurasync")

    # ChromaDB
    CHROMA_MODE:     str   = os.getenv("CHROMA_MODE", "disk")
    CHROMA_PATH:     str   = os.getenv("CHROMA_PATH", "./chroma_store")

    # Simulation
    SIM_TEMPERATURE: float = float(os.getenv("SIM_TEMPERATURE", "0.4"))
    FRICTION_THRESHOLD: int = int(os.getenv("FRICTION_THRESHOLD", "6"))

    # Chunking
    CHUNK_SIZE:      int   = int(os.getenv("CHUNK_SIZE", "400"))
    CHUNK_OVERLAP:   int   = int(os.getenv("CHUNK_OVERLAP", "50"))

    # Server
    HOST:            str   = os.getenv("HOST", "0.0.0.0")
    PORT:            int   = int(os.getenv("PORT", "8000"))
    RELOAD:          bool  = os.getenv("RELOAD", "true").lower() == "true"

    @classmethod
    def llm_provider(cls) -> str:
        if cls.GEMINI_API_KEY and not cls.OPENAI_API_KEY:
            return "gemini"
        return "openai"

    @classmethod
    def validate(cls) -> list[str]:
        errors = []
        if not cls.OPENAI_API_KEY and not cls.GEMINI_API_KEY:
            errors.append("No LLM API key set. Add OPENAI_API_KEY or GEMINI_API_KEY to .env")
        return errors

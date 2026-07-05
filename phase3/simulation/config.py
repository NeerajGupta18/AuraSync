"""
AuraSync Phase 3 — Config
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")


class Config:
    # LLM
    OPENAI_API_KEY:  str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "")
    LLM_MODEL:       str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    GEMINI_API_KEY:  str = os.getenv("GEMINI_API_KEY", "")

    # Simulation
    SIM_TEMPERATURE:    float = float(os.getenv("SIM_TEMPERATURE", "0.4"))
    FRICTION_THRESHOLD: int   = int(os.getenv("FRICTION_THRESHOLD", "6"))

    @classmethod
    def llm_provider(cls) -> str:
        if cls.GEMINI_API_KEY and not cls.OPENAI_API_KEY:
            return "gemini"
        return "openai"

    @classmethod
    def validate(cls) -> list[str]:
        errors = []
        if not cls.OPENAI_API_KEY and not cls.GEMINI_API_KEY:
            errors.append("No LLM API key found. Set OPENAI_API_KEY or GEMINI_API_KEY in .env")
        return errors

    @classmethod
    def summary(cls) -> str:
        key = (cls.OPENAI_API_KEY or cls.GEMINI_API_KEY)[:8] + "..."
        base = f" (base: {cls.OPENAI_BASE_URL})" if cls.OPENAI_BASE_URL else ""
        return (
            f"  LLM        : {cls.llm_provider()} / {cls.LLM_MODEL}{base}\n"
            f"  API key    : {key}\n"
            f"  Temperature: {cls.SIM_TEMPERATURE}\n"
            f"  Friction threshold: {cls.FRICTION_THRESHOLD}/10"
        )

import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/aurasync")
AUTH_SECRET = os.getenv("AUTH_SECRET", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")

SESSION_DAYS = 7
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_PERSONAS_PER_USER = 25
AI_CALLS_PER_HOUR_USER = 40
AI_CALLS_PER_HOUR_GUEST = 10

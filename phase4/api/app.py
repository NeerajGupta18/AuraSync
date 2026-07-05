"""
AuraSync Phase 4 — FastAPI Application
Main app factory. Registers all routers, CORS middleware, and startup checks.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import Config
from .schemas import HealthResponse
from .routers import personas, simulate

# ─────────────────────────────────────────────────────────────────────────────
# App factory
# ─────────────────────────────────────────────────────────────────────────────

def create_app() -> FastAPI:
    app = FastAPI(
        title="AuraSync API",
        description=(
            "Theory of Mind messaging assistant. "
            "Upload a WhatsApp chat, extract a cognitive persona, "
            "then evaluate draft messages against it."
        ),
        version="1.0.0",
        docs_url="/docs",       # Swagger UI at http://localhost:8000/docs
        redoc_url="/redoc",     # ReDoc at http://localhost:8000/redoc
    )

    # ── CORS ─────────────────────────────────────────────────────────────
    # Allows the React frontend (Phase 5) running on localhost:3000
    # to call this API without browser CORS errors
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://localhost:5173",   # Vite dev server
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────────────
    app.include_router(personas.router)
    app.include_router(simulate.router)

    # ── Root / health endpoints ───────────────────────────────────────────
    @app.get("/", response_model=HealthResponse, tags=["Health"])
    async def root():
        return HealthResponse(
            status="ok",
            version="1.0.0",
            llm_provider=Config.llm_provider(),
            llm_model=Config.LLM_MODEL,
        )

    @app.get("/health", response_model=HealthResponse, tags=["Health"])
    async def health():
        return HealthResponse(
            status="ok",
            version="1.0.0",
            llm_provider=Config.llm_provider(),
            llm_model=Config.LLM_MODEL,
        )

    # ── Startup validation ────────────────────────────────────────────────
    @app.on_event("startup")
    async def startup_check():
        errors = Config.validate()
        if errors:
            import sys
            for e in errors:
                print(f"  CONFIG ERROR: {e}", file=sys.stderr)
            print("  → Set your API key in .env and restart.", file=sys.stderr)
        else:
            print(f"  AuraSync API started — LLM: {Config.llm_provider()}/{Config.LLM_MODEL}")
            print(f"  Docs: http://{Config.HOST}:{Config.PORT}/docs")

    return app


app = create_app()

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from uuid import UUID

from fastapi.responses import RedirectResponse
from fastapi import APIRouter, Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from pydantic import BaseModel, EmailStr, Field, field_validator

from . import config, llm, pipeline
from .auth import client_subject, end_session, hash_password, optional_user, require_user, same_site_request, start_session, verify_password
from .db import connect, init_schema
from .demo import DEMO_BY_ID, DEMO_PERSONAS


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_schema()
    yield


app = FastAPI(title="AuraSync API", version="2.0.0", lifespan=lifespan, docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)
api = APIRouter(prefix="/api")
mutating = [Depends(same_site_request)]


def _summary(p: dict, demo: bool) -> dict:
    card = p if demo else p["card"]
    return {
        "id": p["id"] if demo else str(p["id"]),
        "demo": demo,
        "relationship": p.get("relationship"),
        "recipient_name": card["recipient_name"],
        "one_line_summary": card["one_line_summary"],
        "confidence": card["confidence"],
        "formality": card["formality"]["level"],
        "source_message_count": card["source_message_count"],
        "created_at": card["generated_at"] if demo else p["created_at"].isoformat(),
    }


def _use_ai(subject: str, limit: int) -> None:
    with connect() as conn:
        used = conn.execute("select count(*) as n from ai_usage where subject = %s and created_at > now() - interval '1 hour'", (subject,)).fetchone()["n"]
        if used >= limit:
            raise HTTPException(429, "AI limit reached for this hour. Please try again later.")
        conn.execute("insert into ai_usage (subject) values (%s)", (subject,))


def _ai_call(fn, *args):
    try:
        return fn(*args)
    except llm.LLMError as exc:
        print("AI error:", exc)
        raise HTTPException(502, "The AI could not finish this request. Please try again.") from exc


# ── Health ────────────────────────────────────────────────────────────────
@api.get("/health")
def health():
    return {"status": "ok", "ai_configured": bool(config.GROQ_API_KEY), "model": config.LLM_MODEL}


# ── Accounts ──────────────────────────────────────────────────────────────
class SignUp(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=200)


class SignIn(BaseModel):
    email: EmailStr
    password: str = Field(max_length=200)


@api.post("/auth/signup", dependencies=mutating)
def signup(body: SignUp, request: Request, response: Response):
    email = body.email.lower()
    with connect() as conn:
        if conn.execute("select 1 from users where email = %s", (email,)).fetchone():
            raise HTTPException(409, "An account with this email already exists")
        user = conn.execute("insert into users (name, email, password_hash) values (%s, %s, %s) returning id, name, email",
                            (body.name.strip(), email, hash_password(body.password))).fetchone()
    start_session(request, response, user["id"])
    return {"id": str(user["id"]), "name": user["name"], "email": user["email"]}


@api.post("/auth/login", dependencies=mutating)
def login(body: SignIn, request: Request, response: Response):
    email = body.email.lower()
    with connect() as conn:
        fails = conn.execute("select count(*) as n from login_failures where email = %s and created_at > now() - interval '15 minutes'", (email,)).fetchone()["n"]
        if fails >= 8:
            raise HTTPException(429, "Too many attempts. Wait 15 minutes and try again.")
        user = conn.execute("select id, name, email, password_hash from users where email = %s", (email,)).fetchone()
        if not user or not verify_password(body.password, user["password_hash"]):
            conn.execute("insert into login_failures (email) values (%s)", (email,))
            raise HTTPException(401, "Wrong email or password")
        conn.execute("delete from login_failures where email = %s", (email,))
    start_session(request, response, user["id"])
    return {"id": str(user["id"]), "name": user["name"], "email": user["email"]}


@api.post("/auth/logout", dependencies=mutating)
def logout(request: Request, response: Response):
    end_session(request, response)
    return {"ok": True}


@api.get("/auth/me")
def me(user: dict = Depends(require_user)):
    return {"id": str(user["id"]), "name": user["name"], "email": user["email"]}


# ── Personas ──────────────────────────────────────────────────────────────
@api.get("/demo/personas")
def demo_personas():
    return [_summary(p, True) for p in DEMO_PERSONAS]


@api.get("/personas")
def list_personas(user: dict = Depends(require_user)):
    with connect() as conn:
        rows = conn.execute("select id, card, created_at from personas where user_id = %s order by created_at desc", (user["id"],)).fetchall()
    return [_summary(r, False) for r in rows]


def _get_persona(persona_id: str, user: dict | None) -> tuple[dict, bool]:
    """Returns (card, is_demo). Demo cards are public; uploaded cards belong to their owner only."""
    if persona_id in DEMO_BY_ID:
        return DEMO_BY_ID[persona_id], True
    try:
        UUID(persona_id)
    except ValueError:
        raise HTTPException(404, "Persona not found")
    if not user:
        raise HTTPException(401, "Please sign in")
    with connect() as conn:
        row = conn.execute("select card from personas where id = %s and user_id = %s", (persona_id, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Persona not found")
    return row["card"], False


@api.get("/personas/{persona_id}")
def get_persona(persona_id: str, user: dict | None = Depends(optional_user)):
    card, demo = _get_persona(persona_id, user)
    return {"id": persona_id, "demo": demo, "card": card}


@api.delete("/personas/{persona_id}", dependencies=mutating)
def delete_persona(persona_id: UUID, user: dict = Depends(require_user)):
    with connect() as conn:
        gone = conn.execute("delete from personas where id = %s and user_id = %s returning id", (persona_id, user["id"])).fetchone()
    if not gone:
        raise HTTPException(404, "Persona not found")
    return {"ok": True}


@api.post("/personas/upload", dependencies=mutating)
async def upload(
    file: UploadFile = File(...),
    user_alias: str = Form(""),
    recipient_name: str = Form(""),
    consent: bool = Form(False),
    user: dict = Depends(require_user),
):
    if not consent:
        raise HTTPException(422, "Please confirm you may analyse this chat")
    if not (file.filename or "").lower().endswith(".txt"):
        raise HTTPException(422, "Upload the .txt file from WhatsApp's Export chat")
    data = await file.read(config.MAX_UPLOAD_BYTES + 1)
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(413, "The file is larger than 2 MB. Export a shorter chat.")
    text = data.decode("utf-8", errors="replace")
    with connect() as conn:
        count = conn.execute("select count(*) as n from personas where user_id = %s", (user["id"],)).fetchone()["n"]
    if count >= config.MAX_PERSONAS_PER_USER:
        raise HTTPException(409, "You have reached 25 personas. Delete one to add another.")
    try:
        structured = pipeline.parse_export(text, user_alias.strip()[:80], recipient_name.strip()[:80])
    except pipeline.PipelineError as exc:
        raise HTTPException(422, str(exc)) from exc
    _use_ai(f"user:{user['id']}", config.AI_CALLS_PER_HOUR_USER)
    card = _ai_call(pipeline.extract_persona, structured)
    # The chat itself is discarded here. Only the persona card is stored.
    with connect() as conn:
        row = conn.execute("insert into personas (user_id, recipient_name, card) values (%s, %s, %s::jsonb) returning id",
                           (user["id"], card["recipient_name"], __import__("json").dumps(card))).fetchone()
    return {"id": str(row["id"]), "card": card}


# ── Simulation ────────────────────────────────────────────────────────────
class SimulateIn(BaseModel):
    persona_id: str = Field(max_length=64)
    draft: str = Field(min_length=1, max_length=1000)
    context: str | None = Field(default=None, max_length=300)

    @field_validator("draft")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Write a message first")
        return v.strip()


@api.post("/simulate", dependencies=mutating)
def simulate(body: SimulateIn, request: Request, user: dict | None = Depends(optional_user)):
    card, demo = _get_persona(body.persona_id, user)
    if user:
        _use_ai(f"user:{user['id']}", config.AI_CALLS_PER_HOUR_USER)
    else:
        _use_ai(client_subject(request), config.AI_CALLS_PER_HOUR_GUEST)
    result = _ai_call(pipeline.simulate, body.draft, card, body.context)
    if user and not demo:
        with connect() as conn:
            conn.execute("insert into simulations (user_id, persona_id, draft, result) values (%s, %s, %s, %s::jsonb)",
                         (user["id"], body.persona_id, body.draft, __import__("json").dumps(result)))
    return {"persona_id": body.persona_id, "recipient_name": card["recipient_name"], "draft": body.draft, **result}


@api.get("/personas/{persona_id}/simulations")
def history(persona_id: UUID, user: dict = Depends(require_user)):
    with connect() as conn:
        rows = conn.execute("select id, draft, result, created_at from simulations where persona_id = %s and user_id = %s order by created_at desc limit 20",
                            (persona_id, user["id"])).fetchall()
    return [{"id": str(r["id"]), "draft": r["draft"], "created_at": r["created_at"].isoformat(), **r["result"]} for r in rows]


# ── Your data ─────────────────────────────────────────────────────────────
@api.get("/account/export")
def export(user: dict = Depends(require_user)):
    with connect() as conn:
        personas = conn.execute("select id, card, created_at from personas where user_id = %s", (user["id"],)).fetchall()
        sims = conn.execute("select persona_id, draft, result, created_at from simulations where user_id = %s", (user["id"],)).fetchall()
    return {
        "account": {"name": user["name"], "email": user["email"]},
        "personas": [{"id": str(p["id"]), "created_at": p["created_at"].isoformat(), "card": p["card"]} for p in personas],
        "simulations": [{"persona_id": str(s["persona_id"]), "draft": s["draft"], "created_at": s["created_at"].isoformat(), "result": s["result"]} for s in sims],
    }


class DeleteAccount(BaseModel):
    password: str = Field(max_length=200)


@api.post("/account/delete", dependencies=mutating)
def delete_account(body: DeleteAccount, request: Request, response: Response, user: dict = Depends(require_user)):
    with connect() as conn:
        row = conn.execute("select password_hash from users where id = %s", (user["id"],)).fetchone()
        if not verify_password(body.password, row["password_hash"]):
            raise HTTPException(401, "Wrong password")
        conn.execute("delete from users where id = %s", (user["id"],))  # personas, history and sessions cascade
    response.delete_cookie("aurasync_session", path="/")
    return {"ok": True}


app.include_router(api)


@app.get("/get-app/android", include_in_schema=False)
def android_app():
    """Always points at the newest APK, so the QR code never needs to change."""
    return RedirectResponse("https://github.com/NeerajGupta18/AuraSync/releases/latest/download/aurasync.apk", status_code=307)

# The React app (web/dist) is served by the CDN on Vercel; unknown paths fall back to index.html.
_dist = Path(__file__).resolve().parent.parent / "web" / "dist"
if _dist.is_dir():
    app.frontend("/", directory=str(_dist), fallback="index.html")

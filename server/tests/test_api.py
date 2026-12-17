import os
import re

import pytest

os.environ.setdefault("DATABASE_URL", "postgresql://postgres@127.0.0.1:5499/aurasync_test")
if not re.search(r"@(localhost|127\.0\.0\.1)[:/]", os.environ["DATABASE_URL"]):
    raise RuntimeError("Tests erase data: use a local database")

from fastapi.testclient import TestClient  # noqa: E402

from server import db, llm, pipeline  # noqa: E402
from server.demo import DEMO_PERSONAS  # noqa: E402
from server.main import app  # noqa: E402

H = {"x-aurasync": "1"}
CHAT = open(os.path.join(os.path.dirname(__file__), "..", "..", "web", "public", "demo-chats", "arjun.txt"), encoding="utf-8").read()

FAKE_CARD = {
    "formality": {"level": "casual", "uses_slang": True, "uses_emoji": True, "avg_message_length": "short", "preferred_greeting": "Hey"},
    "emotional": {"known_stressors": ["exams"], "positive_triggers": ["cricket"], "sensitivity_notes": [], "current_mood_context": "busy"},
    "interests": {"primary_interests": ["cricket"], "academic_or_work_context": "student", "recurring_topics": ["exams"]},
    "communication": {"responds_well_to": ["humour"], "dislikes": ["lectures"], "typical_response_speed": "fast", "multi_message_sender": True},
    "knowledge": {"assumed_shared_knowledge": [], "recipient_specific_knowledge": [], "potential_knowledge_gaps": []},
    "one_line_summary": "A busy student.", "dos": ["be brief"], "donts": ["lecture"], "confidence": "high",
}
FAKE_SIM = {"friction_score": 8.6, "alerts": [{"alert_type": "tone", "severity": "high", "phrase_flagged": "We need to talk", "explanation": "Sounds alarming", "suggestion": "Say why"}],
            "predicted_reaction": "bro what happened??", "emotional_impact": "Anxious", "knowledge_gap_flags": [], "rewritten_message": "Hey! Quick chat later?", "rewrite_explanation": "Softer"}
seen_prompts: list[str] = []


@pytest.fixture(autouse=True, scope="module")
def setup():
    with db.connect() as conn:
        conn.execute("drop schema public cascade; create schema public;")

    def fake(system, user, temperature=0.2, max_tokens=2500):
        seen_prompts.append(user)
        return dict(FAKE_SIM) if "Draft message" in user else dict(FAKE_CARD)

    llm.complete_json = fake
    yield


def client():
    return TestClient(app)


def signup(c, email):
    r = c.post("/api/auth/signup", json={"name": "Neha", "email": email, "password": "password123"}, headers=H)
    assert r.status_code == 200, r.text


def test_demo_personas_are_valid_cards():
    for p in DEMO_PERSONAS:
        pipeline.PersonaCard(**{k: v for k, v in p.items() if k not in ("id", "relationship")})


def test_guest_can_simulate_with_a_demo_persona():
    with client() as c:
        assert len(c.get("/api/demo/personas").json()) == 3
        r = c.post("/api/simulate", json={"persona_id": "demo-arjun", "draft": "We need to talk."}, headers=H)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["friction_score"] == 9 and body["friction_level"] == "critical" and body["send_recommendation"] == "reconsider"


def test_requests_without_header_are_refused():
    with client() as c:
        assert c.post("/api/simulate", json={"persona_id": "demo-arjun", "draft": "hi"}).status_code == 403


def test_upload_requires_account_and_consent():
    with client() as c:
        files = {"file": ("chat.txt", CHAT.encode(), "text/plain")}
        assert c.post("/api/personas/upload", files=files, data={"consent": "true"}, headers=H).status_code == 401
        signup(c, "a@example.com")
        assert c.post("/api/personas/upload", files=files, data={"consent": "false"}, headers=H).status_code == 422


def test_upload_stores_only_the_card_and_redacts():
    with client() as c:
        c.post("/api/auth/login", json={"email": "a@example.com", "password": "password123"}, headers=H)
        seen_prompts.clear()
        r = c.post("/api/personas/upload", files={"file": ("chat.txt", CHAT.encode(), "text/plain")}, data={"consent": "true", "user_alias": "You"}, headers=H)
        assert r.status_code == 200, r.text
        card = r.json()["card"]
        assert card["recipient_name"] == "Arjun Mehta" and card["retrieved_chunks"] > 0
        assert "98765" not in seen_prompts[0]  # the demo chat contains a phone number
        with db.connect() as conn:
            tables = {t["table_name"] for t in conn.execute("select table_name from information_schema.tables where table_schema='public'").fetchall()}
        assert not any("chat" in t or "message" in t for t in tables)


def test_personas_are_private_and_history_is_saved():
    with client() as a, client() as b:
        a.post("/api/auth/login", json={"email": "a@example.com", "password": "password123"}, headers=H)
        pid = a.get("/api/personas").json()[0]["id"]
        assert a.post("/api/simulate", json={"persona_id": pid, "draft": "We need to talk."}, headers=H).status_code == 200
        assert len(a.get(f"/api/personas/{pid}/simulations").json()) == 1
        signup(b, "b@example.com")
        assert b.get(f"/api/personas/{pid}").status_code == 404
        assert b.post("/api/simulate", json={"persona_id": pid, "draft": "hi"}, headers=H).status_code == 404
        assert b.delete(f"/api/personas/{pid}", headers=H).status_code == 404


def test_bad_login_and_lockout():
    with client() as c:
        for _ in range(8):
            assert c.post("/api/auth/login", json={"email": "b@example.com", "password": "wrong-pass"}, headers=H).status_code == 401
        assert c.post("/api/auth/login", json={"email": "b@example.com", "password": "password123"}, headers=H).status_code == 429


def test_export_and_delete_account():
    with client() as c:
        c.post("/api/auth/login", json={"email": "a@example.com", "password": "password123"}, headers=H)
        data = c.get("/api/account/export").json()
        assert data["personas"] and "password" not in str(data).lower()
        assert c.post("/api/account/delete", json={"password": "nope-nope"}, headers=H).status_code == 401
        assert c.post("/api/account/delete", json={"password": "password123"}, headers=H).status_code == 200
        assert c.get("/api/auth/me").status_code == 401
        with db.connect() as conn:
            assert conn.execute("select count(*) as n from personas").fetchone()["n"] == 0


def test_android_download_link():
    with client() as c:
        r = c.get("/get-app/android", follow_redirects=False)
        assert r.status_code == 307 and r.headers["location"].endswith("/releases/latest/download/aurasync.apk")


def test_rejects_files_that_are_not_chats():
    with client() as c:
        signup(c, "c@example.com")
        r = c.post("/api/personas/upload", files={"file": ("x.txt", b"hello world", "text/plain")}, data={"consent": "true"}, headers=H)
        assert r.status_code == 422

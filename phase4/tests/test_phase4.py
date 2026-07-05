"""
AuraSync Phase 4 — Test Suite
Tests all API endpoints using FastAPI's TestClient (no real server needed).
LLM calls are mocked so no API key is required.

Run with: python tests/test_phase4.py
or:        pytest tests/ -v
"""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("LLM_MODEL", "gpt-4o-mini")
os.environ.setdefault("SIM_TEMPERATURE", "0.4")
os.environ.setdefault("FRICTION_THRESHOLD", "6")

PERSONA_PATH = Path(__file__).parent.parent / "sample_data" / "persona_arjun_mehta.json"

# Sample LLM response for simulation (what the mock returns)
MOCK_SIM_RESPONSE = {
    "friction_score": 8,
    "friction_level": "high",
    "alerts": [
        {
            "alert_type": "urgency",
            "severity": "high",
            "phrase_flagged": "immediately",
            "explanation": "Arjun is stressed about deadlines — this adds pressure",
            "suggestion": "when you get a chance"
        },
        {
            "alert_type": "tone",
            "severity": "medium",
            "phrase_flagged": "Send me",
            "explanation": "Demanding phrasing without empathy",
            "suggestion": "Could you share"
        }
    ],
    "predicted_reaction": "Bhai seriously? I'm already drowning here.",
    "emotional_impact": "Creates resentment and adds to existing stress.",
    "knowledge_gap_flags": ["User may not know Arjun has 3 assignments due"],
    "rewritten_message": "Hey bro, when you get a chance could you share the notes?",
    "rewrite_explanation": "Removed urgency, added empathy and casual tone.",
    "send_recommendation": "reconsider"
}

MOCK_PERSONA_RESPONSE = {
    "formality": {"level": "casual", "uses_slang": True, "uses_emoji": True,
                  "avg_message_length": "short", "preferred_greeting": "Hey bro"},
    "emotional": {"known_stressors": ["deadlines"], "positive_triggers": ["cricket"],
                  "sensitivity_notes": ["dislikes urgency"], "current_mood_context": "stressed"},
    "interests": {"primary_interests": ["cricket", "CS"], "academic_or_work_context": "CS student",
                  "recurring_topics": ["exams", "cricket"]},
    "communication": {"responds_well_to": ["casual tone"], "dislikes": ["demanding language"],
                      "typical_response_speed": "fast", "multi_message_sender": True},
    "knowledge": {"assumed_shared_knowledge": ["cricket"], "recipient_specific_knowledge": ["notes"],
                  "potential_knowledge_gaps": ["deadline details"]},
    "one_line_summary": "Casual CS student who values empathy.",
    "dos": ["Use casual language", "Acknowledge stress", "Reference cricket"],
    "donts": ["Use urgency", "Be demanding", "Send formal messages"],
    "confidence": "high"
}


def get_test_client():
    """Create a TestClient with a temp persona store directory."""
    from api.app import create_app
    from fastapi.testclient import TestClient

    # Point persona store to a temp dir for tests
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR    = Path(tmpdir) / "personas"
        s_router.PERSONA_DIR    = Path(tmpdir) / "personas"
        s_router.SIMULATION_DIR = Path(tmpdir) / "history"
        p_router.PERSONA_DIR.mkdir()
        s_router.SIMULATION_DIR.mkdir()

        # Copy sample persona so /simulate tests can load it
        sample_persona = json.loads(PERSONA_PATH.read_text())
        persona_file = p_router.PERSONA_DIR / "persona_arjun_mehta.json"
        persona_file.write_text(json.dumps(sample_persona))

        app = create_app()
        client = TestClient(app, raise_server_exceptions=True)
        return client, Path(tmpdir)


# ─────────────────────────────────────────────────────────────────────────────
# Tests
# ─────────────────────────────────────────────────────────────────────────────

passed = failed = 0

def ok(msg):
    global passed; passed += 1; print(f"  ✓ {msg}")

def fail(msg, e):
    global failed; failed += 1; print(f"  ✗ {msg}: {e}")


def test_health_endpoint():
    from api.app import create_app
    from fastapi.testclient import TestClient
    client = TestClient(create_app())
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "llm_provider" in data
    assert "llm_model" in data
    ok("GET /health → 200, correct fields")

def test_root_endpoint():
    from api.app import create_app
    from fastapi.testclient import TestClient
    client = TestClient(create_app())
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    ok("GET / → 200")

def test_list_personas_empty():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        client = TestClient(create_app())
        r = client.get("/personas")
        assert r.status_code == 200
        assert r.json() == []
    ok("GET /personas (empty) → 200, empty list")

def test_list_personas_with_data():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        # Plant a persona file
        sample = json.loads(PERSONA_PATH.read_text())
        (Path(tmpdir) / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        r = client.get("/personas")
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 1
        assert data[0]["recipient_name"] == "Arjun Mehta"
    ok("GET /personas → 200, returns 1 persona")

def test_get_persona_found():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        sample = json.loads(PERSONA_PATH.read_text())
        (Path(tmpdir) / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        r = client.get("/personas/Arjun Mehta")
        assert r.status_code == 200
        data = r.json()
        assert data["recipient_name"] == "Arjun Mehta"
    ok("GET /personas/{name} → 200, correct persona")

def test_get_persona_not_found():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        client = TestClient(create_app())
        r = client.get("/personas/Nobody Here")
        assert r.status_code == 404
    ok("GET /personas/{unknown} → 404")

def test_delete_persona():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        sample = json.loads(PERSONA_PATH.read_text())
        (Path(tmpdir) / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        r = client.delete("/personas/Arjun Mehta")
        assert r.status_code == 200
        assert "deleted" in r.json()["message"].lower()
        # Verify it's gone
        r2 = client.get("/personas/Arjun Mehta")
        assert r2.status_code == 404
    ok("DELETE /personas/{name} → 200, persona removed")

def test_delete_persona_not_found():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        client = TestClient(create_app())
        r = client.delete("/personas/Nobody")
        assert r.status_code == 404
    ok("DELETE /personas/{unknown} → 404")

def test_simulate_persona_not_found():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        s_router.PERSONA_DIR = Path(tmpdir)
        s_router.SIMULATION_DIR = Path(tmpdir) / "hist"; s_router.SIMULATION_DIR.mkdir()
        client = TestClient(create_app())
        r = client.post("/simulate", json={
            "draft_message": "Hey", "recipient_name": "Unknown Person"
        })
        assert r.status_code == 404
    ok("POST /simulate (no persona) → 404")

def test_simulate_success():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR    = Path(tmpdir) / "p"; p_router.PERSONA_DIR.mkdir()
        s_router.PERSONA_DIR    = p_router.PERSONA_DIR
        s_router.SIMULATION_DIR = Path(tmpdir) / "h"; s_router.SIMULATION_DIR.mkdir()
        sample = json.loads(PERSONA_PATH.read_text())
        (p_router.PERSONA_DIR / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        with patch("api.routers.simulate.llm_complete_json", return_value=MOCK_SIM_RESPONSE):
            r = client.post("/simulate", json={
                "draft_message": "Send me your notes immediately",
                "recipient_name": "Arjun Mehta"
            })
        assert r.status_code == 200
        data = r.json()
        assert data["friction_score"] == 8
        assert data["friction_level"] == "high"
        assert len(data["alerts"]) == 2
        assert data["send_recommendation"] == "reconsider"
        assert "rewritten_message" in data
        assert "predicted_reaction" in data
    ok("POST /simulate → 200, correct friction report")

def test_simulate_response_schema():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR    = Path(tmpdir) / "p"; p_router.PERSONA_DIR.mkdir()
        s_router.PERSONA_DIR    = p_router.PERSONA_DIR
        s_router.SIMULATION_DIR = Path(tmpdir) / "h"; s_router.SIMULATION_DIR.mkdir()
        sample = json.loads(PERSONA_PATH.read_text())
        (p_router.PERSONA_DIR / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        with patch("api.routers.simulate.llm_complete_json", return_value=MOCK_SIM_RESPONSE):
            r = client.post("/simulate", json={
                "draft_message": "hello",
                "recipient_name": "Arjun Mehta"
            })
        data = r.json()
        required = ["friction_score","friction_level","alerts","predicted_reaction",
                    "emotional_impact","knowledge_gap_flags","rewritten_message",
                    "rewrite_explanation","send_recommendation","simulated_at"]
        for key in required:
            assert key in data, f"Missing key: {key}"
    ok("POST /simulate → all required response fields present")

def test_simulate_low_friction():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR    = Path(tmpdir) / "p"; p_router.PERSONA_DIR.mkdir()
        s_router.PERSONA_DIR    = p_router.PERSONA_DIR
        s_router.SIMULATION_DIR = Path(tmpdir) / "h"; s_router.SIMULATION_DIR.mkdir()
        sample = json.loads(PERSONA_PATH.read_text())
        (p_router.PERSONA_DIR / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        low_friction = {**MOCK_SIM_RESPONSE,
                       "friction_score": 2, "friction_level": "low",
                       "alerts": [], "send_recommendation": "send"}
        with patch("api.routers.simulate.llm_complete_json", return_value=low_friction):
            r = client.post("/simulate", json={
                "draft_message": "Hey bro, hope you're doing well! Chat later?",
                "recipient_name": "Arjun Mehta"
            })
        data = r.json()
        assert data["friction_score"] == 2
        assert data["send_recommendation"] == "send"
        assert data["alerts"] == []
    ok("POST /simulate (low friction message) → score=2, send")

def test_simulate_saves_history():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR    = Path(tmpdir) / "p"; p_router.PERSONA_DIR.mkdir()
        s_router.PERSONA_DIR    = p_router.PERSONA_DIR
        s_router.SIMULATION_DIR = Path(tmpdir) / "h"; s_router.SIMULATION_DIR.mkdir()
        sample = json.loads(PERSONA_PATH.read_text())
        (p_router.PERSONA_DIR / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        with patch("api.routers.simulate.llm_complete_json", return_value=MOCK_SIM_RESPONSE):
            client.post("/simulate", json={
                "draft_message": "test message",
                "recipient_name": "Arjun Mehta"
            })
        history_files = list(s_router.SIMULATION_DIR.glob("*.json"))
        assert len(history_files) == 1
    ok("POST /simulate → result JSON saved to history")

def test_simulation_history_endpoint():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    import api.routers.simulate as s_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR    = Path(tmpdir) / "p"; p_router.PERSONA_DIR.mkdir()
        s_router.PERSONA_DIR    = p_router.PERSONA_DIR
        s_router.SIMULATION_DIR = Path(tmpdir) / "h"; s_router.SIMULATION_DIR.mkdir()
        sample = json.loads(PERSONA_PATH.read_text())
        (p_router.PERSONA_DIR / "persona_arjun_mehta.json").write_text(json.dumps(sample))
        client = TestClient(create_app())
        with patch("api.routers.simulate.llm_complete_json", return_value=MOCK_SIM_RESPONSE):
            client.post("/simulate", json={
                "draft_message": "test", "recipient_name": "Arjun Mehta"
            })
        r = client.get("/simulate/history/Arjun Mehta")
        assert r.status_code == 200
        history = r.json()
        assert len(history) == 1
        assert history[0]["friction_score"] == 8
    ok("GET /simulate/history/{name} → 200, history entry present")

def test_upload_non_txt_rejected():
    from api.app import create_app
    from fastapi.testclient import TestClient
    import api.routers.personas as p_router
    with tempfile.TemporaryDirectory() as tmpdir:
        p_router.PERSONA_DIR = Path(tmpdir)
        client = TestClient(create_app())
        r = client.post("/personas/upload",
            files={"file": ("chat.csv", b"some,csv,data", "text/csv")},
            data={"user_alias": "You"}
        )
        assert r.status_code == 422
    ok("POST /personas/upload (non-.txt) → 422")

def test_schemas_serialisable():
    from api.schemas import SimulateResponse, AlertResponse
    resp = SimulateResponse(
        recipient_name="Arjun", draft_message="test",
        friction_score=5, friction_level="medium",
        alerts=[AlertResponse(alert_type="tone", severity="medium",
                              phrase_flagged="test", explanation="test", suggestion=None)],
        predicted_reaction="hmm", emotional_impact="slight",
        knowledge_gap_flags=[], rewritten_message="better test",
        rewrite_explanation="improved", send_recommendation="revise",
        simulated_at="2024-01-01T00:00:00"
    )
    import json
    j = json.dumps(resp.model_dump())
    assert "friction_score" in j
    ok("API schemas: SimulateResponse is JSON-serialisable")

def test_config_loads():
    from api.config import Config
    assert Config.LLM_MODEL == "gpt-4o-mini"
    assert Config.SIM_TEMPERATURE == 0.4
    assert isinstance(Config.PORT, int)
    ok("Config: loads correctly")


# ─────────────────────────────────────────────────────────────────────────────
# Runner
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not PERSONA_PATH.exists():
        print(f"\n  ERROR: Sample persona not found: {PERSONA_PATH}\n")
        sys.exit(1)

    tests = [
        test_health_endpoint,
        test_root_endpoint,
        test_list_personas_empty,
        test_list_personas_with_data,
        test_get_persona_found,
        test_get_persona_not_found,
        test_delete_persona,
        test_delete_persona_not_found,
        test_simulate_persona_not_found,
        test_simulate_success,
        test_simulate_response_schema,
        test_simulate_low_friction,
        test_simulate_saves_history,
        test_simulation_history_endpoint,
        test_upload_non_txt_rejected,
        test_schemas_serialisable,
        test_config_loads,
    ]

    print("\n" + "═" * 60)
    print("  AuraSync Phase 4 — Test Suite")
    print("═" * 60)

    for t in tests:
        try:
            t()
            pass
        except Exception as e:
            fail(t.__name__, e)

    print("═" * 60)
    print(f"  Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("  (Upload/LLM tests use mocks — no API key needed)")
    print("═" * 60 + "\n")
    sys.exit(0 if failed == 0 else 1)

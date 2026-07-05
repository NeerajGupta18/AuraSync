"""
AuraSync Phase 3 — Test Suite
Tests everything that does NOT require an API key:
  - Pydantic models (request + result)
  - Prompt builder
  - Persona loader (file-based)
  - Formatter (no crash)
  - Config loading
  - Friction level / recommendation helpers

Run with: python tests/test_phase3.py
or:        pytest tests/ -v
"""

import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("LLM_MODEL", "gpt-4o-mini")

PERSONA_PATH = Path(__file__).parent.parent / "sample_data" / "persona_arjun_mehta.json"


def _load_persona() -> dict:
    with open(PERSONA_PATH) as f:
        return json.load(f)


def _sample_result_dict() -> dict:
    return {
        "recipient_name": "Arjun Mehta",
        "draft_message": "Send me your notes immediately",
        "simulated_at": datetime.utcnow(),
        "friction_score": 8,
        "friction_level": "high",
        "alerts": [
            {
                "alert_type": "urgency",
                "severity": "high",
                "phrase_flagged": "immediately",
                "explanation": "Arjun is already stressed and this word adds pressure",
                "suggestion": "when you get a chance",
            },
            {
                "alert_type": "tone",
                "severity": "medium",
                "phrase_flagged": "Send me",
                "explanation": "Demanding phrasing without empathy or greeting",
                "suggestion": "Could you share",
            },
        ],
        "predicted_reaction": "Bhai seriously? I'm drowning here and now this. Might just ignore it.",
        "emotional_impact": "Creates resentment and adds to existing stress.",
        "knowledge_gap_flags": ["User may not know Arjun has 3 assignments due this week"],
        "rewritten_message": "Hey bro, I know you're swamped but when you get a chance could you share the notes? No rush!",
        "rewrite_explanation": "Removed urgency, added empathy, used casual tone matching Arjun's style.",
        "send_recommendation": "reconsider",
    }


# ─────────────────────────────────────────────────────────────────────────────
# Config tests
# ─────────────────────────────────────────────────────────────────────────────

def test_config_loads():
    from simulation.config import Config
    assert Config.LLM_MODEL == "gpt-4o-mini"
    assert Config.SIM_TEMPERATURE == 0.4
    assert Config.FRICTION_THRESHOLD == 6
    print("  ✓ Config: loads with correct defaults")

def test_config_validate_passes():
    from simulation.config import Config
    errors = Config.validate()
    assert errors == []
    print("  ✓ Config: validate() passes with placeholder key")

def test_config_provider():
    from simulation.config import Config
    assert Config.llm_provider() == "openai"
    print("  ✓ Config: provider detection correct")


# ─────────────────────────────────────────────────────────────────────────────
# Model tests
# ─────────────────────────────────────────────────────────────────────────────

def test_simulation_request_valid():
    from simulation.models import SimulationRequest
    req = SimulationRequest(
        draft_message="Send me your notes",
        recipient_name="Arjun Mehta",
    )
    assert req.draft_message == "Send me your notes"
    assert req.context_note is None
    print("  ✓ SimulationRequest: validates correctly")

def test_simulation_result_valid():
    from simulation.models import SimulationResult
    result = SimulationResult(**_sample_result_dict())
    assert result.friction_score == 8
    assert result.friction_level == "high"
    assert len(result.alerts) == 2
    assert result.send_recommendation == "reconsider"
    print("  ✓ SimulationResult: validates with 2 alerts")

def test_result_has_high_friction():
    from simulation.models import SimulationResult
    result = SimulationResult(**_sample_result_dict())
    assert result.has_high_friction is True
    print("  ✓ SimulationResult: has_high_friction property works")

def test_result_alert_count():
    from simulation.models import SimulationResult
    result = SimulationResult(**_sample_result_dict())
    assert result.alert_count == 2
    print("  ✓ SimulationResult: alert_count property works")

def test_result_to_dict_serialisable():
    from simulation.models import SimulationResult
    result = SimulationResult(**_sample_result_dict())
    d = result.to_dict()
    assert isinstance(d, dict)
    assert isinstance(d["simulated_at"], str)
    assert d["friction_score"] == 8
    json.dumps(d)   # must not raise
    print("  ✓ SimulationResult: to_dict() is JSON-serialisable")

def test_cognitive_friction_alert_valid():
    from simulation.models import CognitiveFrictionAlert
    alert = CognitiveFrictionAlert(
        alert_type="urgency",
        severity="high",
        phrase_flagged="immediately",
        explanation="Adds pressure to an already stressed person",
        suggestion="when you get a chance",
    )
    assert alert.severity == "high"
    print("  ✓ CognitiveFrictionAlert: validates correctly")

def test_low_friction_result():
    from simulation.models import SimulationResult
    d = _sample_result_dict()
    d["friction_score"] = 1
    d["friction_level"] = "low"
    d["send_recommendation"] = "send"
    d["alerts"] = []
    result = SimulationResult(**d)
    assert result.has_high_friction is False
    assert result.alert_count == 0
    print("  ✓ SimulationResult: low friction result correct")


# ─────────────────────────────────────────────────────────────────────────────
# Prompt builder tests
# ─────────────────────────────────────────────────────────────────────────────

def test_prompt_contains_draft():
    from simulation.prompts import build_simulation_prompt
    persona = _load_persona()
    _, user_p = build_simulation_prompt("Send me your notes immediately", persona)
    assert "Send me your notes immediately" in user_p
    print("  ✓ Prompts: draft message present in user prompt")

def test_prompt_contains_recipient():
    from simulation.prompts import build_simulation_prompt
    persona = _load_persona()
    _, user_p = build_simulation_prompt("hello", persona)
    assert "Arjun Mehta" in user_p
    print("  ✓ Prompts: recipient name present in user prompt")

def test_prompt_contains_stressors():
    from simulation.prompts import build_simulation_prompt
    persona = _load_persona()
    _, user_p = build_simulation_prompt("hello", persona)
    assert "assignment deadlines" in user_p or "deadline" in user_p
    print("  ✓ Prompts: stressors from persona present in prompt")

def test_prompt_contains_schema():
    from simulation.prompts import build_simulation_prompt
    persona = _load_persona()
    _, user_p = build_simulation_prompt("hello", persona)
    assert "friction_score" in user_p
    assert "rewritten_message" in user_p
    assert "send_recommendation" in user_p
    print("  ✓ Prompts: JSON schema fields present in prompt")

def test_system_prompt_contains_tom():
    from simulation.prompts import TOM_SYSTEM_PROMPT
    assert "Theory of Mind" in TOM_SYSTEM_PROMPT
    assert "STATE_USER" in TOM_SYSTEM_PROMPT
    assert "STATE_RECIPIENT" in TOM_SYSTEM_PROMPT
    print("  ✓ Prompts: system prompt contains ToM framework references")

def test_prompt_with_context_note():
    from simulation.prompts import build_simulation_prompt
    persona = _load_persona()
    _, user_p = build_simulation_prompt("hello", persona, context_note="He just failed an exam")
    assert "He just failed an exam" in user_p
    print("  ✓ Prompts: context_note injected into prompt")

def test_prompt_without_context_note():
    from simulation.prompts import build_simulation_prompt
    persona = _load_persona()
    _, user_p = build_simulation_prompt("hello", persona, context_note=None)
    assert "Additional context" not in user_p
    print("  ✓ Prompts: no context section when context_note is None")


# ─────────────────────────────────────────────────────────────────────────────
# Persona loader tests
# ─────────────────────────────────────────────────────────────────────────────

def test_load_persona_from_file():
    from simulation.persona_loader import load_persona_from_file
    persona = load_persona_from_file(PERSONA_PATH)
    assert persona["recipient_name"] == "Arjun Mehta"
    assert "formality" in persona
    assert "emotional" in persona
    print("  ✓ PersonaLoader: load_persona_from_file works")

def test_load_persona_missing_file():
    from simulation.persona_loader import load_persona_from_file
    try:
        load_persona_from_file("/nonexistent/path.json")
        assert False, "Should raise FileNotFoundError"
    except FileNotFoundError:
        print("  ✓ PersonaLoader: FileNotFoundError for missing file")

def test_load_persona_invalid_json():
    from simulation.persona_loader import load_persona_from_file
    with tempfile.NamedTemporaryFile(suffix=".json", mode="w", delete=False) as f:
        f.write('{"no_recipient_name": true}')
        tmp = f.name
    try:
        load_persona_from_file(tmp)
        assert False, "Should raise ValueError"
    except ValueError:
        print("  ✓ PersonaLoader: ValueError for invalid persona JSON")

def test_resolve_persona_from_file():
    from simulation.persona_loader import resolve_persona
    persona = resolve_persona(
        recipient_name="Arjun Mehta",
        json_path=str(PERSONA_PATH),
    )
    assert persona["recipient_name"] == "Arjun Mehta"
    print("  ✓ PersonaLoader: resolve_persona from explicit path")


# ─────────────────────────────────────────────────────────────────────────────
# Simulator helper tests (no LLM call)
# ─────────────────────────────────────────────────────────────────────────────

def test_friction_level_helper():
    from simulation.simulator import _friction_level
    assert _friction_level(0)  == "none"
    assert _friction_level(1)  == "low"
    assert _friction_level(2)  == "low"
    assert _friction_level(3)  == "medium"
    assert _friction_level(5)  == "medium"
    assert _friction_level(6)  == "high"
    assert _friction_level(7)  == "high"
    assert _friction_level(8)  == "critical"
    assert _friction_level(10) == "critical"
    print("  ✓ Simulator: _friction_level all boundaries correct")

def test_recommendation_helper():
    from simulation.simulator import _recommendation
    assert _recommendation(0)  == "send"
    assert _recommendation(3)  == "send"
    assert _recommendation(4)  == "revise"
    assert _recommendation(6)  == "revise"
    assert _recommendation(7)  == "reconsider"
    assert _recommendation(10) == "reconsider"
    print("  ✓ Simulator: _recommendation thresholds correct")


# ─────────────────────────────────────────────────────────────────────────────
# Formatter test (just checks it doesn't crash)
# ─────────────────────────────────────────────────────────────────────────────

def test_formatter_no_crash():
    from simulation.models import SimulationResult
    from simulation.formatter import print_result, print_compact
    result = SimulationResult(**_sample_result_dict())
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        print_result(result)
        print_compact(result)
    output = buf.getvalue()
    assert "Arjun Mehta" in output
    assert "8/10" in output
    print("  ✓ Formatter: print_result and print_compact run without error")


# ─────────────────────────────────────────────────────────────────────────────
# Sample persona integrity test
# ─────────────────────────────────────────────────────────────────────────────

def test_sample_persona_integrity():
    persona = _load_persona()
    required = ["recipient_name", "formality", "emotional", "interests",
                "communication", "knowledge", "dos", "donts", "one_line_summary"]
    for key in required:
        assert key in persona, f"Missing key: {key}"
    assert persona["formality"]["level"] == "casual"
    assert len(persona["dos"]) == 3
    assert len(persona["donts"]) == 3
    print(f"  ✓ Sample persona: all required keys present, integrity OK")


# ─────────────────────────────────────────────────────────────────────────────
# Runner
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not PERSONA_PATH.exists():
        print(f"\n  ERROR: Sample persona not found at {PERSONA_PATH}")
        print("  It should be included in sample_data/ — check your zip extraction.")
        sys.exit(1)

    tests = [
        test_config_loads,
        test_config_validate_passes,
        test_config_provider,
        test_simulation_request_valid,
        test_simulation_result_valid,
        test_result_has_high_friction,
        test_result_alert_count,
        test_result_to_dict_serialisable,
        test_cognitive_friction_alert_valid,
        test_low_friction_result,
        test_prompt_contains_draft,
        test_prompt_contains_recipient,
        test_prompt_contains_stressors,
        test_prompt_contains_schema,
        test_system_prompt_contains_tom,
        test_prompt_with_context_note,
        test_prompt_without_context_note,
        test_load_persona_from_file,
        test_load_persona_missing_file,
        test_load_persona_invalid_json,
        test_resolve_persona_from_file,
        test_friction_level_helper,
        test_recommendation_helper,
        test_formatter_no_crash,
        test_sample_persona_integrity,
    ]

    print("\n" + "═" * 58)
    print("  AuraSync Phase 3 — Test Suite")
    print("═" * 58)

    passed = failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except Exception as e:
            print(f"  ✗ {t.__name__}: {e}")
            failed += 1

    print("═" * 58)
    print(f"  Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("  (LLM simulation tests skipped — run run_phase3.py to test end-to-end)")
    print("═" * 58 + "\n")
    sys.exit(0 if failed == 0 else 1)

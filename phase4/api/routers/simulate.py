"""
AuraSync Phase 4 — Simulation Router
Handles:
  POST /simulate   — run ToM simulation on a draft message
  GET  /simulate/history/{recipient_name} — list past simulations
"""

from __future__ import annotations
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, status

from ..config import Config
from ..llm_client import llm_complete_json
from ..schemas import SimulateRequest, SimulateResponse, AlertResponse

router = APIRouter(prefix="/simulate", tags=["Simulation"])

# Persona store — always relative to phase4 root, not CWD
_ROOT          = Path(__file__).parent.parent.parent
PERSONA_DIR    = _ROOT / "persona_store"
SIMULATION_DIR = _ROOT / "simulation_history"
PERSONA_DIR.mkdir(exist_ok=True)
SIMULATION_DIR.mkdir(exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# ToM prompt (self-contained — no dependency on Phase 3 package)
# ─────────────────────────────────────────────────────────────────────────────

_SYSTEM = """\
You are a Theory of Mind simulation engine.
Inhabit the mental state of the recipient described in the Persona Card below.
Evaluate the draft message through their eyes — their emotions, communication
preferences, current stress, and knowledge.
Return ONLY valid JSON. No preamble, no markdown fences.
friction_score: integer 0-10. send_recommendation: send|revise|reconsider.
severity: low|medium|high. alert_type: tone|assumption|knowledge_gap|urgency|emotional_trigger.
"""

def _build_user_prompt(draft: str, persona: dict, context_note: Optional[str]) -> str:
    def _join(lst):
        return "; ".join(lst) if lst else "none mentioned"

    f  = persona.get("formality", {})
    em = persona.get("emotional", {})
    co = persona.get("communication", {})
    kn = persona.get("knowledge", {})
    name = persona.get("recipient_name", "the recipient")

    ctx = f"\nExtra context: {context_note}" if context_note else ""

    return f"""Draft message: "{draft}"{ctx}

Persona: {name}
Summary: {persona.get("one_line_summary","")}
Formality: {f.get("level","?")} | Slang: {"yes" if f.get("uses_slang") else "no"} | Emoji: {"yes" if f.get("uses_emoji") else "no"}
Greeting style: {f.get("preferred_greeting","not specified")}
Current mood: {em.get("current_mood_context","not specified")}
Stressors: {_join(em.get("known_stressors",[]))}
Positive triggers: {_join(em.get("positive_triggers",[]))}
Dislikes in communication: {_join(co.get("dislikes",[]))}
Responds well to: {_join(co.get("responds_well_to",[]))}
Knowledge gaps: {_join(kn.get("potential_knowledge_gaps",[]))}
DOs: {_join(persona.get("dos",[]))}
DON'Ts: {_join(persona.get("donts",[]))}

Return this JSON:
{{
  "friction_score": <0-10>,
  "friction_level": "<none|low|medium|high|critical>",
  "alerts": [
    {{"alert_type":"<type>","severity":"<low|medium|high>","phrase_flagged":"<phrase or null>",
      "explanation":"<why for {name}>","suggestion":"<alternative or null>"}}
  ],
  "predicted_reaction": "<how {name} reacts — in their voice>",
  "emotional_impact": "<one sentence on emotional effect>",
  "knowledge_gap_flags": ["<assumption sender makes>"],
  "rewritten_message": "<optimised version>",
  "rewrite_explanation": "<what changed and why>",
  "send_recommendation": "<send|revise|reconsider>"
}}"""


def _friction_level(score: int) -> str:
    if score == 0:   return "none"
    if score <= 2:   return "low"
    if score <= 5:   return "medium"
    if score <= 7:   return "high"
    return "critical"


def _recommendation(score: int) -> str:
    if score <= 3:  return "send"
    if score <= 6:  return "revise"
    return "reconsider"


# ─────────────────────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────────────────────

@router.post("", response_model=SimulateResponse,
             summary="Run Theory of Mind simulation on a draft message")
async def simulate(body: SimulateRequest):
    """
    Core AuraSync endpoint.
    Evaluates a draft message against the stored persona of the recipient.
    Returns friction score, alerts, predicted reaction, and an optimised rewrite.
    """
    # ── Load persona ─────────────────────────────────────────────────────
    safe = re.sub(r"[^a-z0-9_]", "_", body.recipient_name.lower().strip())
    persona_path = PERSONA_DIR / f"persona_{safe}.json"

    # Also try the sample_data directory for development
    if not persona_path.exists():
        persona_path = Path("./sample_data") / f"persona_{safe}.json"

    if not persona_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"No persona found for '{body.recipient_name}'. "
                "Upload a chat export first via POST /personas/upload"
            )
        )

    with open(persona_path, encoding="utf-8") as f:
        persona = json.load(f)

    # ── Run simulation ───────────────────────────────────────────────────
    try:
        user_prompt = _build_user_prompt(body.draft_message, persona, body.context_note)
        raw = llm_complete_json(_SYSTEM, user_prompt,
                                temperature=Config.SIM_TEMPERATURE, max_tokens=2000)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="LLM returned invalid JSON. Check your API key and model."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Simulation failed: {str(e)}"
        )

    # ── Build response ────────────────────────────────────────────────────
    score = max(0, min(10, int(raw.get("friction_score", 5))))
    level = raw.get("friction_level") or _friction_level(score)
    rec   = raw.get("send_recommendation") or _recommendation(score)

    valid_levels = {"none","low","medium","high","critical"}
    valid_recs   = {"send","revise","reconsider"}
    if level not in valid_levels: level = _friction_level(score)
    if rec   not in valid_recs:   rec   = _recommendation(score)

    alerts = []
    for a in raw.get("alerts", []):
        try:
            alerts.append(AlertResponse(
                alert_type    = a.get("alert_type", "tone"),
                severity      = a.get("severity", "medium"),
                phrase_flagged= a.get("phrase_flagged"),
                explanation   = a.get("explanation", ""),
                suggestion    = a.get("suggestion"),
            ))
        except Exception:
            pass

    now = datetime.utcnow().isoformat()
    response = SimulateResponse(
        recipient_name       = body.recipient_name,
        draft_message        = body.draft_message,
        friction_score       = score,
        friction_level       = level,
        alerts               = alerts,
        predicted_reaction   = raw.get("predicted_reaction", ""),
        emotional_impact     = raw.get("emotional_impact", ""),
        knowledge_gap_flags  = raw.get("knowledge_gap_flags", []),
        rewritten_message    = raw.get("rewritten_message", body.draft_message),
        rewrite_explanation  = raw.get("rewrite_explanation", ""),
        send_recommendation  = rec,
        simulated_at         = now,
    )

    # ── Save to history ───────────────────────────────────────────────────
    ts   = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    hist = SIMULATION_DIR / f"{safe}_{ts}.json"
    with open(hist, "w", encoding="utf-8") as f:
        json.dump(response.model_dump(), f, ensure_ascii=False, indent=2)

    return response


@router.get("/history/{recipient_name}",
            summary="List past simulations for a recipient")
async def simulation_history(recipient_name: str, limit: int = 10):
    """Return the last N simulation results for a recipient."""
    safe = re.sub(r"[^a-z0-9_]", "_", recipient_name.lower().strip())
    files = sorted(SIMULATION_DIR.glob(f"{safe}_*.json"), reverse=True)[:limit]
    results = []
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                data = json.load(fh)
            results.append({
                "simulated_at":      data.get("simulated_at"),
                "draft_message":     data.get("draft_message", "")[:80],
                "friction_score":    data.get("friction_score"),
                "friction_level":    data.get("friction_level"),
                "send_recommendation": data.get("send_recommendation"),
                "alert_count":       len(data.get("alerts", [])),
            })
        except Exception:
            continue
    return results

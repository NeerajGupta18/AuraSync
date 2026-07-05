"""
AuraSync Phase 3 — ToM Simulator
Orchestrates the full simulation pipeline:
  1. Load persona (from JSON or MongoDB)
  2. Build two-state ToM prompt
  3. Call LLM
  4. Parse + validate result with Pydantic
  5. Return SimulationResult
"""

from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config import Config


# ─────────────────────────────────────────────────────────────────────────────
# Friction level from score
# ─────────────────────────────────────────────────────────────────────────────

def _friction_level(score: int) -> str:
    if score == 0:          return "none"
    if score <= 2:          return "low"
    if score <= 5:          return "medium"
    if score <= 7:          return "high"
    return "critical"


def _recommendation(score: int) -> str:
    if score <= 3:   return "send"
    if score <= 6:   return "revise"
    return "reconsider"


# ─────────────────────────────────────────────────────────────────────────────
# Main simulation function
# ─────────────────────────────────────────────────────────────────────────────

def simulate(
    request: SimulationRequest,
    verbose: bool = True,
    save_output: bool = True,
    output_dir: str | Path = "./output",
) -> SimulationResult:
    """
    Run the full Theory of Mind simulation for a draft message.

    Args:
        request    : SimulationRequest with draft, recipient name, and optional paths.
        verbose    : Print progress to stdout.
        save_output: Save the result JSON to output_dir.
        output_dir : Where to save result JSON files.

    Returns:
        SimulationResult with friction analysis, alerts, prediction, and rewrite.
    """

    from .llm_client import llm_complete_json
    from .models import SimulationRequest, SimulationResult, CognitiveFrictionAlert
    from .persona_loader import resolve_persona
    from .prompts import build_simulation_prompt

    def log(msg: str):
        if verbose:
            print(f"  {msg}")

    # ── Step 1: Load persona ──────────────────────────────────────────────
    log("Step 1/4 — Loading persona card...")
    persona = resolve_persona(
        recipient_name=request.recipient_name,
        json_path=request.persona_json_path,
    )
    log(f"         Persona loaded for: {persona['recipient_name']} "
        f"[confidence: {persona.get('confidence', '?')}]")

    # ── Step 2: Build prompt ──────────────────────────────────────────────
    log("Step 2/4 — Building two-state ToM prompt...")
    system_prompt, user_prompt = build_simulation_prompt(
        draft_message=request.draft_message,
        persona=persona,
        context_note=request.context_note,
    )
    log(f"         Draft: \"{request.draft_message[:60]}{'...' if len(request.draft_message) > 60 else ''}\"")

    # ── Step 3: LLM call ─────────────────────────────────────────────────
    log("Step 3/4 — Running Theory of Mind simulation via LLM...")
    try:
        raw = llm_complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=Config.SIM_TEMPERATURE,
            max_tokens=2000,
        )
    except json.JSONDecodeError as e:
        raise ValueError(
            f"LLM returned non-JSON output. Check your API key and model.\n"
            f"JSON error: {e}"
        )

    # ── Step 4: Parse + validate ──────────────────────────────────────────
    log("Step 4/4 — Parsing and validating simulation result...")

    # Parse alerts
    alerts = []
    for a in raw.get("alerts", []):
        try:
            alerts.append(CognitiveFrictionAlert(**a))
        except Exception:
            pass  # skip malformed alert entries

    # Compute/correct friction level and recommendation
    score = max(0, min(10, int(raw.get("friction_score", 5))))
    level = raw.get("friction_level") or _friction_level(score)
    rec   = raw.get("send_recommendation") or _recommendation(score)

    # Validate enum values
    valid_levels = {"none", "low", "medium", "high", "critical"}
    valid_recs   = {"send", "revise", "reconsider"}
    if level not in valid_levels:
        level = _friction_level(score)
    if rec not in valid_recs:
        rec = _recommendation(score)

    result = SimulationResult(
        recipient_name       = request.recipient_name,
        draft_message        = request.draft_message,
        simulated_at         = datetime.utcnow(),
        friction_score       = score,
        friction_level       = level,
        alerts               = alerts,
        predicted_reaction   = raw.get("predicted_reaction", ""),
        emotional_impact     = raw.get("emotional_impact", ""),
        knowledge_gap_flags  = raw.get("knowledge_gap_flags", []),
        rewritten_message    = raw.get("rewritten_message", request.draft_message),
        rewrite_explanation  = raw.get("rewrite_explanation", ""),
        send_recommendation  = rec,
    )

    log(f"         Friction score: {result.friction_score}/10 "
        f"({result.friction_level}) | Alerts: {result.alert_count} | "
        f"Recommendation: {result.send_recommendation.upper()}")

    # ── Save output ───────────────────────────────────────────────────────
    if save_output:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_name = request.recipient_name.lower().replace(" ", "_")
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        out_path = output_dir / f"simulation_{safe_name}_{ts}.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(result.to_dict(), f, ensure_ascii=False, indent=2, default=str)
        log(f"         Result saved → {out_path}")

    return result


# ─────────────────────────────────────────────────────────────────────────────
# Convenience: simulate from raw strings (no need to build request manually)
# ─────────────────────────────────────────────────────────────────────────────

def check_aura(
    draft_message: str,
    recipient_name: str,
    persona_json_path: Optional[str] = None,
    context_note: Optional[str] = None,
    verbose: bool = True,
):
    """
    One-liner API for the ToM simulation.
    This is the function Phase 4 (FastAPI) will call.

    Example:
        result = check_aura(
            draft_message="Send me your notes immediately",
            recipient_name="Arjun Mehta",
        )
    """
    from .models import SimulationRequest
    request = SimulationRequest(
        draft_message=draft_message,
        recipient_name=recipient_name,
        persona_json_path=persona_json_path,
        context_note=context_note,
    )
    return simulate(request, verbose=verbose)

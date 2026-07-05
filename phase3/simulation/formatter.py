"""
AuraSync Phase 3 — Result Formatter
Pretty-prints SimulationResult to the terminal with colour-coded output.
"""

from __future__ import annotations
from .models import SimulationResult


# ANSI colours (degrade gracefully on terminals that don't support them)
_RED    = "\033[91m"
_YELLOW = "\033[93m"
_GREEN  = "\033[92m"
_CYAN   = "\033[96m"
_BOLD   = "\033[1m"
_DIM    = "\033[2m"
_RESET  = "\033[0m"


def _severity_colour(severity: str) -> str:
    return {"high": _RED, "medium": _YELLOW, "low": _DIM}.get(severity, "")


def _score_colour(score: int) -> str:
    if score >= 7:  return _RED
    if score >= 4:  return _YELLOW
    return _GREEN


def _rec_colour(rec: str) -> str:
    return {"send": _GREEN, "revise": _YELLOW, "reconsider": _RED}.get(rec, "")


def print_result(result: SimulationResult) -> None:
    """Print a full SimulationResult to stdout in a readable format."""
    W = 62
    sc = _score_colour(result.friction_score)
    rc = _rec_colour(result.send_recommendation)

    print()
    print(_BOLD + "═" * W + _RESET)
    print(_BOLD + "  AuraSync — Cognitive Friction Report" + _RESET)
    print("═" * W)
    print(f"  Recipient : {result.recipient_name}")
    print(f"  Draft     : \"{result.draft_message[:50]}{'...' if len(result.draft_message)>50 else ''}\"")
    print()

    # Friction score bar
    bar_filled = round(result.friction_score * 4)
    bar_empty  = 40 - bar_filled
    bar = sc + "█" * bar_filled + _RESET + _DIM + "░" * bar_empty + _RESET
    print(f"  Friction  : {sc}{result.friction_score}/10{_RESET}  {bar}  "
          f"{sc}{result.friction_level.upper()}{_RESET}")
    print()

    # Recommendation
    print(f"  Verdict   : {rc}{_BOLD}{result.send_recommendation.upper()}{_RESET}")
    print()

    # Alerts
    if result.alerts:
        print(f"  {_BOLD}Cognitive Alerts ({result.alert_count}){_RESET}")
        print("  " + "─" * (W - 2))
        for i, alert in enumerate(result.alerts, 1):
            sc2 = _severity_colour(alert.severity)
            print(f"  {i}. [{sc2}{alert.severity.upper()}{_RESET}] "
                  f"{_BOLD}{alert.alert_type}{_RESET}")
            if alert.phrase_flagged:
                print(f"     Flagged  : \"{alert.phrase_flagged}\"")
            print(f"     Why      : {alert.explanation}")
            if alert.suggestion:
                print(f"     Instead  : \"{alert.suggestion}\"")
            print()
    else:
        print(f"  {_GREEN}No friction alerts detected.{_RESET}")
        print()

    # Predicted reaction
    print(f"  {_BOLD}Predicted reaction{_RESET}")
    print("  " + "─" * (W - 2))
    print(f"  \"{result.predicted_reaction}\"")
    print()
    print(f"  Emotional impact: {result.emotional_impact}")
    print()

    # Knowledge gaps
    if result.knowledge_gap_flags:
        print(f"  {_BOLD}Knowledge gap flags{_RESET}")
        print("  " + "─" * (W - 2))
        for gap in result.knowledge_gap_flags:
            print(f"  ⚠  {gap}")
        print()

    # Rewrite
    print(f"  {_BOLD}Suggested rewrite{_RESET}")
    print("  " + "─" * (W - 2))
    print(f"  \"{result.rewritten_message}\"")
    print()
    print(f"  {_DIM}{result.rewrite_explanation}{_RESET}")
    print()
    print("═" * W)
    print()


def print_compact(result: SimulationResult) -> None:
    """One-line compact summary of a simulation result."""
    sc = _score_colour(result.friction_score)
    rc = _rec_colour(result.send_recommendation)
    print(
        f"  {result.recipient_name} | "
        f"Score: {sc}{result.friction_score}/10{_RESET} "
        f"({result.friction_level}) | "
        f"{result.alert_count} alert(s) | "
        f"Verdict: {rc}{result.send_recommendation.upper()}{_RESET}"
    )

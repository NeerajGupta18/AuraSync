#!/usr/bin/env python3
"""
AuraSync Phase 2 — CLI Entrypoint

Usage:
    python run_phase2.py --input sample_data/chat_whatsapp.json
    python run_phase2.py --input chat.json --output output/ --no-mongo
    python run_phase2.py --check-config
    python run_phase2.py --list
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from persona.config import Config


def print_config_check():
    print("\n  AuraSync Phase 2 — Config Check")
    print("  " + "─" * 50)
    print(Config.summary())
    errors = Config.validate()
    if errors:
        print()
        for e in errors:
            print(f"  ERROR: {e}")
        print()
        print("  → Copy .env.example to .env and fill in your API key.")
        sys.exit(1)
    else:
        print("\n  Config looks good.")


def print_persona_summary(card) -> None:
    print("\n" + "═" * 60)
    print("  AuraSync — Cognitive Persona Card")
    print("═" * 60)
    print(f"  Recipient  : {card.recipient_name}")
    print(f"  Summary    : {card.one_line_summary}")
    print(f"  Confidence : {card.confidence}")
    print()
    print(f"  Formality  : {card.formality.level}  |  "
          f"Emoji: {'yes' if card.formality.uses_emoji else 'no'}  |  "
          f"Slang: {'yes' if card.formality.uses_slang else 'no'}")
    print(f"  Msg length : {card.formality.avg_message_length}")
    if card.formality.preferred_greeting:
        print(f"  Greeting   : \"{card.formality.preferred_greeting}\"")
    print()
    print(f"  Interests  : {', '.join(card.interests.primary_interests)}")
    if card.interests.academic_or_work_context:
        print(f"  Context    : {card.interests.academic_or_work_context}")
    print()
    print(f"  Stressors  : {', '.join(card.emotional.known_stressors)}")
    print(f"  Positives  : {', '.join(card.emotional.positive_triggers)}")
    if card.emotional.current_mood_context:
        print(f"  Mood now   : {card.emotional.current_mood_context}")
    print()
    print("  DO:")
    for d in card.dos:
        print(f"    + {d}")
    print("  AVOID:")
    for d in card.donts:
        print(f"    - {d}")
    print()
    if card.knowledge.potential_knowledge_gaps:
        print("  Knowledge gaps (False Belief flags):")
        for g in card.knowledge.potential_knowledge_gaps:
            print(f"    ⚠  {g}")
    print("═" * 60 + "\n")


def cmd_list():
    try:
        from persona.store import list_personas
        personas = list_personas()
        if not personas:
            print("\n  No personas stored in MongoDB yet.\n")
            return
        print(f"\n  Stored personas ({len(personas)}):")
        for p in personas:
            print(f"    • {p['recipient_name']}  "
                  f"[{p.get('confidence','?')} confidence, "
                  f"{p.get('source_message_count','?')} msgs, "
                  f"generated {str(p.get('generated_at',''))[:10]}]")
        print()
    except ConnectionError as e:
        print(f"\n  MongoDB not available: {e}\n")


def main():
    parser = argparse.ArgumentParser(
        description="AuraSync Phase 2 — Extract a Cognitive Persona Card from a chat JSON"
    )
    parser.add_argument("--input",  "-i", help="Path to Phase 1 JSON file")
    parser.add_argument("--output", "-o", default="./output",
                        help="Output directory for persona JSON (default: ./output)")
    parser.add_argument("--no-mongo", action="store_true",
                        help="Skip MongoDB, save to JSON file only")
    parser.add_argument("--check-config", action="store_true",
                        help="Validate .env config and exit")
    parser.add_argument("--list", action="store_true",
                        help="List all personas stored in MongoDB")
    parser.add_argument("--quiet", "-q", action="store_true",
                        help="Suppress progress output")

    args = parser.parse_args()

    if args.check_config:
        print_config_check()
        return

    if args.list:
        cmd_list()
        return

    if not args.input:
        parser.print_help()
        sys.exit(1)

    # Validate config before doing anything expensive
    errors = Config.validate()
    if errors:
        print("\n  Config errors:")
        for e in errors:
            print(f"    • {e}")
        print("\n  Run: python run_phase2.py --check-config\n")
        sys.exit(1)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"\n  ERROR: File not found: {input_path}\n", file=sys.stderr)
        sys.exit(1)

    print(f"\n  Starting Phase 2 persona extraction...")
    print(f"  Input: {input_path}")
    print(f"  LLM:   {Config.llm_provider()} / {Config.LLM_MODEL}\n")

    try:
        from persona.extractor import extract_persona
        result = extract_persona(
            phase1_json_path=input_path,
            output_dir=args.output,
            use_mongodb=not args.no_mongo,
            verbose=not args.quiet,
        )

        if not args.quiet:
            print_persona_summary(result.card)

        print(f"  Persona saved → {result.json_path}")
        if result.mongo_saved:
            print(f"  MongoDB: saved under '{result.card.recipient_name}'")
        print(f"  Chunks: {result.chunk_count} ingested, "
              f"{result.rag_chunk_count} retrieved via RAG\n")

    except (ValueError, Exception) as e:
        print(f"\n  ERROR: {e}\n", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

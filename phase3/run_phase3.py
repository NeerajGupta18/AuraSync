#!/usr/bin/env python3
"""
AuraSync Phase 3 — CLI Entrypoint

Usage:
    # Single message check
    python run_phase3.py --recipient "Arjun Mehta" \
        --draft "Send me your notes immediately"

    # With persona file path
    python run_phase3.py --recipient "Arjun Mehta" \
        --persona sample_data/persona_arjun_mehta.json \
        --draft "Send me your notes immediately"

    # Interactive mode (type messages one by one)
    python run_phase3.py --recipient "Arjun Mehta" --interactive

    # Batch mode (evaluate multiple drafts from a file)
    python run_phase3.py --recipient "Arjun Mehta" --batch drafts.txt

    # Check config
    python run_phase3.py --check-config
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from simulation.config import Config


def cmd_check_config():
    print("\n  AuraSync Phase 3 — Config Check")
    print("  " + "─" * 50)
    print(Config.summary())
    errors = Config.validate()
    if errors:
        print()
        for e in errors:
            print(f"  ERROR: {e}")
        print("\n  → Copy .env.example to .env and fill in your API key.")
        sys.exit(1)
    print("\n  Config looks good.\n")


def cmd_single(args):
    from simulation.simulator import check_aura
    from simulation.formatter import print_result

    print(f"\n  Running ToM simulation for: {args.recipient}")
    print(f"  LLM: {Config.llm_provider()} / {Config.LLM_MODEL}\n")

    result = check_aura(
        draft_message=args.draft,
        recipient_name=args.recipient,
        persona_json_path=args.persona,
        context_note=args.context,
        verbose=not args.quiet,
    )

    print_result(result)


def cmd_interactive(args):
    from simulation.simulator import check_aura
    from simulation.formatter import print_result

    print(f"\n  AuraSync — Interactive Mode")
    print(f"  Recipient : {args.recipient}")
    print(f"  LLM       : {Config.llm_provider()} / {Config.LLM_MODEL}")
    print(f"  Type 'quit' to exit, 'clear' to reset.\n")

    while True:
        try:
            draft = input("  Your draft message > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Exiting.")
            break

        if draft.lower() in ("quit", "exit", "q"):
            break
        if draft.lower() == "clear":
            print("\033[2J\033[H")
            continue
        if not draft:
            continue

        try:
            result = check_aura(
                draft_message=draft,
                recipient_name=args.recipient,
                persona_json_path=args.persona,
                verbose=False,
            )
            print_result(result)
        except Exception as e:
            print(f"\n  ERROR: {e}\n")


def cmd_batch(args):
    from simulation.simulator import check_aura
    from simulation.formatter import print_compact, print_result

    batch_file = Path(args.batch)
    if not batch_file.exists():
        print(f"\n  ERROR: Batch file not found: {batch_file}\n", file=sys.stderr)
        sys.exit(1)

    drafts = [line.strip() for line in batch_file.read_text().splitlines()
              if line.strip() and not line.startswith("#")]

    if not drafts:
        print("\n  No drafts found in batch file.\n")
        return

    print(f"\n  Batch simulation: {len(drafts)} messages → {args.recipient}\n")

    for i, draft in enumerate(drafts, 1):
        print(f"  [{i}/{len(drafts)}] \"{draft[:50]}...\"")
        try:
            result = check_aura(
                draft_message=draft,
                recipient_name=args.recipient,
                persona_json_path=args.persona,
                verbose=False,
            )
            if args.verbose:
                print_result(result)
            else:
                print_compact(result)
        except Exception as e:
            print(f"  ERROR: {e}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="AuraSync Phase 3 — Theory of Mind simulation engine"
    )
    parser.add_argument("--recipient", "-r",
                        help="Recipient name (must match a persona card)")
    parser.add_argument("--draft", "-d",
                        help="The draft message to evaluate")
    parser.add_argument("--persona", "-p",
                        help="Path to persona JSON file (optional — auto-discovers if not set)")
    parser.add_argument("--context", "-c",
                        help="Optional context note for the simulation")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Interactive mode — type messages one by one")
    parser.add_argument("--batch", "-b",
                        help="Batch mode — path to a .txt file with one draft per line")
    parser.add_argument("--check-config", action="store_true",
                        help="Validate .env config and exit")
    parser.add_argument("--quiet", "-q", action="store_true",
                        help="Suppress step-by-step progress output")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Full output in batch mode")

    args = parser.parse_args()

    if args.check_config:
        cmd_check_config()
        return

    # Validate config before any expensive operation
    errors = Config.validate()
    if errors:
        print("\n  Config errors:")
        for e in errors:
            print(f"    • {e}")
        print("\n  Run: python run_phase3.py --check-config\n")
        sys.exit(1)

    if not args.recipient:
        parser.print_help()
        print("\n  ERROR: --recipient is required.\n")
        sys.exit(1)

    if args.interactive:
        cmd_interactive(args)
    elif args.batch:
        cmd_batch(args)
    elif args.draft:
        cmd_single(args)
    else:
        parser.print_help()
        print("\n  ERROR: Provide --draft, --interactive, or --batch.\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

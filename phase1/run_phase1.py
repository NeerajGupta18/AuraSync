#!/usr/bin/env python3
"""
AuraSync Phase 1 — CLI Entrypoint

Usage:
    python run_phase1.py --input sample_data/chat_whatsapp.txt
    python run_phase1.py --input chat.txt --output output/my_chat.json
    python run_phase1.py --input chat.txt --user "You" --recipient "Arjun Mehta"
    python run_phase1.py --input chat.txt --preview
"""

import argparse
import json
import sys
from pathlib import Path

# Allow running from project root or phase1 directory
sys.path.insert(0, str(Path(__file__).parent))

from ingestion import parse_chat, structure_conversation, save_structured_json


def print_summary(data: dict) -> None:
    """Print a human-readable summary to the terminal."""
    meta = data["meta"]
    stats = data["statistics"]

    print("\n" + "═" * 56)
    print("  AuraSync — Phase 1 Parse Summary")
    print("═" * 56)
    print(f"  User alias   : {meta['user_alias']}")
    print(f"  Recipient    : {meta['recipient_name']}")
    print(f"  Date range   : {meta['date_start'][:10]} → {meta['date_end'][:10]}")
    print(f"  Duration     : {stats['duration_days']} days")
    print(f"  Total msgs   : {stats['total_messages']}  ({stats['total_turns']} turns)")
    print()
    print(f"  {'':20}  {'User':>8}  {'Recipient':>10}")
    print(f"  {'─'*20}  {'─'*8}  {'─'*10}")
    print(f"  {'Messages':20}  {stats['user']['message_count']:>8}  {stats['recipient']['message_count']:>10}")
    print(f"  {'Avg words/msg':20}  {stats['user']['avg_words_per_message']:>8}  {stats['recipient']['avg_words_per_message']:>10}")
    print(f"  {'Avg burst length':20}  {stats['user']['avg_burst_length']:>8}  {stats['recipient']['avg_burst_length']:>10}")
    print()
    print(f"  User top words      : {', '.join(stats['user']['top_words'][:6])}")
    print(f"  Recipient top words : {', '.join(stats['recipient']['top_words'][:6])}")

    if meta["parse_warnings"]:
        print()
        print("  Warnings:")
        for w in meta["parse_warnings"]:
            print(f"    ⚠  {w}")

    print("═" * 56 + "\n")


def preview_messages(data: dict, n: int = 8) -> None:
    """Print the first n parsed messages."""
    print(f"\n  First {n} parsed messages:\n")
    for msg in data["messages"][:n]:
        role_tag = "[USER]" if msg["sender_role"] == "user" else "[RECV]"
        ts = msg["timestamp"][:16].replace("T", " ")
        print(f"  {ts}  {role_tag}  {msg['sender']}")
        print(f"           {msg['text'][:80]}{'...' if len(msg['text']) > 80 else ''}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description="AuraSync Phase 1 — Parse a WhatsApp chat export to structured JSON"
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to the WhatsApp .txt export file"
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output JSON path (default: output/<input_filename>.json)"
    )
    parser.add_argument(
        "--user",
        default=None,
        help="Your sender name in the chat (default: auto-detect 'You')"
    )
    parser.add_argument(
        "--recipient",
        default=None,
        help="Recipient's name (default: auto-detect)"
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print the first 8 parsed messages to the terminal"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress summary output"
    )

    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else Path("output") / f"{input_path.stem}.json"

    print(f"\n  Parsing: {input_path}")

    try:
        # --- Step 1: Parse ---
        conv = parse_chat(
            file_path=input_path,
            user_alias=args.user,
            recipient_name=args.recipient,
        )

        # --- Step 2: Structure ---
        structured = structure_conversation(conv)

        # --- Step 3: Save ---
        saved_path = save_structured_json(structured, output_path)
        print(f"  Output saved → {saved_path}")

        # --- Step 4: Summarise ---
        if not args.quiet:
            print_summary(structured)

        if args.preview:
            preview_messages(structured)

    except (FileNotFoundError, ValueError) as e:
        print(f"\n  ERROR: {e}\n", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

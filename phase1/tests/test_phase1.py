"""
AuraSync Phase 1 — Test Suite
Run with: python -m pytest tests/ -v
or:        python tests/test_phase1.py
"""

import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ingestion.parser import (
    parse_chat, clean_text_for_nlp, _parse_timestamp,
    _is_system_message, _normalise_text, ParsedConversation
)
from ingestion.structurer import (
    structure_conversation, group_into_turns, save_structured_json
)


# ─────────────────────────────────────────────
# Fixtures: in-memory sample chats
# ─────────────────────────────────────────────

SAMPLE_12H = """\
12/01/2024, 10:23 AM - You: Hey what's up
12/01/2024, 10:25 AM - Alice: all good! how are you
12/01/2024, 10:26 AM - Alice: btw did you see the game last night?
12/01/2024, 10:27 AM - You: yeah it was amazing!
12/01/2024, 10:28 AM - You: can't believe that last goal
12/01/2024, 10:30 AM - Alice: ikr absolute scenes
"""

SAMPLE_24H = """\
12/01/2024, 10:23 - You: Hello there
12/01/2024, 10:24 - Bob: hey! what's going on
12/01/2024, 10:25 - You: not much, wanted to ask about the project
12/01/2024, 10:26 - Bob: sure, what do you need?
"""

SAMPLE_MULTILINE = """\
12/01/2024, 09:00 AM - You: This is a message
that spans multiple lines
and has three parts
12/01/2024, 09:05 AM - Carol: Got it, thanks!
"""

SAMPLE_WITH_SYSTEM = """\
12/01/2024, 09:00 AM - Messages and calls are end-to-end encrypted.
12/01/2024, 09:01 AM - You: Hello
12/01/2024, 09:02 AM - Dave: Hi there
"""

SAMPLE_WITH_EMOJI = """\
12/01/2024, 10:00 AM - You: Hey 😊 how are you doing?
12/01/2024, 10:01 AM - Eve: Great!! check this out https://example.com 🎉
12/01/2024, 10:02 AM - You: awesome!!!
"""


def _write_temp(content: str) -> Path:
    """Write a string to a temp .txt file and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    )
    tmp.write(content)
    tmp.close()
    return Path(tmp.name)


# ─────────────────────────────────────────────
# Unit tests — parser internals
# ─────────────────────────────────────────────

def test_parse_timestamp_12h():
    ts = _parse_timestamp("12/01/2024", "10:23 AM")
    assert ts == datetime(2024, 1, 12, 10, 23)
    print("  ✓ _parse_timestamp 12h")


def test_parse_timestamp_24h():
    ts = _parse_timestamp("12/01/2024", "22:05")
    assert ts == datetime(2024, 1, 12, 22, 5)
    print("  ✓ _parse_timestamp 24h")


def test_parse_timestamp_narrow_space():
    """U+202F (narrow no-break space) between time and AM/PM."""
    ts = _parse_timestamp("12/01/2024", "10:23\u202fAM")
    assert ts.hour == 10
    print("  ✓ _parse_timestamp narrow no-break space")


def test_is_system_message_encryption():
    assert _is_system_message("Messages and calls are end-to-end encrypted.")
    print("  ✓ _is_system_message: encryption notice")


def test_is_system_message_media_omitted():
    assert _is_system_message("<Media omitted>")
    print("  ✓ _is_system_message: media omitted")


def test_is_system_message_false_positive():
    assert not _is_system_message("Hey what are you doing tonight?")
    print("  ✓ _is_system_message: real message not flagged")


def test_normalise_text_newlines():
    result = _normalise_text("Hello\n\nWorld\n")
    assert result == "Hello World"
    print("  ✓ _normalise_text: collapses newlines")


def test_clean_text_removes_urls():
    cleaned = clean_text_for_nlp("check this https://example.com out")
    assert "https" not in cleaned
    assert "example" not in cleaned
    print("  ✓ clean_text_for_nlp: URL removal")


def test_clean_text_removes_emoji():
    cleaned = clean_text_for_nlp("Hello 😊 World 🎉")
    assert "😊" not in cleaned
    assert "🎉" not in cleaned
    assert "hello" in cleaned
    print("  ✓ clean_text_for_nlp: emoji removal")


def test_clean_text_collapses_punctuation():
    cleaned = clean_text_for_nlp("Really!!!! Are you sure???")
    assert "!!!!" not in cleaned
    assert "???" not in cleaned
    print("  ✓ clean_text_for_nlp: punctuation collapse")


def test_clean_text_lowercase():
    cleaned = clean_text_for_nlp("Hello WORLD")
    assert cleaned == "hello world"
    print("  ✓ clean_text_for_nlp: lowercasing")


# ─────────────────────────────────────────────
# Integration tests — parse_chat
# ─────────────────────────────────────────────

def test_parse_12h_basic():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    assert conv.total_messages == 6
    assert conv.user_alias == "You"
    assert conv.recipient_name == "Alice"
    assert len(conv.user_messages) == 3
    assert len(conv.recipient_messages) == 3
    print("  ✓ parse_chat: 12h format, message counts correct")


def test_parse_24h_basic():
    p = _write_temp(SAMPLE_24H)
    conv = parse_chat(p)
    assert conv.total_messages == 4
    assert conv.user_alias == "You"
    assert conv.recipient_name == "Bob"
    print("  ✓ parse_chat: 24h format")


def test_parse_multiline_message():
    p = _write_temp(SAMPLE_MULTILINE)
    conv = parse_chat(p)
    # The 3-line message should be ONE message
    user_msgs = conv.user_messages
    assert len(user_msgs) == 1
    assert "spans multiple lines" in user_msgs[0].text
    print("  ✓ parse_chat: multi-line messages merged correctly")


def test_parse_system_messages_skipped():
    p = _write_temp(SAMPLE_WITH_SYSTEM)
    conv = parse_chat(p)
    # System message row should be skipped entirely
    texts = [m.text for m in conv.messages]
    assert all("end-to-end" not in t for t in texts)
    print("  ✓ parse_chat: system messages filtered out")


def test_parse_explicit_user_alias():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p, user_alias="You", recipient_name="Alice")
    assert conv.user_alias == "You"
    assert conv.recipient_name == "Alice"
    print("  ✓ parse_chat: explicit alias override works")


def test_parse_timestamps_correct_type():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    for msg in conv.messages:
        assert isinstance(msg.timestamp, datetime)
    print("  ✓ parse_chat: all timestamps are datetime objects")


def test_message_word_counts():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    for msg in conv.messages:
        assert msg.word_count == len(msg.text.split())
        assert msg.char_count == len(msg.text)
    print("  ✓ parse_chat: word/char counts correct")


def test_sender_roles_correct():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    for msg in conv.messages:
        if msg.sender == "You":
            assert msg.sender_role == "user"
        else:
            assert msg.sender_role == "recipient"
    print("  ✓ parse_chat: sender roles assigned correctly")


def test_parse_nonexistent_file():
    try:
        parse_chat("nonexistent_file.txt")
        assert False, "Should have raised FileNotFoundError"
    except FileNotFoundError:
        print("  ✓ parse_chat: FileNotFoundError for missing file")


def test_parse_wrong_extension():
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        f.write(b"some,csv,data")
    try:
        parse_chat(f.name)
        assert False, "Should have raised ValueError"
    except ValueError:
        print("  ✓ parse_chat: ValueError for non-.txt file")


# ─────────────────────────────────────────────
# Integration tests — structurer
# ─────────────────────────────────────────────

def test_group_into_turns_basic():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    turns = group_into_turns(conv.messages)
    # You, Alice, Alice → you, you = 4 turns
    # Turn 0: You (1 msg), Turn 1: Alice (2 msgs), Turn 2: You (2 msgs), Turn 3: Alice (1 msg)
    assert len(turns) == 4
    assert turns[1].message_count == 2   # Alice sent 2 in a row
    assert turns[2].message_count == 2   # You sent 2 in a row
    print("  ✓ group_into_turns: consecutive messages grouped correctly")


def test_structure_conversation_keys():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    result = structure_conversation(conv)
    assert "meta" in result
    assert "statistics" in result
    assert "messages" in result
    assert "conversation_turns" in result
    print("  ✓ structure_conversation: all top-level keys present")


def test_structure_statistics_values():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    result = structure_conversation(conv)
    stats = result["statistics"]
    assert stats["total_messages"] == 6
    assert stats["user"]["message_count"] == 3
    assert stats["recipient"]["message_count"] == 3
    assert isinstance(stats["user"]["avg_words_per_message"], float)
    print("  ✓ structure_conversation: statistics computed correctly")


def test_structure_turn_nlp_text():
    p = _write_temp(SAMPLE_WITH_EMOJI)
    conv = parse_chat(p)
    result = structure_conversation(conv)
    for turn in result["conversation_turns"]:
        nlp = turn["nlp_text"]
        assert "😊" not in nlp
        assert "🎉" not in nlp
        assert "https" not in nlp
    print("  ✓ structure_conversation: nlp_text cleaned in turns")


def test_save_and_reload_json():
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    structured = structure_conversation(conv)

    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = Path(tmpdir) / "output.json"
        saved = save_structured_json(structured, out_path)
        assert saved.exists()

        with open(saved, encoding="utf-8") as f:
            loaded = json.load(f)

        assert loaded["meta"]["recipient_name"] == "Alice"
        assert len(loaded["messages"]) == 6
    print("  ✓ save_structured_json: file saved and reloads correctly")


def test_json_serialisable():
    """Ensure the full output can be serialised to JSON without errors."""
    p = _write_temp(SAMPLE_12H)
    conv = parse_chat(p)
    structured = structure_conversation(conv)
    try:
        json.dumps(structured, default=str)
        print("  ✓ structure_conversation: output is JSON-serialisable")
    except (TypeError, ValueError) as e:
        assert False, f"JSON serialisation failed: {e}"


# ─────────────────────────────────────────────
# End-to-end test on real sample file
# ─────────────────────────────────────────────

def test_full_pipeline_on_sample():
    sample = Path(__file__).parent.parent / "sample_data" / "chat_whatsapp.txt"
    if not sample.exists():
        print("  ⚠  Skipping full pipeline test (sample file not found)")
        return

    conv = parse_chat(sample)
    assert conv.total_messages > 0
    assert conv.recipient_name == "Arjun Mehta"

    structured = structure_conversation(conv)
    assert len(structured["conversation_turns"]) > 0
    assert structured["statistics"]["recipient"]["avg_words_per_message"] > 0

    with tempfile.TemporaryDirectory() as tmpdir:
        out = save_structured_json(structured, Path(tmpdir) / "arjun.json")
        assert out.exists()
        with open(out) as f:
            loaded = json.load(f)
        assert loaded["meta"]["recipient_name"] == "Arjun Mehta"

    print("  ✓ Full pipeline: sample file parsed, structured, and saved correctly")


# ─────────────────────────────────────────────
# Runner
# ─────────────────────────────────────────────

if __name__ == "__main__":
    tests = [
        # Parser internals
        test_parse_timestamp_12h,
        test_parse_timestamp_24h,
        test_parse_timestamp_narrow_space,
        test_is_system_message_encryption,
        test_is_system_message_media_omitted,
        test_is_system_message_false_positive,
        test_normalise_text_newlines,
        test_clean_text_removes_urls,
        test_clean_text_removes_emoji,
        test_clean_text_collapses_punctuation,
        test_clean_text_lowercase,
        # parse_chat
        test_parse_12h_basic,
        test_parse_24h_basic,
        test_parse_multiline_message,
        test_parse_system_messages_skipped,
        test_parse_explicit_user_alias,
        test_parse_timestamps_correct_type,
        test_message_word_counts,
        test_sender_roles_correct,
        test_parse_nonexistent_file,
        test_parse_wrong_extension,
        # structurer
        test_group_into_turns_basic,
        test_structure_conversation_keys,
        test_structure_statistics_values,
        test_structure_turn_nlp_text,
        test_save_and_reload_json,
        test_json_serialisable,
        # End-to-end
        test_full_pipeline_on_sample,
    ]

    print("\n" + "═" * 56)
    print("  AuraSync Phase 1 — Test Suite")
    print("═" * 56)
    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except Exception as e:
            print(f"  ✗ {t.__name__}: {e}")
            failed += 1

    print("═" * 56)
    print(f"  Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("═" * 56 + "\n")
    sys.exit(0 if failed == 0 else 1)

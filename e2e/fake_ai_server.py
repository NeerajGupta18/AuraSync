"""Runs the real app with the AI replaced by fixed answers, for browser tests without an API key."""
import sys
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import llm  # noqa: E402
from server.tests.test_api import FAKE_CARD, FAKE_SIM  # noqa: E402


def fake(system, user, temperature=0.2, max_tokens=2500):
    return dict(FAKE_SIM) if "Draft message" in user else dict(FAKE_CARD)


llm.complete_json = fake
uvicorn.run("server.main:app", host="127.0.0.1", port=int(sys.argv[1]) if len(sys.argv) > 1 else 8000, log_level="warning")

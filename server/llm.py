import json

import httpx

from . import config


class LLMError(Exception):
    pass


def complete_json(system: str, user: str, temperature: float = 0.2, max_tokens: int = 2500) -> dict:
    """One chat completion in JSON mode through Groq's OpenAI-compatible API."""
    if not config.GROQ_API_KEY:
        raise LLMError("GROQ_API_KEY is not set")
    body = {
        "model": config.LLM_MODEL,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    if "gpt-oss" in config.LLM_MODEL:
        body["reasoning_effort"] = "low"
    try:
        res = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            json=body,
            timeout=45,
        )
        res.raise_for_status()
        return json.loads(res.json()["choices"][0]["message"]["content"])
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise LLMError(f"AI request failed: {type(exc).__name__}") from exc

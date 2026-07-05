"""
AuraSync Phase 2 — LLM Client
Thin wrapper that supports:
  - OpenAI (gpt-4o-mini, gpt-4o)
  - Groq   (llama3-70b-8192) via OpenAI-compatible endpoint
  - Google Gemini (gemini-1.5-flash)

Automatically picks the provider from Config.
"""

from __future__ import annotations
import json
import re
from .config import Config


def _get_openai_client():
    """Return an openai.OpenAI client, optionally pointed at Groq."""
    from openai import OpenAI
    kwargs = {"api_key": Config.OPENAI_API_KEY}
    if Config.OPENAI_BASE_URL:
        kwargs["base_url"] = Config.OPENAI_BASE_URL
    return OpenAI(**kwargs)


def _strip_json_fences(text: str) -> str:
    """Remove ```json ... ``` fences that some models add around JSON."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def llm_complete(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
    max_tokens: int = 2000,
) -> str:
    """
    Send a system + user prompt to the configured LLM.
    Returns the raw text response.
    Raises on API errors — let callers handle.
    """
    provider = Config.llm_provider()

    if provider == "openai":
        client = _get_openai_client()
        response = client.chat.completions.create(
            model=Config.LLM_MODEL,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
        )
        return response.choices[0].message.content.strip()

    elif provider == "gemini":
        import google.generativeai as genai
        genai.configure(api_key=Config.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name=Config.LLM_MODEL or "gemini-1.5-flash",
            system_instruction=system_prompt,
        )
        resp = model.generate_content(
            user_prompt,
            generation_config={"temperature": temperature, "max_output_tokens": max_tokens},
        )
        return resp.text.strip()

    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


def llm_complete_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 2000,
) -> dict:
    """
    Like llm_complete but expects JSON output.
    Strips markdown fences, parses, and returns a dict.
    Raises json.JSONDecodeError if the model doesn't return valid JSON.
    """
    raw = llm_complete(system_prompt, user_prompt, temperature, max_tokens)
    cleaned = _strip_json_fences(raw)
    return json.loads(cleaned)

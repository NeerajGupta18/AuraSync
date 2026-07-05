"""
AuraSync Phase 3 — LLM Client
Supports OpenAI, Groq (OpenAI-compatible), and Google Gemini.
"""

from __future__ import annotations
import json
import re
from .config import Config


def _strip_fences(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def llm_complete(system_prompt: str, user_prompt: str,
                 temperature: float = 0.4, max_tokens: int = 2000) -> str:
    provider = Config.llm_provider()

    if provider == "openai":
        from openai import OpenAI
        kwargs: dict = {"api_key": Config.OPENAI_API_KEY}
        if Config.OPENAI_BASE_URL:
            kwargs["base_url"] = Config.OPENAI_BASE_URL
        client = OpenAI(**kwargs)
        resp = client.chat.completions.create(
            model=Config.LLM_MODEL,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
        )
        return resp.choices[0].message.content.strip()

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

    raise ValueError(f"Unknown LLM provider: {provider}")


def llm_complete_json(system_prompt: str, user_prompt: str,
                      temperature: float = 0.4, max_tokens: int = 2000) -> dict:
    raw = llm_complete(system_prompt, user_prompt, temperature, max_tokens)
    return json.loads(_strip_fences(raw))

"""
app/services/text_gen.py — Text generation via Groq (primary) or OpenAI (fallback).

Supported functions:
  generate_caption(topic, tone, platform, brand_voice) → str
  generate_script(topic, duration_secs, platform, brand_voice) → str
  generate_quote(topic, tone) → str
  generate_insights_summary(metrics_json) → str
  _chat_completion(messages, model) → str  (internal)
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
_settings = get_settings()

# ── Model constants ────────────────────────────────────────────────────────────
GROQ_API_BASE = "https://api.groq.com/openai/v1"
GROQ_MODEL = "llama3-70b-8192"

OPENAI_API_BASE = "https://api.openai.com/v1"
OPENAI_MODEL = "gpt-4o-mini"


async def _chat_completion(
    messages: list[dict[str, str]],
    temperature: float = 0.75,
    max_tokens: int = 1024,
) -> str:
    """
    Internal helper — calls Groq or OpenAI chat completions endpoint.
    Falls back to OpenAI if USE_GROQ=False or Groq call fails.
    """
    async def _call_groq() -> str:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{GROQ_API_BASE}/chat/completions",
                headers={"Authorization": f"Bearer {_settings.GROQ_API_KEY}"},
                json={
                    "model": GROQ_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()

    async def _call_openai() -> str:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{OPENAI_API_BASE}/chat/completions",
                headers={"Authorization": f"Bearer {_settings.OPENAI_API_KEY}"},
                json={
                    "model": OPENAI_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()

    if _settings.USE_GROQ:
        try:
            return await _call_groq()
        except Exception as exc:
            logger.warning("Groq failed (%s), falling back to OpenAI", exc)
            return await _call_openai()
    else:
        return await _call_openai()


async def generate_caption(
    topic: str,
    tone: str = "engaging",
    platform: str = "instagram",
    brand_voice: str = "authentic",
) -> str:
    """Generate a social media caption optimised for the target platform."""
    messages = [
        {
            "role": "system",
            "content": (
                f"You are an expert social media copywriter. "
                f"Brand voice: {brand_voice}. "
                f"Write captions for {platform} in a {tone} tone. "
                "Be concise, punchy, and include a strong CTA."
            ),
        },
        {
            "role": "user",
            "content": f"Write a compelling {platform} caption about: {topic}",
        },
    ]
    return await _chat_completion(messages, max_tokens=300)


async def generate_script(
    topic: str,
    duration_secs: int = 30,
    platform: str = "instagram",
    brand_voice: str = "authentic",
) -> str:
    """Generate a short-form video script (Reels / TikTok / Shorts)."""
    messages = [
        {
            "role": "system",
            "content": (
                f"You are a pro video scriptwriter for {platform}. "
                f"Brand voice: {brand_voice}. "
                f"Write scripts for {duration_secs}-second videos. "
                "Include hook, body, and CTA sections clearly labelled."
            ),
        },
        {
            "role": "user",
            "content": f"Write a {duration_secs}s video script about: {topic}",
        },
    ]
    return await _chat_completion(messages, max_tokens=600)


async def generate_quote(topic: str, tone: str = "inspiring") -> str:
    """Generate a shareable quote card text."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a thought leader and motivational writer. "
                "Generate one short, punchy, original quote (1–2 lines max)."
            ),
        },
        {
            "role": "user",
            "content": f"Create an {tone} quote about: {topic}",
        },
    ]
    return await _chat_completion(messages, max_tokens=100, temperature=0.9)


async def generate_insights_summary(metrics_json: dict[str, Any]) -> str:
    """Generate a human-readable narrative from raw analytics metrics."""
    import json

    messages = [
        {
            "role": "system",
            "content": (
                "You are a social media strategist. Analyse the following "
                "engagement metrics and write a concise, actionable 3-paragraph "
                "summary with recommendations for the creator."
            ),
        },
        {
            "role": "user",
            "content": f"Metrics data:\n{json.dumps(metrics_json, indent=2)}",
        },
    ]
    return await _chat_completion(messages, max_tokens=500, temperature=0.6)


async def raw_llm_call(prompt: str, system: str = "", max_tokens: int = 1024) -> str:
    """Generic LLM call for use by other services (e.g. bias_scan.py)."""
    messages: list[dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return await _chat_completion(messages, max_tokens=max_tokens, temperature=0.3)

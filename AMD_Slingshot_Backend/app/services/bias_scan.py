"""
app/services/bias_scan.py — LLM-based inclusion and bias checker.

Uses text_gen.raw_llm_call() to detect:
  • Gender bias
  • Cultural stereotypes
  • Exclusionary language
  • Inauthenticity markers

Returns structured JSON compatible with ScanResult.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from app.models.scan import FlagSeverity, InclusionFlag, PlatformFitScore, ScanResult
from app.services import text_gen
from app.utils.prompt_builder import build_scan_prompt

logger = logging.getLogger(__name__)

_PLATFORMS = ["instagram", "twitter", "linkedin", "facebook"]


def _parse_flag(raw: dict[str, Any]) -> InclusionFlag | None:
    try:
        return InclusionFlag(
            flag_type=raw.get("flag_type", "unknown"),
            severity=FlagSeverity(raw.get("severity", "low")),
            excerpt=raw.get("excerpt", ""),
            suggestion=raw.get("suggestion", ""),
        )
    except Exception as exc:
        logger.warning("Could not parse flag: %s | raw=%s", exc, raw)
        return None


def _parse_platform_fit(raw: dict[str, Any]) -> PlatformFitScore | None:
    try:
        return PlatformFitScore(
            platform=raw["platform"],
            score=float(raw.get("score", 50.0)),
            rationale=raw.get("rationale", ""),
        )
    except Exception as exc:
        logger.warning("Could not parse platform_fit: %s | raw=%s", exc, raw)
        return None


async def scan_content(text: str, platform: str | None = None) -> ScanResult:
    """
    Run the inclusion / bias scan on the given text.

    Returns:
        ScanResult with flags, authenticity_score, and platform_fit scores.
    """
    prompt = build_scan_prompt(text, platform or "general")

    system = (
        "You are an expert DEI (Diversity, Equity, and Inclusion) content auditor "
        "and social media strategist. Analyse the provided content and return a "
        "structured JSON object ONLY — no explanation, no markdown code fences.\n\n"
        "JSON schema:\n"
        "{\n"
        '  "authenticity_score": <0-100 float>,\n'
        '  "overall_safe": <bool>,\n'
        '  "flags": [\n'
        '    { "flag_type": str, "severity": "low"|"medium"|"high", '
        '"excerpt": str, "suggestion": str }\n'
        "  ],\n"
        '  "platform_fit": [\n'
        '    { "platform": str, "score": <0-100 float>, "rationale": str }\n'
        "  ],\n"
        '  "summary": str\n'
        "}"
    )

    raw_response = await text_gen.raw_llm_call(prompt, system=system, max_tokens=1200)

    # Strip possible markdown fences if the LLM ignores our instruction
    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = "\n".join(cleaned.split("\n")[1:])
        if cleaned.endswith("```"):
            cleaned = cleaned[: cleaned.rfind("```")]

    try:
        parsed: dict[str, Any] = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        logger.error("Invalid JSON from LLM scan: %s\nRaw: %s", exc, raw_response[:500])
        # Return a safe fallback
        return ScanResult(
            authenticity_score=50.0,
            overall_safe=True,
            flags=[],
            platform_fit=[
                PlatformFitScore(platform=p, score=50.0, rationale="Scan failed.")
                for p in _PLATFORMS
            ],
            summary="Bias scan could not be completed due to an LLM parsing error.",
            raw_llm_response={"error": str(exc), "raw": raw_response[:500]},
        )

    flags = [
        f
        for raw_f in parsed.get("flags", [])
        if (f := _parse_flag(raw_f)) is not None
    ]

    platform_fit_raw = parsed.get("platform_fit", [])
    if not platform_fit_raw:
        platform_fit_raw = [
            {"platform": p, "score": 60.0, "rationale": "No specific data."}
            for p in _PLATFORMS
        ]

    platform_fit = [
        pf
        for raw_pf in platform_fit_raw
        if (pf := _parse_platform_fit(raw_pf)) is not None
    ]

    return ScanResult(
        authenticity_score=float(parsed.get("authenticity_score", 70.0)),
        overall_safe=bool(parsed.get("overall_safe", True)),
        flags=flags,
        platform_fit=platform_fit,
        summary=parsed.get("summary", ""),
        raw_llm_response=parsed,
    )

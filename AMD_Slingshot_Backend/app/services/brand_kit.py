"""
app/services/brand_kit.py — Brand kit parameters injection into generation prompts.

Applies a project's BrandKit (colors, fonts, voice, logo) into image/text prompts
so that all generated content stays on-brand.
"""

from __future__ import annotations

from typing import Any

from app.models.project import BrandKit


def apply_to_image_prompt(base_prompt: str, brand_kit: BrandKit) -> str:
    """
    Enrich an image generation prompt with brand-specific style directives.

    Args:
        base_prompt: The raw content description.
        brand_kit: BrandKit model from the project.

    Returns:
        Enriched prompt string.
    """
    style_tokens = []

    if brand_kit.primary_color:
        style_tokens.append(f"color palette dominated by {brand_kit.primary_color}")
    if brand_kit.secondary_color:
        style_tokens.append(f"accented with {brand_kit.secondary_color}")
    if brand_kit.industry:
        style_tokens.append(f"{brand_kit.industry} industry aesthetic")
    if brand_kit.brand_voice:
        voice_map = {
            "professional": "clean, minimal, corporate",
            "playful": "vibrant, fun, expressive",
            "edgy": "dark, gritty, bold typography",
            "authentic": "candid, lifestyle, natural lighting",
            "luxury": "sleek, muted tones, high contrast",
        }
        style_tokens.append(voice_map.get(brand_kit.brand_voice, brand_kit.brand_voice))

    if brand_kit.logo_url:
        style_tokens.append("space reserved for logo watermark in corner")

    enriched = base_prompt
    if style_tokens:
        enriched = f"{base_prompt}, {', '.join(style_tokens)}"

    return enriched


def apply_to_text_prompt(base_prompt: str, brand_kit: BrandKit) -> str:
    """
    Prepend brand-voice instructions to a text generation prompt.

    Args:
        base_prompt: Raw copy/caption prompt.
        brand_kit: BrandKit model from the project.

    Returns:
        Enriched system-level prompt context.
    """
    lines = [
        f"Brand voice: {brand_kit.brand_voice}.",
        f"Industry: {brand_kit.industry}.",
        f"Font feel: {brand_kit.font_family} (modern, clean typography).",
    ]
    if brand_kit.extra_params:
        for k, v in brand_kit.extra_params.items():
            lines.append(f"{k}: {v}.")

    context = " ".join(lines)
    return f"{context}\n\n{base_prompt}"


def build_style_params(brand_kit: BrandKit) -> dict[str, Any]:
    """
    Build Replicate-compatible style_params dict from BrandKit for image_gen.py.
    """
    params: dict[str, Any] = {}

    # Map brand voice to style guidance strength
    voice_style_map = {
        "professional": "photorealistic, studio quality, corporate",
        "playful": "cartoon, vibrant, illustrated",
        "edgy": "high contrast, cinematic, dark tones",
        "authentic": "candid photography, natural, lifestyle",
        "luxury": "editorial, sleek, minimalist",
    }

    guidance = voice_style_map.get(brand_kit.brand_voice, "photorealistic")
    params["guidance"] = guidance

    if brand_kit.industry:
        params["style_preset"] = brand_kit.industry

    return params

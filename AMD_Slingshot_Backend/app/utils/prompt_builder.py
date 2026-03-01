"""
app/utils/prompt_builder.py — All prompt engineering functions for Vibe Studio.

Functions:
  build_vibe_brief_prompt(topic, platform, mood, audience) → str
  build_caption_prompt(brief, platform, tone, brand_voice) → str
  build_scan_prompt(text, platform) → str
  build_tone_adjusted_prompt(original_prompt, new_tone) → str
  build_personal_touch_prompt(base_prompt, personal_context) → str
"""

from __future__ import annotations


def build_vibe_brief_prompt(
    topic: str,
    platform: str,
    mood: str | None = None,
    audience: str | None = None,
) -> str:
    """
    Build a vibe analysis + creative brief prompt.
    Used by POST /vibe/check to generate vibe scores and creative direction.
    """
    mood_line = f"Target mood: {mood}." if mood else ""
    audience_line = f"Target audience: {audience}." if audience else ""

    return f"""You are a top-tier social media strategist and trend analyst.

Analyse the following content topic and provide a structured vibe analysis for {platform}.

Topic: {topic}
{mood_line}
{audience_line}

Provide:
1. A vibe score (0-100) representing novelty × audience fit × trend alignment.
2. 3 suggested content tones (e.g. "educational", "humorous", "raw/authentic").
3. 3 trending angles or hooks for this topic right now on {platform}.
4. The best content format (carousel, Reel, static post, Story, thread, etc.).
5. Estimated reach tier: "micro", "mid", or "viral".
6. A one-paragraph content brief summarising the opportunity and direction.

Respond as JSON:
{{
  "vibe_score": <float>,
  "suggested_tones": ["...", "...", "..."],
  "trending_angles": ["...", "...", "..."],
  "best_format": "...",
  "estimated_reach_tier": "...",
  "brief": "..."
}}"""


def build_caption_prompt(
    brief: str,
    platform: str,
    tone: str = "engaging",
    brand_voice: str = "authentic",
) -> str:
    """
    Build a caption generation prompt from a vibe brief.
    """
    char_limits = {
        "instagram": 2200,
        "twitter": 280,
        "linkedin": 3000,
        "facebook": 63206,
        "tiktok": 2200,
    }
    limit = char_limits.get(platform, 500)

    return f"""Write a high-performing {platform} caption based on the brief below.

Brief: {brief}
Tone: {tone}
Brand voice: {brand_voice}
Character limit: {limit}

Requirements:
- Open with a scroll-stopping hook (first line must compel the reader to stop)
- Include 3-5 relevant hashtags at the end
- Add a clear call-to-action
- Match the {tone} tone throughout
- Stay within {limit} characters

Return only the caption text — no explanations."""


def build_scan_prompt(text: str, platform: str = "general") -> str:
    """
    Build the content bias/inclusion scanning prompt.
    Used by bias_scan.py service.
    """
    return f"""Analyse the following {platform} content for inclusion, diversity, and authenticity issues.

CONTENT TO SCAN:
\"\"\"
{text}
\"\"\"

Check for ALL of the following:
1. GENDER BIAS — stereotyping, exclusionary pronouns, gendered assumptions
2. CULTURAL STEREOTYPES — caricatures, cultural appropriation signals, US-centric assumptions
3. EXCLUSIONARY LANGUAGE — ableism, ageism, classism, weight bias, othering language
4. INAUTHENTICITY MARKERS — overly corporate speak, performative wokeness, astroturfing cues

For each issue, identify the specific text excerpt, classify the severity (low/medium/high), 
and provide a concrete rewrite suggestion.

Also score:
- Authenticity (0-100): how genuine/relatable does this content feel?
- Platform fit per platform (instagram, twitter, linkedin, facebook): 
  does this content match each platform's norms and audience expectations?

Return structured JSON as specified."""


def build_tone_adjusted_prompt(original_prompt: str, new_tone: str) -> str:
    """
    Wrap an existing prompt with a tone-shifting instruction.
    Useful for regenerating the same content in a different voice.
    """
    tone_descriptors = {
        "professional": "formal, credible, data-driven, corporate",
        "playful": "fun, emoji-friendly, lighthearted, witty",
        "edgy": "provocative, bold, boundary-pushing, unapologetic",
        "authentic": "vulnerable, first-person, relatable, conversational",
        "educational": "informative, structured, actionable, expert",
        "inspirational": "motivational, uplifting, story-driven, emotional",
        "humorous": "funny, self-deprecating, punny, meme-aware",
        "luxury": "aspirational, sophisticated, minimalist, exclusive",
    }
    descriptor = tone_descriptors.get(new_tone.lower(), new_tone)

    return f"""Rewrite the following content using a strictly {new_tone} tone.
({new_tone} means: {descriptor})

Original content/prompt:
{original_prompt}

Preserve the core message and key facts. Only adjust the tone, vocabulary, and structure.
Return only the rewritten content."""


def build_personal_touch_prompt(
    base_prompt: str,
    personal_context: str,
) -> str:
    """
    Inject creator-specific personal context into a generation prompt.
    Allows 'make it sound like ME' personalisation.
    """
    return f"""You are helping a creator write content that sounds authentically like them.

THEIR PERSONAL STYLE / CONTEXT:
{personal_context}

BASE CONTENT PROMPT:
{base_prompt}

Rules:
- Incorporate the creator's voice, idioms, and personality into the output.
- The content must still be platform-appropriate and on-topic.
- Do NOT add generic filler — every word should feel intentional.
- Return only the final content."""

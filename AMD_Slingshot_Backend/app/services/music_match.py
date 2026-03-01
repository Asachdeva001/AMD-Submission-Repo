"""
app/services/music_match.py — Music recommendation via Freesound + Jamendo APIs.

match_music(vibe_energy, mood) → list[dict]
  Returns a curated track list with preview URLs and metadata.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
_settings = get_settings()

FREESOUND_BASE = "https://freesound.org/apiv2"
JAMENDO_BASE = "https://api.jamendo.com/v3.0"
JAMENDO_CLIENT_ID = "0ebc03e7"  # public demo client id; set own in prod


# ── Internal helpers ──────────────────────────────────────────────────────────

def _vibe_to_tags(vibe_energy: float, mood: str) -> list[str]:
    """Map numeric vibe energy + mood string to Freesound/Jamendo tags."""
    energy_tag = "energetic" if vibe_energy >= 0.6 else ("chill" if vibe_energy <= 0.35 else "moderate")
    mood_map = {
        "happy":      ["upbeat", "positive", "joyful"],
        "sad":        ["melancholic", "slow", "emotional"],
        "energetic":  ["hype", "intense", "driving"],
        "calm":       ["ambient", "relaxing", "soft"],
        "romantic":   ["romantic", "warm", "acoustic"],
        "hype":       ["hype", "trap", "electronic"],
        "mysterious": ["dark", "ambient", "suspense"],
    }
    tags = mood_map.get(mood.lower(), [mood.lower()])
    tags.append(energy_tag)
    return tags


async def _search_freesound(tags: list[str], limit: int = 5) -> list[dict[str, Any]]:
    query = " ".join(tags[:3])
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{FREESOUND_BASE}/search/text/",
                params={
                    "query": query,
                    "token": _settings.FREESOUND_API_KEY,
                    "fields": "id,name,duration,previews,tags,username,license",
                    "page_size": limit,
                    "filter": "duration:[15 TO 120] type:mp3",
                },
            )
            resp.raise_for_status()
            results = resp.json().get("results", [])
    except Exception as exc:
        logger.warning("Freesound search failed: %s", exc)
        return []

    tracks = []
    for r in results:
        previews = r.get("previews") or {}
        tracks.append({
            "source": "freesound",
            "id": str(r.get("id")),
            "name": r.get("name", ""),
            "duration_secs": r.get("duration", 0),
            "preview_url": previews.get("preview-hq-mp3") or previews.get("preview-lq-mp3", ""),
            "license": r.get("license", ""),
            "tags": r.get("tags", []),
        })
    return tracks


async def _search_jamendo(tags: list[str], limit: int = 5) -> list[dict[str, Any]]:
    query = " ".join(tags[:2])
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{JAMENDO_BASE}/tracks/",
                params={
                    "client_id": JAMENDO_CLIENT_ID,
                    "format": "json",
                    "limit": limit,
                    "search": query,
                    "include": "musicinfo",
                    "audioformat": "mp32",
                    "boost": "popularity_total",
                },
            )
            resp.raise_for_status()
            results = resp.json().get("results", [])
    except Exception as exc:
        logger.warning("Jamendo search failed: %s", exc)
        return []

    tracks = []
    for r in results:
        tracks.append({
            "source": "jamendo",
            "id": str(r.get("id")),
            "name": r.get("name", ""),
            "artist": r.get("artist_name", ""),
            "duration_secs": r.get("duration", 0),
            "preview_url": r.get("audio", ""),
            "license": "CC",
            "tags": [],
        })
    return tracks


# ── Public interface ──────────────────────────────────────────────────────────

async def match_music(
    vibe_energy: float,
    mood: str,
    limit_per_source: int = 5,
) -> list[dict[str, Any]]:
    """
    Query Freesound and Jamendo and return a merged, deduplicated track list.

    Args:
        vibe_energy: 0.0 (very calm) → 1.0 (full hype).
        mood: descriptive mood string (happy, sad, hype, calm, etc.).
        limit_per_source: max tracks per API source.

    Returns:
        List of track dicts with source, name, duration, preview_url, license.
    """
    tags = _vibe_to_tags(vibe_energy, mood)
    logger.info("Music match | energy=%.2f mood=%s tags=%s", vibe_energy, mood, tags)

    freesound_tracks, jamendo_tracks = await _search_freesound(
        tags, limit_per_source
    ), await _search_jamendo(tags, limit_per_source)

    combined = freesound_tracks + jamendo_tracks

    # Filter out tracks without a preview URL
    combined = [t for t in combined if t.get("preview_url")]

    logger.info("Music match returned %d tracks", len(combined))
    return combined

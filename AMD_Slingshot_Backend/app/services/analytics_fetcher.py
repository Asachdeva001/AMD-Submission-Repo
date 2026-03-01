"""
app/services/analytics_fetcher.py — Fetch post analytics from Meta + Twitter APIs.

fetch_post_analytics(post_id, platform, credentials) → PostMetrics
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import httpx

from app.models.analytics import PostMetrics

logger = logging.getLogger(__name__)

META_GRAPH_BASE = "https://graph.facebook.com/v20.0"
TWITTER_API_BASE = "https://api.twitter.com/2"


async def _fetch_instagram_metrics(
    media_id: str,
    access_token: str,
) -> PostMetrics:
    """Fetch IG media insights via Meta Graph API."""
    fields = "impressions,reach,likes_count,comments_count,shares,saved"
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                f"{META_GRAPH_BASE}/{media_id}/insights",
                params={
                    "metric": "impressions,reach,likes,comments,shares,saved",
                    "access_token": access_token,
                },
            )
            resp.raise_for_status()
            raw = resp.json()

        values: dict[str, int] = {}
        for item in raw.get("data", []):
            values[item["name"]] = item.get("value", 0)

        impressions = values.get("impressions", 0)
        likes = values.get("likes", 0)
        comments = values.get("comments", 0)
        shares = values.get("shares", 0)
        saves = values.get("saved", 0)
        reach = values.get("reach", max(impressions, 1))
        eng_rate = round((likes + comments + shares + saves) / reach * 100, 2)

        return PostMetrics(
            post_id=media_id,
            platform="instagram",
            impressions=impressions,
            reach=reach,
            likes=likes,
            comments=comments,
            shares=shares,
            saves=saves,
            engagement_rate=eng_rate,
            fetched_at=datetime.now(timezone.utc),
        )
    except Exception as exc:
        logger.error("Instagram analytics fetch failed for %s: %s", media_id, exc)
        return PostMetrics(
            post_id=media_id,
            platform="instagram",
            fetched_at=datetime.now(timezone.utc),
        )


async def _fetch_twitter_metrics(
    tweet_id: str,
    bearer_token: str,
) -> PostMetrics:
    """Fetch tweet metrics via Twitter API v2."""
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                f"{TWITTER_API_BASE}/tweets/{tweet_id}",
                headers={"Authorization": f"Bearer {bearer_token}"},
                params={"tweet.fields": "public_metrics,non_public_metrics"},
            )
            resp.raise_for_status()
            data = resp.json().get("data", {})

        pub = data.get("public_metrics", {})
        likes = pub.get("like_count", 0)
        comments = pub.get("reply_count", 0)
        retweets = pub.get("retweet_count", 0)
        impressions = pub.get("impression_count", 0)
        reach = max(impressions, 1)
        eng = round((likes + comments + retweets) / reach * 100, 2)

        return PostMetrics(
            post_id=tweet_id,
            platform="twitter",
            impressions=impressions,
            reach=impressions,
            likes=likes,
            comments=comments,
            shares=retweets,
            engagement_rate=eng,
            fetched_at=datetime.now(timezone.utc),
        )
    except Exception as exc:
        logger.error("Twitter analytics fetch failed for %s: %s", tweet_id, exc)
        return PostMetrics(
            post_id=tweet_id,
            platform="twitter",
            fetched_at=datetime.now(timezone.utc),
        )


async def fetch_post_analytics(
    post_id: str,
    platform: str,
    credentials: dict[str, str],
) -> PostMetrics:
    """
    Dispatch analytics fetch to the correct platform handler.

    Args:
        post_id: Platform-native post ID.
        platform: 'instagram' | 'twitter'
        credentials: Dict with access_token / bearer_token as appropriate.
    """
    if platform == "instagram":
        return await _fetch_instagram_metrics(
            media_id=post_id,
            access_token=credentials.get("access_token", ""),
        )
    elif platform == "twitter":
        return await _fetch_twitter_metrics(
            tweet_id=post_id,
            bearer_token=credentials.get("bearer_token", ""),
        )
    else:
        logger.warning("Analytics fetch: unsupported platform '%s'", platform)
        return PostMetrics(post_id=post_id, platform=platform, fetched_at=datetime.now(timezone.utc))

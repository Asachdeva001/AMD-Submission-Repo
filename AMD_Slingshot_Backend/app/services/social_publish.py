"""
app/services/social_publish.py — Social media publishing via Meta Graph + Twitter APIs.

Functions:
  publish_to_instagram(asset_url, caption, access_token) → dict
  publish_to_twitter(text, media_url, api_key, api_secret) → dict
  publish_to_linkedin(text, image_url, access_token) → dict
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
_settings = get_settings()

META_GRAPH_BASE = "https://graph.facebook.com/v20.0"
TWITTER_API_BASE = "https://api.twitter.com/2"
LINKEDIN_API_BASE = "https://api.linkedin.com/v2"


# ── Instagram (Meta Graph API) ─────────────────────────────────────────────────

async def publish_to_instagram(
    ig_user_id: str,
    image_url: str,
    caption: str,
    access_token: str,
) -> dict[str, Any]:
    """
    Two-step Instagram media publish:
      1. Create media container
      2. Publish container
    """
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            # Step 1 — Create media container
            create_resp = await client.post(
                f"{META_GRAPH_BASE}/{ig_user_id}/media",
                params={
                    "image_url": image_url,
                    "caption": caption,
                    "access_token": access_token,
                },
            )
            create_resp.raise_for_status()
            creation_id = create_resp.json()["id"]

            # Step 2 — Publish the container
            pub_resp = await client.post(
                f"{META_GRAPH_BASE}/{ig_user_id}/media_publish",
                params={
                    "creation_id": creation_id,
                    "access_token": access_token,
                },
            )
            pub_resp.raise_for_status()
            media_id = pub_resp.json()["id"]

        return {
            "platform": "instagram",
            "success": True,
            "post_id": media_id,
            "post_url": f"https://www.instagram.com/p/{media_id}/",
        }
    except httpx.HTTPStatusError as exc:
        logger.error("Instagram publish failed: %s", exc.response.text)
        return {"platform": "instagram", "success": False, "error": str(exc)}
    except Exception as exc:
        logger.error("Instagram publish exception: %s", exc)
        return {"platform": "instagram", "success": False, "error": str(exc)}


# ── Twitter / X ───────────────────────────────────────────────────────────────

async def publish_to_twitter(
    text: str,
    bearer_token: str,
    media_url: str | None = None,
) -> dict[str, Any]:
    """
    Post a tweet via Twitter API v2.
    Media upload requires v1.1 (handled separately if needed).
    """
    try:
        payload: dict[str, Any] = {"text": text}

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{TWITTER_API_BASE}/tweets",
                headers={"Authorization": f"Bearer {bearer_token}"},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json().get("data", {})

        tweet_id = data.get("id", "")
        return {
            "platform": "twitter",
            "success": True,
            "post_id": tweet_id,
            "post_url": f"https://twitter.com/i/web/status/{tweet_id}",
        }
    except httpx.HTTPStatusError as exc:
        logger.error("Twitter publish failed: %s", exc.response.text)
        return {"platform": "twitter", "success": False, "error": str(exc)}
    except Exception as exc:
        logger.error("Twitter publish exception: %s", exc)
        return {"platform": "twitter", "success": False, "error": str(exc)}


# ── LinkedIn ─────────────────────────────────────────────────────────────────

async def publish_to_linkedin(
    author_urn: str,
    text: str,
    access_token: str,
    image_url: str | None = None,
) -> dict[str, Any]:
    """
    Post a text (+ optional image) update to LinkedIn via UGC Posts API.
    """
    try:
        content: dict[str, Any] = {
            "shareCommentary": {"text": text},
            "shareMediaCategory": "NONE",
        }

        if image_url:
            content["shareMediaCategory"] = "IMAGE"
            content["media"] = [
                {
                    "status": "READY",
                    "description": {"text": ""},
                    "originalUrl": image_url,
                }
            ]

        payload = {
            "author": author_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": content,
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{LINKEDIN_API_BASE}/ugcPosts",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                    "X-Restli-Protocol-Version": "2.0.0",
                },
                json=payload,
            )
            resp.raise_for_status()
            post_urn = resp.headers.get("x-restli-id", "")

        return {
            "platform": "linkedin",
            "success": True,
            "post_id": post_urn,
            "post_url": f"https://www.linkedin.com/feed/update/{post_urn}/",
        }
    except httpx.HTTPStatusError as exc:
        logger.error("LinkedIn publish failed: %s", exc.response.text)
        return {"platform": "linkedin", "success": False, "error": str(exc)}
    except Exception as exc:
        logger.error("LinkedIn publish exception: %s", exc)
        return {"platform": "linkedin", "success": False, "error": str(exc)}


# ── Dispatch helper ───────────────────────────────────────────────────────────

async def dispatch_publish(
    platform: str,
    asset_url: str,
    caption: str,
    platform_credentials: dict[str, str],
) -> dict[str, Any]:
    """
    Route publish request to the correct platform function.

    Args:
        platform: 'instagram' | 'twitter' | 'linkedin'
        asset_url: Public URL of the media asset.
        caption: Post caption / text.
        platform_credentials: Dict of required tokens/keys for the platform.
    """
    if platform == "instagram":
        return await publish_to_instagram(
            ig_user_id=platform_credentials["ig_user_id"],
            image_url=asset_url,
            caption=caption,
            access_token=platform_credentials["access_token"],
        )
    elif platform == "twitter":
        return await publish_to_twitter(
            text=caption,
            bearer_token=platform_credentials["bearer_token"],
            media_url=asset_url,
        )
    elif platform == "linkedin":
        return await publish_to_linkedin(
            author_urn=platform_credentials["author_urn"],
            text=caption,
            access_token=platform_credentials["access_token"],
            image_url=asset_url,
        )
    else:
        return {"platform": platform, "success": False, "error": "Unsupported platform."}

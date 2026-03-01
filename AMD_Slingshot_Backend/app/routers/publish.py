"""
app/routers/publish.py — Content publishing and scheduling router.

POST /publish/now       — Publish immediately to selected platforms
POST /publish/schedule  — Schedule post for a future datetime
GET  /publish/calendar  — Get scheduled posts calendar view
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.models.publish import (
    CalendarItem,
    PostStatus,
    PublishNowRequest,
    PublishRequest,
    PublishResult,
    ScheduledPost,
)
from app.models.user import UserProfile
from app.services.social_publish import dispatch_publish
from app.services.supabase_client import get_supabase
from app.utils.best_time import get_next_best_time

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/publish", tags=["Publish"])


@router.post("/now", summary="Immediately publish content to selected platforms")
async def publish_now(
    payload: PublishNowRequest,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Publish an asset immediately to one or more platforms.
    Fetches user's platform credentials from Supabase, dispatches publish, 
    records result.
    """
    supabase = get_supabase()

    # Fetch asset
    asset_resp = (
        supabase.table("generated_assets")
        .select("*")
        .eq("id", str(payload.asset_id))
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not asset_resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found.")

    asset_url: str = asset_resp.data.get("content", "")
    caption = payload.caption_override or ""
    if payload.hashtags:
        caption = f"{caption}\n\n{' '.join('#' + h for h in payload.hashtags)}"

    # Fetch platform credentials from user_platform_connections table
    creds_resp = (
        supabase.table("user_platform_connections")
        .select("*")
        .eq("user_id", current_user.id)
        .execute()
    )
    platform_creds_map: dict[str, dict] = {}
    for row in (creds_resp.data or []):
        platform_creds_map[row["platform"]] = row.get("credentials", {})

    results: list[PublishResult] = []
    now = datetime.now(timezone.utc)
    post_id = uuid.uuid4()

    for platform in payload.platforms:
        creds = platform_creds_map.get(platform.value, {})
        raw = await dispatch_publish(platform.value, asset_url, caption, creds)
        results.append(
            PublishResult(
                platform=platform.value,
                success=raw.get("success", False),
                post_id=raw.get("post_id"),
                post_url=raw.get("post_url"),
                error=raw.get("error"),
            )
        )

    # Persist the publish record
    try:
        supabase.table("scheduled_posts").insert({
            "id": str(post_id),
            "user_id": current_user.id,
            "asset_id": str(payload.asset_id),
            "platforms": [p.value for p in payload.platforms],
            "caption": caption,
            "hashtags": payload.hashtags,
            "scheduled_at": now.isoformat(),
            "status": (
                PostStatus.PUBLISHED.value
                if all(r.success for r in results)
                else PostStatus.FAILED.value
            ),
            "publish_result": [r.model_dump() for r in results],
            "created_at": now.isoformat(),
            "updated_at": now.isoformat(),
        }).execute()
    except Exception as exc:
        logger.warning("Could not persist publish record: %s", exc)

    return {
        "success": True,
        "data": {
            "post_id": str(post_id),
            "results": [r.model_dump() for r in results],
            "published_at": now.isoformat(),
        },
    }


@router.post("/schedule", summary="Schedule a post for a future date/time")
async def schedule_post(
    payload: PublishRequest,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Save a post to the scheduled_posts table with status='pending'.
    The APScheduler job picks it up and publishes when due.

    If use_best_time=True, the scheduled_at is overridden by AI best-time logic.
    """
    supabase = get_supabase()

    # Validate asset ownership
    asset_resp = (
        supabase.table("generated_assets")
        .select("id")
        .eq("id", str(payload.asset_id))
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not asset_resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found.")

    scheduled_at = payload.scheduled_at
    if payload.use_best_time and payload.platforms:
        scheduled_at = get_next_best_time(payload.platforms[0].value)
        logger.info("Best-time override: scheduling for %s", scheduled_at.isoformat())

    caption = payload.caption_override or ""
    if payload.hashtags:
        caption = f"{caption}\n\n{' '.join('#' + h for h in payload.hashtags)}"

    post_id = uuid.uuid4()
    now = datetime.now(timezone.utc)

    supabase.table("scheduled_posts").insert({
        "id": str(post_id),
        "user_id": current_user.id,
        "asset_id": str(payload.asset_id),
        "platforms": [p.value for p in payload.platforms],
        "caption": caption,
        "hashtags": payload.hashtags,
        "scheduled_at": scheduled_at.isoformat(),
        "status": PostStatus.PENDING.value,
        "publish_result": None,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
    }).execute()

    return {
        "success": True,
        "data": {
            "post_id": str(post_id),
            "scheduled_at": scheduled_at.isoformat(),
            "status": PostStatus.PENDING.value,
            "platforms": [p.value for p in payload.platforms],
        },
    }


@router.get("/calendar", summary="Get scheduled posts calendar view")
async def get_calendar(
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Returns all upcoming (pending + published) scheduled posts for the calendar.
    """
    supabase = get_supabase()

    posts_resp = (
        supabase.table("scheduled_posts")
        .select("*")
        .eq("user_id", current_user.id)
        .order("scheduled_at", desc=False)
        .execute()
    )

    items: list[CalendarItem] = []
    for row in (posts_resp.data or []):
        try:
            items.append(
                CalendarItem(
                    id=uuid.UUID(row["id"]),
                    asset_id=uuid.UUID(row["asset_id"]),
                    platforms=row.get("platforms", []),
                    scheduled_at=datetime.fromisoformat(row["scheduled_at"]),
                    status=PostStatus(row.get("status", "pending")),
                    caption_preview=(row.get("caption", "") or "")[:120],
                )
            )
        except Exception as exc:
            logger.warning("Could not parse calendar item: %s | %s", exc, row.get("id"))

    return {"success": True, "data": [item.model_dump() for item in items]}

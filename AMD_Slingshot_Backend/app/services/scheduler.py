"""
app/services/scheduler.py — APScheduler background job for scheduled post execution.

On app startup:
  - Initialise AsyncIOScheduler
  - Add job: check_and_execute_scheduled_posts (every 60 seconds)
  - Start the scheduler

Job logic:
  - Query scheduled_posts table where scheduled_at <= now() AND status = 'pending'
  - For each due post: call social_publish.dispatch_publish per platform
  - Update status to 'published' or 'failed'
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.services.social_publish import dispatch_publish
from app.services.supabase_client import get_supabase

logger = logging.getLogger(__name__)

_scheduler: AsyncIOScheduler | None = None


async def check_and_execute_scheduled_posts() -> None:
    """
    APScheduler job — runs every 60 seconds.
    Finds pending scheduled posts due for publishing and executes them.
    """
    supabase = get_supabase()
    now_iso = datetime.now(timezone.utc).isoformat()

    try:
        result = (
            supabase.table("scheduled_posts")
            .select("*")
            .lte("scheduled_at", now_iso)
            .eq("status", "pending")
            .execute()
        )
        posts = result.data or []
    except Exception as exc:
        logger.error("Scheduler: DB query failed: %s", exc)
        return

    if not posts:
        return

    logger.info("Scheduler: %d due post(s) found", len(posts))

    for post in posts:
        post_id = post["id"]
        platforms: list[str] = post.get("platforms", [])
        asset_id: str = post.get("asset_id", "")
        caption: str = post.get("caption", "")

        # Mark as publishing to avoid double execution
        try:
            supabase.table("scheduled_posts").update({"status": "publishing"}).eq(
                "id", post_id
            ).execute()
        except Exception as exc:
            logger.error("Scheduler: Could not mark post %s as publishing: %s", post_id, exc)
            continue

        # Fetch asset URL from DB
        try:
            asset_result = (
                supabase.table("generated_assets")
                .select("content")
                .eq("id", asset_id)
                .single()
                .execute()
            )
            asset_url: str = asset_result.data["content"]
        except Exception as exc:
            logger.error("Scheduler: Could not fetch asset %s: %s", asset_id, exc)
            _mark_failed(post_id, f"Asset fetch failed: {exc}")
            continue

        results = []
        all_success = True
        for platform in platforms:
            creds: dict[str, str] = post.get("platform_credentials", {}).get(platform, {})
            result_dict = await dispatch_publish(platform, asset_url, caption, creds)
            results.append(result_dict)
            if not result_dict.get("success"):
                all_success = False

        new_status = "published" if all_success else "failed"
        try:
            supabase.table("scheduled_posts").update(
                {
                    "status": new_status,
                    "publish_result": results,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }
            ).eq("id", post_id).execute()
            logger.info("Scheduler: Post %s → %s", post_id, new_status)
        except Exception as exc:
            logger.error("Scheduler: Could not update post %s status: %s", post_id, exc)


def _mark_failed(post_id: str, reason: str) -> None:
    try:
        get_supabase().table("scheduled_posts").update(
            {
                "status": "failed",
                "publish_result": [{"error": reason}],
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
        ).eq("id", post_id).execute()
    except Exception as exc:
        logger.error("Scheduler: _mark_failed raised: %s", exc)


def start_scheduler() -> AsyncIOScheduler:
    """
    Initialise and start the APScheduler AsyncIOScheduler.
    Called from main.py lifespan startup.
    """
    global _scheduler
    _scheduler = AsyncIOScheduler(timezone="UTC")
    _scheduler.add_job(
        check_and_execute_scheduled_posts,
        trigger="interval",
        seconds=60,
        id="scheduled_posts_job",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    _scheduler.start()
    logger.info("APScheduler started — checking scheduled posts every 60s")
    return _scheduler


def stop_scheduler() -> None:
    """Graceful shutdown — called from app lifespan teardown."""
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("APScheduler stopped.")

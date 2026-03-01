"""
app/routers/analytics.py — Analytics router.

GET /analytics/vibe-report — Full analytics vibe report for current user
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.dependencies import get_current_user
from app.models.analytics import Analytics, PostMetrics, PlatformSummary, VibeReport
from app.models.user import UserProfile
from app.services.analytics_fetcher import fetch_post_analytics
from app.services.supabase_client import get_supabase
from app.services.text_gen import generate_insights_summary
from app.utils.best_time import get_platform_recommendation
from app.utils.burnout_calculator import calculate_burnout_score

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/vibe-report", summary="Get full vibe analytics report for the current user")
async def get_vibe_report(
    platform: Optional[str] = Query(None, description="Filter by platform slug"),
    days: int = Query(7, ge=1, le=90, description="Lookback window in days"),
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Returns a full VibeReport:
    - Per-platform engagement summaries
    - AI-generated insights narrative
    - Burnout score
    - Best-time recommendations

    Analytics data is fetched from the local `analytics` table (persisted by
    background fetcher jobs) and supplemented with live API calls where missing.
    """
    supabase = get_supabase()
    now = datetime.now(timezone.utc)
    period_start = now - timedelta(days=days)

    # ── Fetch persisted analytics from DB ─────────────────────────────────────
    analytics_resp = (
        supabase.table("analytics")
        .select("*")
        .eq("user_id", current_user.id)
        .gte("fetched_at", period_start.isoformat())
        .execute()
    )
    analytics_rows = analytics_resp.data or []

    if platform:
        analytics_rows = [r for r in analytics_rows if r.get("platform") == platform]

    # ── Fetch recent published posts ──────────────────────────────────────────
    posts_resp = (
        supabase.table("scheduled_posts")
        .select("*")
        .eq("user_id", current_user.id)
        .eq("status", "published")
        .gte("scheduled_at", period_start.isoformat())
        .execute()
    )
    published_posts = posts_resp.data or []

    # ── Build per-platform metrics ────────────────────────────────────────────
    platform_data: dict[str, dict] = {}

    for post in published_posts:
        platforms_list: list[str] = post.get("platforms", [])
        for plat in platforms_list:
            if platform and plat != platform:
                continue
            if plat not in platform_data:
                platform_data[plat] = {
                    "total_posts": 0,
                    "total_impressions": 0,
                    "total_reach": 0,
                    "total_engagement": 0.0,
                    "post_ids": [],
                }
            platform_data[plat]["total_posts"] += 1

    # Enrich with analytics rows
    for row in analytics_rows:
        plat = row.get("platform", "unknown")
        metrics = row.get("metrics", {}) or {}
        if plat not in platform_data:
            platform_data[plat] = {
                "total_posts": 0,
                "total_impressions": 0,
                "total_reach": 0,
                "total_engagement": 0.0,
                "post_ids": [],
            }
        platform_data[plat]["total_impressions"] += metrics.get("impressions", 0)
        platform_data[plat]["total_reach"] += metrics.get("reach", 0)
        platform_data[plat]["total_engagement"] += metrics.get("engagement_rate", 0.0)

    platform_summaries: list[PlatformSummary] = []
    all_eng_rates: list[float] = []

    for plat, data in platform_data.items():
        total_posts = max(data["total_posts"], 1)
        avg_eng = round(data["total_engagement"] / total_posts, 2)
        all_eng_rates.append(avg_eng)
        platform_summaries.append(
            PlatformSummary(
                platform=plat,
                total_posts=data["total_posts"],
                total_impressions=data["total_impressions"],
                total_reach=data["total_reach"],
                avg_engagement_rate=avg_eng,
            )
        )

    # ── Burnout score ─────────────────────────────────────────────────────────
    posts_last_7 = len([
        p for p in published_posts
        if datetime.fromisoformat(p["scheduled_at"]) >= now - timedelta(days=7)
    ])
    avg_eng_overall = (
        round(sum(all_eng_rates) / len(all_eng_rates), 2) if all_eng_rates else 0.0
    )
    burnout = calculate_burnout_score(
        posts_last_7_days=posts_last_7,
        avg_engagement_rate=avg_eng_overall,
        platform=platform or "general",
    )

    # ── AI insights ───────────────────────────────────────────────────────────
    metrics_summary = {
        "period_days": days,
        "total_posts": sum(s.total_posts for s in platform_summaries),
        "total_impressions": sum(s.total_impressions for s in platform_summaries),
        "avg_engagement_rate": avg_eng_overall,
        "burnout_score": burnout.score,
        "platform_breakdown": [s.model_dump() for s in platform_summaries],
    }
    try:
        insights = await generate_insights_summary(metrics_summary)
    except Exception as exc:
        logger.warning("Insights summary generation failed: %s", exc)
        insights = "Insights could not be generated at this time."

    # ── Best time recommendations ─────────────────────────────────────────────
    target_platforms = (
        list(platform_data.keys()) if platform_data else ["instagram", "twitter", "linkedin"]
    )
    best_times: dict[str, str] = {
        plat: get_platform_recommendation(plat) for plat in target_platforms
    }

    report = VibeReport(
        user_id=current_user.id,
        period_start=period_start,
        period_end=now,
        platform_summaries=platform_summaries,
        burnout_score=burnout,
        insights_summary=insights,
        best_time_recommendations=best_times,
        generated_at=now,
    )

    return {"success": True, "data": report.model_dump()}

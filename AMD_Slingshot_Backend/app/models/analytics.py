"""
app/models/analytics.py — Pydantic v2 models for analytics and burnout scoring.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class PostMetrics(BaseModel):
    """Raw engagement metrics for a single published post."""
    post_id: str
    platform: str
    impressions: int = 0
    reach: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    clicks: int = 0
    engagement_rate: float = Field(0.0, ge=0.0, le=100.0)
    fetched_at: datetime


class BurnoutScore(BaseModel):
    """
    Burnout score = posting frequency vs engagement ratio.
    High frequency + low engagement → high burnout risk.
    """
    score: float = Field(..., ge=0.0, le=100.0, description="0=healthy, 100=burnt out")
    posts_last_7_days: int
    avg_engagement_rate: float
    recommendation: str
    risk_level: str  # "low" | "medium" | "high"


class PlatformSummary(BaseModel):
    """Aggregated metrics per platform for the vibe report."""
    platform: str
    total_posts: int
    total_impressions: int
    total_reach: int
    avg_engagement_rate: float
    top_performing_post_id: Optional[str] = None
    top_performing_post_url: Optional[str] = None


class VibeReport(BaseModel):
    """Full weekly/monthly vibe analytics report."""
    user_id: str
    period_start: datetime
    period_end: datetime
    platform_summaries: List[PlatformSummary] = []
    burnout_score: BurnoutScore
    insights_summary: str = Field(
        ..., description="AI-generated narrative insights from the data"
    )
    best_time_recommendations: Dict[str, str] = Field(
        default_factory=dict,
        description="platform → recommended posting time",
    )
    generated_at: datetime


class Analytics(BaseModel):
    """Persisted analytics record in the DB."""
    id: UUID
    user_id: str
    post_id: UUID
    platform: str
    metrics: PostMetrics
    fetched_at: datetime

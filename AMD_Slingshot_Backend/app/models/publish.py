"""
app/models/publish.py — Pydantic v2 models for content publishing and scheduling.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class PostStatus(str, Enum):
    PENDING = "pending"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Platform(str, Enum):
    INSTAGRAM = "instagram"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    FACEBOOK = "facebook"


class PublishNowRequest(BaseModel):
    """Payload for POST /publish/now — immediate publish."""
    asset_id: UUID
    platforms: List[Platform] = Field(..., min_length=1)
    caption_override: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)


class PublishRequest(BaseModel):
    """Payload for POST /publish/schedule — schedule a future post."""
    asset_id: UUID
    platforms: List[Platform] = Field(..., min_length=1)
    scheduled_at: datetime = Field(
        ..., description="UTC datetime to publish"
    )
    caption_override: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)
    use_best_time: bool = Field(
        False,
        description="Override scheduled_at with AI-computed best time",
    )


class ScheduledPost(BaseModel):
    """A scheduled post record stored in the DB."""
    id: UUID
    user_id: str
    asset_id: UUID
    platforms: List[str]
    caption: Optional[str] = None
    hashtags: List[str] = []
    scheduled_at: datetime
    status: PostStatus = PostStatus.PENDING
    publish_result: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class PublishResult(BaseModel):
    """Result of a single platform publish attempt."""
    platform: str
    success: bool
    post_id: Optional[str] = None
    post_url: Optional[str] = None
    error: Optional[str] = None


class CalendarItem(BaseModel):
    """Calendar view item for GET /publish/calendar."""
    id: UUID
    asset_id: UUID
    platforms: List[str]
    scheduled_at: datetime
    status: PostStatus
    preview_url: Optional[str] = None
    caption_preview: Optional[str] = None

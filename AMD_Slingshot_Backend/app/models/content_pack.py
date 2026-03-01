"""
app/models/content_pack.py — Content pack, vibe check, and asset models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


class AssetType(str, Enum):
    IMAGE = "image"
    CAPTION = "caption"
    SCRIPT = "script"
    QUOTE = "quote"
    MUSIC = "music"
    VIDEO = "video"


class VibeCheckInput(BaseModel):
    """Input payload for vibe analysis before pack generation."""
    topic: str = Field(..., min_length=2, max_length=500)
    platform: str = Field("instagram", description="Target platform slug")
    mood: Optional[str] = Field(None, description="e.g. energetic, calm, hype")
    target_audience: Optional[str] = None
    brand_kit_override: Optional[Dict[str, Any]] = None


class VibeCheckResult(BaseModel):
    """Vibe analysis result — returned by POST /vibe/check."""
    vibe_score: float = Field(..., ge=0.0, le=100.0)
    suggested_tones: List[str]
    trending_angles: List[str]
    best_format: str
    estimated_reach_tier: str  # e.g. "micro", "mid", "viral"
    brief: str  # AI-generated content brief paragraph


class GeneratedAsset(BaseModel):
    """A single piece of content within a Content Pack."""
    id: UUID
    pack_id: UUID
    asset_type: AssetType
    content: str = Field(..., description="URL for media, text for copy assets")
    platform: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class ContentPackCreate(BaseModel):
    """Payload to trigger full content pack generation."""
    project_id: UUID
    vibe_check_input: VibeCheckInput
    asset_types: List[AssetType] = Field(
        default_factory=lambda: [AssetType.IMAGE, AssetType.CAPTION, AssetType.QUOTE]
    )
    quantity_per_type: int = Field(3, ge=1, le=10)


class ContentPack(BaseModel):
    """Full content pack returned from DB / generation pipeline."""
    id: UUID
    project_id: UUID
    vibe_score: float
    brief: str
    assets: List[GeneratedAsset] = []
    status: str = "pending"  # pending | generating | ready | failed
    created_at: datetime
    updated_at: datetime


class AssetUpdateRequest(BaseModel):
    """Payload for PATCH /asset/{id} — edit copy or swap style params."""
    content: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class AssetRegenerateRequest(BaseModel):
    """Payload for POST /asset/regenerate — regenerate with adjusted params."""
    asset_id: UUID
    style_adjustments: Optional[Dict[str, Any]] = None
    tone_override: Optional[str] = None
    personal_touch: Optional[str] = Field(
        None, description="User-provided context to personalise regeneration"
    )

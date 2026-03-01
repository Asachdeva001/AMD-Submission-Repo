"""
app/models/project.py — Pydantic v2 models for Projects and Brand Kits.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class BrandKit(BaseModel):
    """Brand identity parameters applied during content generation."""
    primary_color: str = Field("#6C63FF", description="Hex color code")
    secondary_color: str = Field("#FF6584", description="Hex color code")
    accent_color: str = Field("#43E97B", description="Hex color code")
    font_family: str = Field("Inter", description="Google Font family name")
    logo_url: Optional[str] = None
    brand_voice: str = Field(
        "authentic",
        description="e.g. professional, playful, edgy, authentic",
    )
    industry: str = Field("general", description="e.g. fashion, tech, wellness")
    extra_params: Dict[str, Any] = Field(default_factory=dict)


class ProjectCreate(BaseModel):
    """Payload to create a new project."""
    name: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = None
    brand_kit: Optional[BrandKit] = None
    platforms: List[str] = Field(
        default_factory=lambda: ["instagram"],
        description="Target social platforms",
    )


class Project(BaseModel):
    """Full project model returned from DB."""
    id: UUID
    owner_id: str
    name: str
    description: Optional[str] = None
    brand_kit: Optional[BrandKit] = None
    platforms: List[str] = []
    created_at: datetime
    updated_at: datetime


class ProjectUpdate(BaseModel):
    """Partial update payload for a project."""
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    description: Optional[str] = None
    brand_kit: Optional[BrandKit] = None
    platforms: Optional[List[str]] = None

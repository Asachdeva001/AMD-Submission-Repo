"""
app/models/scan.py — Pydantic v2 models for vibe / inclusion bias scanning.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class FlagSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class InclusionFlag(BaseModel):
    """A single bias or inclusion issue detected in content."""
    flag_type: str = Field(
        ...,
        description=(
            "e.g. gender_bias, cultural_stereotype, "
            "exclusionary_language, inauthenticity"
        ),
    )
    severity: FlagSeverity
    excerpt: str = Field(..., description="Offending text snippet")
    suggestion: str = Field(..., description="AI-generated improvement suggestion")


class PlatformFitScore(BaseModel):
    """How well the content fits each platform's audience norms."""
    platform: str
    score: float = Field(..., ge=0.0, le=100.0)
    rationale: str


class VibeScanInput(BaseModel):
    """Payload for POST /scan/vibe."""
    text: str = Field(..., min_length=1, max_length=10_000)
    platform: Optional[str] = None
    asset_id: Optional[UUID] = None


class ScanResult(BaseModel):
    """Full scan report returned by the bias / inclusion checker."""
    authenticity_score: float = Field(..., ge=0.0, le=100.0)
    overall_safe: bool
    flags: List[InclusionFlag] = []
    platform_fit: List[PlatformFitScore] = []
    summary: str
    raw_llm_response: Optional[Dict[str, Any]] = None


class VibeScan(BaseModel):
    """Persisted scan record stored in the DB."""
    id: UUID
    asset_id: Optional[UUID] = None
    user_id: str
    input_text: str
    result: ScanResult
    created_at: str

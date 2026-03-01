"""
app/models/user.py — Pydantic v2 models for Vibe Studio users.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserProfile(BaseModel):
    """User profile returned by get_current_user() and most authenticated endpoints."""
    id: str = Field(..., description="Supabase user UUID (sub claim)")
    email: EmailStr
    full_name: str = ""
    avatar_url: str = ""
    role: str = "authenticated"


class UserCreate(BaseModel):
    """Payload for registering a new user via email/password (used internally)."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


class UserPublic(BaseModel):
    """Publicly-safe user representation (no sensitive fields)."""
    id: str
    email: EmailStr
    full_name: str = ""
    avatar_url: str = ""
    created_at: Optional[datetime] = None


class GoogleCallbackRequest(BaseModel):
    """Payload sent from the Next.js frontend after Google OAuth callback."""
    access_token: str = Field(..., description="Google OAuth access token")
    id_token: str = Field(..., description="Google OIDC ID token")


class AuthResponse(BaseModel):
    """Response returned after successful Google callback."""
    access_token: str = Field(..., description="Supabase session access token")
    refresh_token: str = Field(..., description="Supabase session refresh token")
    user: UserPublic
    expires_in: int = Field(3600, description="Token lifetime in seconds")

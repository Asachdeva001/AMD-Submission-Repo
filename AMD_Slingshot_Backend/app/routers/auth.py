"""
app/routers/auth.py — Authentication router.

POST /auth/google-callback  (public — no auth required)
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status

from app.models.user import AuthResponse, GoogleCallbackRequest, UserPublic
from app.services.supabase_client import get_supabase

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/google-callback",
    response_model=dict,
    summary="Exchange Google OAuth tokens for a Supabase session",
)
async def google_callback(payload: GoogleCallbackRequest) -> dict:
    """
    Receives the Google OAuth access_token + id_token from the Next.js frontend,
    exchanges them with Supabase for a session, and returns the session tokens.

    No authentication required — this IS the authentication endpoint.
    """
    supabase = get_supabase()

    try:
        # Sign in via Google ID token using supabase-py's auth.sign_in_with_id_token
        response = supabase.auth.sign_in_with_id_token(
            {
                "provider": "google",
                "token": payload.id_token,
                "access_token": payload.access_token,
            }
        )
    except Exception as exc:
        logger.error("Google callback Supabase error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Google sign-in failed: {exc}",
        )

    session = response.session
    user = response.user

    if not session or not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Supabase returned no session for the provided Google tokens.",
        )

    user_public = UserPublic(
        id=user.id,
        email=user.email or "",
        full_name=(user.user_metadata or {}).get("full_name", ""),
        avatar_url=(user.user_metadata or {}).get("avatar_url", ""),
        created_at=user.created_at,
    )

    auth_response = AuthResponse(
        access_token=session.access_token,
        refresh_token=session.refresh_token,
        user=user_public,
        expires_in=session.expires_in or 3600,
    )

    return {
        "success": True,
        "data": auth_response.model_dump(),
    }

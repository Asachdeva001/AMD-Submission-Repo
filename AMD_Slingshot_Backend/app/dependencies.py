"""
app/dependencies.py — FastAPI dependencies.

get_current_user: validates Supabase JWT Bearer token, returns UserProfile.
"""

from __future__ import annotations

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings
from app.models.user import UserProfile

_bearer = HTTPBearer(auto_error=True)
_settings = get_settings()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> UserProfile:
    """
    Validate the Supabase JWT (RS256 / HS256) passed as `Authorization: Bearer <token>`.
    Returns a UserProfile populated from the JWT claims.

    Raises:
        401 — missing / invalid / expired token.
    """
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            _settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False},  # Supabase tokens omit audience by default
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {exc}",
            headers={"WWW-Authenticate": "Bearer"},
        )

    sub: str | None = payload.get("sub")
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing 'sub' claim.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    email: str = payload.get("email", "")
    user_metadata: dict = payload.get("user_metadata", {})

    return UserProfile(
        id=sub,
        email=email,
        full_name=user_metadata.get("full_name", ""),
        avatar_url=user_metadata.get("avatar_url", ""),
        role=payload.get("role", "authenticated"),
    )

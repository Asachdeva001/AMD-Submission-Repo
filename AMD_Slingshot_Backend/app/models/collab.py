"""
app/models/collab.py — Pydantic v2 models for collaboration and team features.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class CollabRole(str, Enum):
    OWNER = "owner"
    EDITOR = "editor"
    VIEWER = "viewer"
    COMMENTER = "commenter"


class CollabStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    REVOKED = "revoked"


class CollabInvite(BaseModel):
    """Payload for POST /collab/invite."""
    project_id: UUID
    invitee_email: EmailStr
    role: CollabRole = CollabRole.EDITOR
    message: Optional[str] = Field(None, max_length=500)


class Collaborator(BaseModel):
    """A collaborator record stored in the DB."""
    id: UUID
    project_id: UUID
    user_id: str
    email: EmailStr
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    role: CollabRole
    status: CollabStatus = CollabStatus.PENDING
    invited_at: datetime
    accepted_at: Optional[datetime] = None


class CollabProject(BaseModel):
    """Project detail enriched with collaborator list."""
    id: UUID
    name: str
    description: Optional[str] = None
    owner_id: str
    collaborators: List[Collaborator] = []
    created_at: datetime
    updated_at: datetime


class InviteResponse(BaseModel):
    """Response returned after sending a collaboration invite."""
    invite_id: UUID
    invitee_email: EmailStr
    role: CollabRole
    status: CollabStatus
    project_id: UUID
    sent_at: datetime

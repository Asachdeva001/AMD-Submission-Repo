"""
app/routers/collab.py — Collaboration and team management router.

POST /collab/invite          — Invite a collaborator to a project
GET  /collab/project/{id}    — Get project + collaborator list
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.models.collab import (
    CollabInvite,
    CollabProject,
    CollabRole,
    CollabStatus,
    Collaborator,
    InviteResponse,
)
from app.models.user import UserProfile
from app.services.supabase_client import get_supabase

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/collab", tags=["Collaboration"])


@router.post("/invite", summary="Invite a collaborator to a project")
async def invite_collaborator(
    payload: CollabInvite,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Send a collaboration invite to a user by email.

    - Validates the project exists and belongs to the current user.
    - Checks the invitee exists in Supabase Auth.
    - Inserts a 'pending' collaborator record.
    - (In production, an email with an accept link would be sent here.)
    """
    supabase = get_supabase()

    # Verify project ownership
    project_resp = (
        supabase.table("projects")
        .select("id, name, owner_id")
        .eq("id", str(payload.project_id))
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not project_resp.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found or you are not the owner.",
        )

    # Prevent self-invite
    if payload.invitee_email == current_user.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot invite yourself.",
        )

    # Check for existing pending/accepted invite
    existing_resp = (
        supabase.table("collaborators")
        .select("id, status")
        .eq("project_id", str(payload.project_id))
        .eq("email", payload.invitee_email)
        .maybe_single()
        .execute()
    )
    if existing_resp.data:
        existing_status = existing_resp.data.get("status", "")
        if existing_status in (CollabStatus.PENDING.value, CollabStatus.ACCEPTED.value):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Invite already exists with status '{existing_status}'.",
            )

    # Attempt to look up invitee in auth.users via admin API
    invitee_user_id = ""
    try:
        users_resp = supabase.auth.admin.list_users()
        for u in (users_resp or []):
            if getattr(u, "email", None) == payload.invitee_email:
                invitee_user_id = u.id
                break
    except Exception as exc:
        logger.warning("Could not resolve invitee user ID: %s", exc)

    invite_id = uuid.uuid4()
    now = datetime.now(timezone.utc)

    supabase.table("collaborators").insert({
        "id": str(invite_id),
        "project_id": str(payload.project_id),
        "user_id": invitee_user_id,
        "email": payload.invitee_email,
        "role": payload.role.value,
        "status": CollabStatus.PENDING.value,
        "invited_by": current_user.id,
        "message": payload.message,
        "invited_at": now.isoformat(),
        "accepted_at": None,
    }).execute()

    response = InviteResponse(
        invite_id=invite_id,
        invitee_email=payload.invitee_email,
        role=payload.role,
        status=CollabStatus.PENDING,
        project_id=payload.project_id,
        sent_at=now,
    )
    return {"success": True, "data": response.model_dump()}


@router.get("/project/{project_id}", summary="Get project with its collaborators")
async def get_collab_project(
    project_id: str,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Returns the project details along with the full collaborator list.
    Accessible by the project owner or any accepted collaborator.
    """
    supabase = get_supabase()

    # Fetch project
    project_resp = (
        supabase.table("projects")
        .select("*")
        .eq("id", project_id)
        .maybe_single()
        .execute()
    )
    if not project_resp.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    project_data = project_resp.data
    owner_id: str = project_data.get("owner_id", "")

    # Access check: owner OR accepted collaborator
    if owner_id != current_user.id:
        access_resp = (
            supabase.table("collaborators")
            .select("id")
            .eq("project_id", project_id)
            .eq("user_id", current_user.id)
            .eq("status", CollabStatus.ACCEPTED.value)
            .maybe_single()
            .execute()
        )
        if not access_resp.data:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this project.",
            )

    # Fetch collaborators
    collabs_resp = (
        supabase.table("collaborators")
        .select("*")
        .eq("project_id", project_id)
        .execute()
    )

    collaborators: list[Collaborator] = []
    for row in (collabs_resp.data or []):
        try:
            collaborators.append(
                Collaborator(
                    id=uuid.UUID(row["id"]),
                    project_id=uuid.UUID(row["project_id"]),
                    user_id=row.get("user_id", ""),
                    email=row["email"],
                    full_name=row.get("full_name"),
                    avatar_url=row.get("avatar_url"),
                    role=CollabRole(row.get("role", "viewer")),
                    status=CollabStatus(row.get("status", "pending")),
                    invited_at=datetime.fromisoformat(row["invited_at"]),
                    accepted_at=(
                        datetime.fromisoformat(row["accepted_at"])
                        if row.get("accepted_at")
                        else None
                    ),
                )
            )
        except Exception as exc:
            logger.warning("Could not parse collaborator row: %s | %s", exc, row.get("id"))

    collab_project = CollabProject(
        id=uuid.UUID(project_data["id"]),
        name=project_data["name"],
        description=project_data.get("description"),
        owner_id=owner_id,
        collaborators=collaborators,
        created_at=datetime.fromisoformat(project_data["created_at"]),
        updated_at=datetime.fromisoformat(project_data["updated_at"]),
    )

    return {"success": True, "data": collab_project.model_dump()}

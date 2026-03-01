"""
app/routers/asset.py — Asset management router.

PATCH /asset/{id}          — Edit asset content or metadata
POST  /asset/regenerate    — Regenerate an asset with adjusted params
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.models.content_pack import (
    AssetRegenerateRequest,
    AssetType,
    AssetUpdateRequest,
    GeneratedAsset,
)
from app.models.user import UserProfile
from app.services import brand_kit as brand_kit_svc
from app.services import image_gen, text_gen
from app.services.supabase_client import get_supabase
from app.utils.prompt_builder import (
    build_personal_touch_prompt,
    build_tone_adjusted_prompt,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/asset", tags=["Assets"])


@router.patch("/{asset_id}", summary="Update asset content or metadata")
async def update_asset(
    asset_id: str,
    payload: AssetUpdateRequest,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Edit the content or metadata of an existing generated asset.
    Only the asset owner can edit it.
    """
    supabase = get_supabase()

    existing = (
        supabase.table("generated_assets")
        .select("*")
        .eq("id", asset_id)
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found or access denied.",
        )

    update_fields: dict = {"updated_at": datetime.now(timezone.utc).isoformat()}
    if payload.content is not None:
        update_fields["content"] = payload.content
    if payload.metadata is not None:
        update_fields["metadata"] = payload.metadata

    updated = (
        supabase.table("generated_assets")
        .update(update_fields)
        .eq("id", asset_id)
        .execute()
    )

    return {
        "success": True,
        "data": updated.data[0] if updated.data else {"id": asset_id, **update_fields},
    }


@router.post("/regenerate", summary="Regenerate an asset with adjusted style or tone")
async def regenerate_asset(
    payload: AssetRegenerateRequest,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Regenerate a content asset with:
    - Optional tone override (shift voice/style)
    - Optional style_adjustments (image style params)
    - Optional personal_touch (inject creator's personality)

    Returns a newly generated asset without replacing the original.
    """
    supabase = get_supabase()

    original = (
        supabase.table("generated_assets")
        .select("*")
        .eq("id", str(payload.asset_id))
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )
    if not original.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found or access denied.",
        )

    asset_data = original.data
    asset_type = AssetType(asset_data["asset_type"])
    original_content = asset_data.get("content", "")
    platform = asset_data.get("platform", "instagram")
    pack_id = asset_data.get("pack_id", "")

    # Build the base generation prompt from original content
    base_prompt = original_content

    # Apply tone adjustment
    if payload.tone_override:
        base_prompt = build_tone_adjusted_prompt(base_prompt, payload.tone_override)

    # Inject personal touch
    if payload.personal_touch:
        base_prompt = build_personal_touch_prompt(base_prompt, payload.personal_touch)

    # Generate new content
    new_content = ""
    try:
        if asset_type == AssetType.CAPTION:
            new_content = await text_gen.raw_llm_call(
                base_prompt,
                system=f"Write a {platform} caption. Return only the caption text.",
                max_tokens=400,
            )
        elif asset_type == AssetType.QUOTE:
            new_content = await text_gen.raw_llm_call(
                base_prompt,
                system="Write one short punchy quote. Return only the quote.",
                max_tokens=100,
            )
        elif asset_type == AssetType.SCRIPT:
            new_content = await text_gen.raw_llm_call(
                base_prompt,
                system="Write a video script with Hook/Body/CTA sections. Return only the script.",
                max_tokens=700,
            )
        elif asset_type == AssetType.IMAGE:
            style_params = payload.style_adjustments or {}
            new_content = await image_gen.generate_image(base_prompt, style_params)
        else:
            new_content = f"[{asset_type} regeneration not supported]"
    except Exception as exc:
        logger.error("Asset regeneration failed for %s: %s", payload.asset_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Regeneration failed: {exc}",
        )

    # Persist new asset as a separate record
    new_asset_id = uuid.uuid4()
    now = datetime.now(timezone.utc)
    supabase.table("generated_assets").insert({
        "id": str(new_asset_id),
        "pack_id": pack_id,
        "owner_id": current_user.id,
        "asset_type": asset_type.value,
        "content": new_content,
        "platform": platform,
        "metadata": {
            "regenerated_from": str(payload.asset_id),
            "tone_override": payload.tone_override,
            "personal_touch": payload.personal_touch,
        },
        "created_at": now.isoformat(),
    }).execute()

    new_asset = GeneratedAsset(
        id=new_asset_id,
        pack_id=uuid.UUID(pack_id) if pack_id else uuid.uuid4(),
        asset_type=asset_type,
        content=new_content,
        platform=platform,
        metadata={"regenerated_from": str(payload.asset_id)},
        created_at=now,
    )

    return {"success": True, "data": new_asset.model_dump()}

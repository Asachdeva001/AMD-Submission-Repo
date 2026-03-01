"""
app/routers/vibe.py — Vibe analysis and content pack generation router.

POST /vibe/check         — Analyse topic vibe, return score + brief
POST /vibe/generate      — Generate full content pack (images, captions, quotes)
GET  /vibe/pack/{pack_id} — Retrieve generated content pack
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user
from app.models.content_pack import (
    AssetType,
    ContentPack,
    ContentPackCreate,
    GeneratedAsset,
    VibeCheckInput,
    VibeCheckResult,
)
from app.models.user import UserProfile
from app.services import brand_kit as brand_kit_svc
from app.services import image_gen, text_gen
from app.services.supabase_client import get_supabase
from app.utils.prompt_builder import build_vibe_brief_prompt

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/vibe", tags=["Vibe"])


# ── POST /vibe/check ──────────────────────────────────────────────────────────

@router.post("/check", summary="Analyse topic vibe and return creative brief")
async def check_vibe(
    payload: VibeCheckInput,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Run AI vibe analysis on the given topic.
    Returns: vibe_score, suggested_tones, trending_angles, best_format, brief.
    """
    prompt = build_vibe_brief_prompt(
        topic=payload.topic,
        platform=payload.platform,
        mood=payload.mood,
        audience=payload.target_audience,
    )

    system = (
        "You are an elite social media strategist. "
        "Always respond with valid JSON only — no markdown, no explanation."
    )

    raw = await text_gen.raw_llm_call(prompt, system=system, max_tokens=800)

    # Strip markdown fences if present
    cleaned = raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        logger.error("Vibe check JSON parse error. Raw=%s", raw[:300])
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI returned malformed response. Please try again.",
        )

    result = VibeCheckResult(
        vibe_score=float(parsed.get("vibe_score", 70.0)),
        suggested_tones=parsed.get("suggested_tones", []),
        trending_angles=parsed.get("trending_angles", []),
        best_format=parsed.get("best_format", "static post"),
        estimated_reach_tier=parsed.get("estimated_reach_tier", "mid"),
        brief=parsed.get("brief", ""),
    )

    return {"success": True, "data": result.model_dump()}


# ── POST /vibe/generate ───────────────────────────────────────────────────────

@router.post("/generate", summary="Generate a full content pack")
async def generate_content_pack(
    payload: ContentPackCreate,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Orchestrates generation of all requested asset types:
      - Captions via text_gen
      - Images via image_gen (Replicate → R2)
      - Quotes via text_gen
    Persists assets to Supabase and returns the full ContentPack.
    """
    supabase = get_supabase()
    vibe_input = payload.vibe_check_input
    pack_id = uuid.uuid4()
    now = datetime.now(timezone.utc)

    # ── Fetch project brand kit ───────────────────────────────────────────────
    project_resp = (
        supabase.table("projects")
        .select("*")
        .eq("id", str(payload.project_id))
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )
    project_data = project_resp.data
    brand_kit = None
    if project_data and project_data.get("brand_kit"):
        from app.models.project import BrandKit
        brand_kit = BrandKit(**project_data["brand_kit"])

    # ── Vibe check to get brief ───────────────────────────────────────────────
    vibe_prompt = build_vibe_brief_prompt(
        topic=vibe_input.topic,
        platform=vibe_input.platform,
        mood=vibe_input.mood,
        audience=vibe_input.target_audience,
    )
    vibe_raw = await text_gen.raw_llm_call(
        vibe_prompt,
        system="Respond with valid JSON only.",
        max_tokens=600,
    )
    try:
        cleaned = vibe_raw.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
        vibe_parsed = json.loads(cleaned)
    except Exception:
        vibe_parsed = {"vibe_score": 70.0, "brief": vibe_input.topic}

    vibe_score = float(vibe_parsed.get("vibe_score", 70.0))
    brief = vibe_parsed.get("brief", vibe_input.topic)

    # ── Insert pack record ────────────────────────────────────────────────────
    supabase.table("content_packs").insert({
        "id": str(pack_id),
        "project_id": str(payload.project_id),
        "owner_id": current_user.id,
        "vibe_score": vibe_score,
        "brief": brief,
        "status": "generating",
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
    }).execute()

    # ── Generate assets ───────────────────────────────────────────────────────
    generated_assets: list[GeneratedAsset] = []

    for _ in range(payload.quantity_per_type):
        for asset_type in payload.asset_types:
            asset_id = uuid.uuid4()
            content = ""

            try:
                if asset_type == AssetType.CAPTION:
                    content = await text_gen.generate_caption(
                        topic=brief,
                        tone=vibe_input.mood or "engaging",
                        platform=vibe_input.platform,
                        brand_voice=brand_kit.brand_voice if brand_kit else "authentic",
                    )

                elif asset_type == AssetType.QUOTE:
                    content = await text_gen.generate_quote(
                        topic=brief,
                        tone=vibe_input.mood or "inspiring",
                    )

                elif asset_type == AssetType.SCRIPT:
                    content = await text_gen.generate_script(
                        topic=brief,
                        platform=vibe_input.platform,
                        brand_voice=brand_kit.brand_voice if brand_kit else "authentic",
                    )

                elif asset_type == AssetType.IMAGE:
                    img_prompt = f"High quality social media image for: {brief}"
                    if brand_kit:
                        img_prompt = brand_kit_svc.apply_to_image_prompt(img_prompt, brand_kit)
                        style_params = brand_kit_svc.build_style_params(brand_kit)
                    else:
                        style_params = {}
                    content = await image_gen.generate_image(img_prompt, style_params)

                else:
                    content = f"[{asset_type} generation not yet implemented]"

                # Persist asset
                supabase.table("generated_assets").insert({
                    "id": str(asset_id),
                    "pack_id": str(pack_id),
                    "owner_id": current_user.id,
                    "asset_type": asset_type.value,
                    "content": content,
                    "platform": vibe_input.platform,
                    "metadata": {},
                    "created_at": now.isoformat(),
                }).execute()

                generated_assets.append(
                    GeneratedAsset(
                        id=asset_id,
                        pack_id=pack_id,
                        asset_type=asset_type,
                        content=content,
                        platform=vibe_input.platform,
                        metadata={},
                        created_at=now,
                    )
                )
            except Exception as exc:
                logger.error("Asset generation failed (%s): %s", asset_type, exc)

    # ── Update pack status → ready ────────────────────────────────────────────
    supabase.table("content_packs").update({
        "status": "ready",
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", str(pack_id)).execute()

    pack = ContentPack(
        id=pack_id,
        project_id=payload.project_id,
        vibe_score=vibe_score,
        brief=brief,
        assets=generated_assets,
        status="ready",
        created_at=now,
        updated_at=datetime.now(timezone.utc),
    )
    return {"success": True, "data": pack.model_dump()}


# ── GET /vibe/pack/{pack_id} ──────────────────────────────────────────────────

@router.get("/pack/{pack_id}", summary="Retrieve a content pack by ID")
async def get_content_pack(
    pack_id: str,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """Fetch a previously generated content pack with all its assets."""
    supabase = get_supabase()

    pack_resp = (
        supabase.table("content_packs")
        .select("*")
        .eq("id", pack_id)
        .eq("owner_id", current_user.id)
        .maybe_single()
        .execute()
    )

    if not pack_resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content pack not found.")

    assets_resp = (
        supabase.table("generated_assets")
        .select("*")
        .eq("pack_id", pack_id)
        .execute()
    )

    return {
        "success": True,
        "data": {
            "pack": pack_resp.data,
            "assets": assets_resp.data or [],
        },
    }

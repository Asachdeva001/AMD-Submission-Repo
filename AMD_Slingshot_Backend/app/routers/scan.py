"""
app/routers/scan.py — Content inclusion/bias scan router.

POST /scan/vibe  — Run LLM-based inclusion + bias scan on content text
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.models.scan import VibeScanInput
from app.models.user import UserProfile
from app.services import bias_scan
from app.services.supabase_client import get_supabase

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/scan", tags=["Scan"])


@router.post("/vibe", summary="Run inclusion and bias scan on content")
async def scan_vibe(
    payload: VibeScanInput,
    current_user: UserProfile = Depends(get_current_user),
) -> dict:
    """
    Runs the full LLM-based inclusion, bias, and authenticity scan.

    Checks for:
    - Gender bias
    - Cultural stereotypes
    - Exclusionary language
    - Inauthenticity markers

    Returns structured flags, authenticity score, and per-platform fit scores.
    """
    scan_result = await bias_scan.scan_content(
        text=payload.text,
        platform=payload.platform,
    )

    # Persist scan result to Supabase
    supabase = get_supabase()
    scan_id = uuid.uuid4()
    now = datetime.now(timezone.utc)

    try:
        supabase.table("vibe_scans").insert({
            "id": str(scan_id),
            "user_id": current_user.id,
            "asset_id": str(payload.asset_id) if payload.asset_id else None,
            "input_text": payload.text[:5000],  # cap stored text length
            "result": scan_result.model_dump(),
            "created_at": now.isoformat(),
        }).execute()
    except Exception as exc:
        logger.warning("Could not persist scan result: %s", exc)

    return {
        "success": True,
        "data": {
            "scan_id": str(scan_id),
            "result": scan_result.model_dump(),
        },
    }

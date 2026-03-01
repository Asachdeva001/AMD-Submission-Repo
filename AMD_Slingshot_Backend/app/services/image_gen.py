"""
app/services/image_gen.py — Image generation via Replicate API (FLUX / SDXL).

Flow:
  1. POST prediction to Replicate → get prediction_id
  2. Poll GET /predictions/{id} until status == "succeeded"
  3. Upload resulting image bytes to Cloudflare R2 via r2_storage.py
  4. Return signed R2 URL

Public interface:
  generate_image(prompt, style_params) → str (R2 signed URL)
"""

from __future__ import annotations

import asyncio
import logging
import uuid
from typing import Any

import httpx

from app.config import get_settings
from app.services import r2_storage

logger = logging.getLogger(__name__)
_settings = get_settings()

REPLICATE_API_BASE = "https://api.replicate.com/v1"

# Default FLUX model on Replicate
FLUX_MODEL_VERSION = (
    "black-forest-labs/flux-schnell"  # can be overridden via style_params
)

_POLL_INTERVAL_SECS = 2
_MAX_POLLS = 60  # 2 min timeout


async def _start_prediction(prompt: str, style_params: dict[str, Any]) -> str:
    """Start a Replicate prediction and return the prediction ID."""
    model = style_params.pop("model_version", FLUX_MODEL_VERSION)

    payload: dict[str, Any] = {
        "input": {
            "prompt": prompt,
            "num_outputs": 1,
            "aspect_ratio": style_params.get("aspect_ratio", "1:1"),
            "output_format": "webp",
            "output_quality": 90,
            **{k: v for k, v in style_params.items() if k != "aspect_ratio"},
        }
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{REPLICATE_API_BASE}/models/{model}/predictions",
            headers={
                "Authorization": f"Token {_settings.REPLICATE_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["id"]


async def _poll_prediction(prediction_id: str) -> str:
    """Poll until the prediction is done. Returns the output image URL."""
    async with httpx.AsyncClient(timeout=10) as client:
        for attempt in range(_MAX_POLLS):
            resp = await client.get(
                f"{REPLICATE_API_BASE}/predictions/{prediction_id}",
                headers={"Authorization": f"Token {_settings.REPLICATE_API_KEY}"},
            )
            resp.raise_for_status()
            data = resp.json()
            status = data.get("status")

            if status == "succeeded":
                output = data.get("output")
                if isinstance(output, list) and output:
                    return output[0]
                raise RuntimeError("Replicate returned empty output list.")

            if status in ("failed", "canceled"):
                error = data.get("error", "Unknown error")
                raise RuntimeError(f"Replicate prediction {status}: {error}")

            logger.debug(
                "Prediction %s — status=%s (attempt %d/%d)",
                prediction_id,
                status,
                attempt + 1,
                _MAX_POLLS,
            )
            await asyncio.sleep(_POLL_INTERVAL_SECS)

    raise TimeoutError(f"Replicate prediction {prediction_id} timed out after 2 min.")


async def _download_image(url: str) -> bytes:
    """Download image bytes from the Replicate CDN URL."""
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.content


async def generate_image(
    prompt: str,
    style_params: dict[str, Any] | None = None,
) -> str:
    """
    Full image generation pipeline:
      1. Start Replicate prediction
      2. Poll for result
      3. Download image bytes
      4. Upload to Cloudflare R2
      5. Return signed R2 URL
    """
    params = dict(style_params or {})

    logger.info("Starting Replicate image generation | prompt=%r", prompt[:80])
    prediction_id = await _start_prediction(prompt, params)

    image_url = await _poll_prediction(prediction_id)
    image_bytes = await _download_image(image_url)

    r2_key = f"generated/{uuid.uuid4()}.webp"
    signed_url = await r2_storage.upload_file(image_bytes, r2_key)

    logger.info("Image uploaded to R2 | key=%s", r2_key)
    return signed_url

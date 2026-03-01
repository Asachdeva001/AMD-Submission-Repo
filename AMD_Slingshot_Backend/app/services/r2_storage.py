"""
app/services/r2_storage.py — Cloudflare R2 file upload via boto3 (S3-compatible).

upload_file(file_bytes, key) → str  (presigned URL valid for 7 days)
get_signed_url(key) → str
"""

from __future__ import annotations

import asyncio
import logging
from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.config import get_settings

logger = logging.getLogger(__name__)
_settings = get_settings()

PRESIGN_EXPIRES_SECS = 60 * 60 * 24 * 7  # 7 days


@lru_cache()
def _get_s3_client():
    """Lazily initialised boto3 S3 client pointed at Cloudflare R2."""
    return boto3.client(
        "s3",
        endpoint_url=_settings.CLOUDFLARE_R2_ENDPOINT,
        aws_access_key_id=_settings.CLOUDFLARE_R2_ACCESS_KEY,
        aws_secret_access_key=_settings.CLOUDFLARE_R2_SECRET_KEY,
        config=Config(
            signature_version="s3v4",
            retries={"max_attempts": 3, "mode": "standard"},
        ),
    )


def _sync_upload(file_bytes: bytes, key: str) -> str:
    """Blocking upload — run in thread pool from async context."""
    client = _get_s3_client()
    bucket = _settings.CLOUDFLARE_R2_BUCKET

    # Detect content type from key extension
    content_type = "application/octet-stream"
    ext = key.split(".")[-1].lower()
    _mime = {
        "webp": "image/webp",
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "mp4": "video/mp4",
        "mp3": "audio/mpeg",
        "pdf": "application/pdf",
    }
    content_type = _mime.get(ext, content_type)

    try:
        client.put_object(
            Bucket=bucket,
            Key=key,
            Body=file_bytes,
            ContentType=content_type,
        )
        url: str = client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket, "Key": key},
            ExpiresIn=PRESIGN_EXPIRES_SECS,
        )
        return url
    except (BotoCoreError, ClientError) as exc:
        logger.error("R2 upload failed for key=%s: %s", key, exc)
        raise


async def upload_file(file_bytes: bytes, key: str) -> str:
    """
    Async wrapper — uploads file_bytes to R2 and returns a 7-day presigned URL.

    Args:
        file_bytes: Raw file content.
        key: R2 object key (e.g. 'generated/abc123.webp').

    Returns:
        Presigned HTTPS URL string.
    """
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _sync_upload, file_bytes, key)


def get_signed_url(key: str) -> str:
    """Generate a presigned URL for an existing R2 object (synchronous)."""
    client = _get_s3_client()
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": _settings.CLOUDFLARE_R2_BUCKET, "Key": key},
        ExpiresIn=PRESIGN_EXPIRES_SECS,
    )

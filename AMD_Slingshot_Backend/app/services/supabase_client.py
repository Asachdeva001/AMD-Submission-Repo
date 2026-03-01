"""
app/services/supabase_client.py — Supabase client singleton.
"""

from __future__ import annotations

import logging
from functools import lru_cache

from supabase import Client, create_client

from app.config import get_settings

logger = logging.getLogger(__name__)


@lru_cache()
def get_supabase() -> Client:
    """
    Returns a cached Supabase admin client initialised with the service role key.
    Use this inside route handlers and services — never instantiate directly.
    """
    settings = get_settings()
    client: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
    logger.info("Supabase client initialised (url=%s)", settings.SUPABASE_URL)
    return client

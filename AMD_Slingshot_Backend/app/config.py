"""
app/config.py — All environment variables loaded via Pydantic BaseSettings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Supabase ──────────────────────────────────────────────────────────────
    SUPABASE_URL: str
    SUPABASE_SERVICE_KEY: str
    SUPABASE_JWT_SECRET: str

    # ── AI / Text Generation ──────────────────────────────────────────────────
    GROQ_API_KEY: str
    OPENAI_API_KEY: str
    USE_GROQ: bool = True  # True → Groq primary, False → OpenAI fallback

    # ── Image Generation ─────────────────────────────────────────────────────
    REPLICATE_API_KEY: str

    # ── Cloudflare R2 Storage ────────────────────────────────────────────────
    CLOUDFLARE_R2_BUCKET: str
    CLOUDFLARE_R2_ACCESS_KEY: str
    CLOUDFLARE_R2_SECRET_KEY: str
    CLOUDFLARE_R2_ENDPOINT: str  # e.g. https://<account-id>.r2.cloudflarestorage.com

    # ── Social Platforms ─────────────────────────────────────────────────────
    META_APP_ID: str
    META_APP_SECRET: str
    TWITTER_API_KEY: str
    TWITTER_API_SECRET: str

    # ── Music APIs ───────────────────────────────────────────────────────────
    FREESOUND_API_KEY: str

    # ── App Config ───────────────────────────────────────────────────────────
    FRONTEND_URL: str = "http://localhost:3000"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton — call get_settings() anywhere in the app."""
    return Settings()

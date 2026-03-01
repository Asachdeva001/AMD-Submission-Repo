"""
app/main.py — FastAPI application entry point for Vibe Studio API.

Responsibilities:
  - App initialization with metadata
  - CORS middleware configuration
  - Router registration under /api/v1 prefix
  - Global exception handlers (401, 404, 422, 500)
  - Lifespan context: Supabase init, APScheduler start/stop
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routers import analytics, asset, auth, collab, publish, scan, vibe
from app.services.scheduler import start_scheduler, stop_scheduler
from app.services.supabase_client import get_supabase

# ── Logger ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("vibe_studio")

settings = get_settings()


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan handler.
    Startup: initialise Supabase client, start APScheduler.
    Shutdown: stop APScheduler gracefully.
    """
    # ── Startup ───────────────────────────────────────────────────────────────
    logger.info("Vibe Studio API starting up…")

    # Initialise (and cache) Supabase client — validates connection
    try:
        get_supabase()
        logger.info("✓ Supabase client initialised.")
    except Exception as exc:
        logger.error("✗ Supabase init failed: %s", exc)

    # Start APScheduler background job
    try:
        start_scheduler()
        logger.info("✓ APScheduler started.")
    except Exception as exc:
        logger.error("✗ APScheduler failed to start: %s", exc)

    logger.info("🎵 Vibe Studio API ready.")
    yield

    # ── Shutdown ──────────────────────────────────────────────────────────────
    logger.info("Vibe Studio API shutting down…")
    stop_scheduler()
    logger.info("✓ APScheduler stopped. Goodbye.")


# ── App factory ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="Vibe Studio API",
    description=(
        "GenAI-powered content creation platform. "
        "Generate, scan, schedule, and analyse social media content at scale."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global exception handlers ─────────────────────────────────────────────────

@app.exception_handler(401)
async def unauthorized_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"success": False, "error": "Unauthorized. Please provide a valid Bearer token."},
    )


@app.exception_handler(403)
async def forbidden_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"success": False, "error": "Forbidden. You do not have permission to perform this action."},
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"success": False, "error": "Resource not found."},
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = exc.errors()
    readable = [
        f"{' → '.join(str(loc) for loc in e['loc'])}: {e['msg']}"
        for e in errors
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": "Validation failed.",
            "details": readable,
        },
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled 500 on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "error": "Internal server error. Please try again later."},
    )


# ── Router registration ───────────────────────────────────────────────────────

API_PREFIX = settings.API_V1_PREFIX  # /api/v1

app.include_router(auth.router,      prefix=API_PREFIX)
app.include_router(vibe.router,      prefix=API_PREFIX)
app.include_router(scan.router,      prefix=API_PREFIX)
app.include_router(asset.router,     prefix=API_PREFIX)
app.include_router(publish.router,   prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
app.include_router(collab.router,    prefix=API_PREFIX)


# ── Health check ──────────────────────────────────────────────────────────────

@app.get("/health", tags=["Health"], summary="API health check")
async def health_check() -> dict:
    """Returns 200 OK when the API is running. Used by Railway health probes."""
    return {"success": True, "data": {"status": "ok", "service": "Vibe Studio API"}}


@app.get("/", tags=["Root"], include_in_schema=False)
async def root() -> dict:
    return {
        "success": True,
        "data": {
            "message": "Welcome to Vibe Studio API 🎵",
            "docs": "/docs",
            "version": "1.0.0",
        },
    }

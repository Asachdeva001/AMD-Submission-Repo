# 🎵 Vibe Studio API

> **GenAI-powered social media content platform backend.**  
> Generate, scan, schedule, and analyse content across Instagram, Twitter, and LinkedIn — all from a single API.

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green?logo=fastapi)](https://fastapi.tiangolo.com)
[![Supabase](https://img.shields.io/badge/Supabase-Auth%20%2B%20DB-3ECF8E?logo=supabase)](https://supabase.com)
[![Railway](https://img.shields.io/badge/Deploy-Railway-0B0D0E?logo=railway)](https://railway.app)

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [API Reference](#api-reference)
- [Setup — Local Development](#setup--local-development)
- [Environment Variables](#environment-variables)
- [Running with Docker](#running-with-docker)
- [Deploying to Railway](#deploying-to-railway)
- [Supabase Schema](#supabase-schema)
- [Tech Stack](#tech-stack)
- [Key Design Decisions](#key-design-decisions)

---

## Overview

Vibe Studio is a GenAI content platform built for modern creators and brands. The backend provides:

| Feature | Description |
|---|---|
| **Vibe Check** | AI analyses a topic and returns a vibe score, trending angles, format recommendations, and a full creative brief |
| **Content Pack Generation** | Orchestrated pipeline: captions, scripts, quotes (Groq/OpenAI), and images (Replicate FLUX → Cloudflare R2) |
| **Bias / Inclusion Scanner** | LLM-powered DEI checker that flags gender bias, cultural stereotypes, exclusionary language, and inauthenticity |
| **Social Publishing** | Immediate or scheduled publish to Instagram (Meta Graph API), Twitter/X API v2, and LinkedIn UGC Posts |
| **Scheduled Posts** | APScheduler runs every 60s on startup, executes due posts, marks pass/fail in Supabase |
| **Analytics & Vibe Report** | Pulls engagement from Meta + Twitter APIs, calculates burnout score, generates AI narrative insights |
| **Collaboration** | Invite teammates by email with role-based access (owner / editor / viewer / commenter) |
| **Brand Kit** | Injects brand colors, voice, and logo context into every generation prompt |
| **Best Time Algorithm** | Returns optimal posting windows per platform based on engagement benchmarks |
| **Music Matching** | Matches background music to content vibe via Freesound + Jamendo APIs |

---

## Architecture

```
Next.js Frontend
      │
      │  Bearer JWT (Supabase)
      ▼
┌─────────────────────────────────────────────────────┐
│                  FastAPI (Vibe Studio API)           │
│                                                     │
│  Routers: auth · vibe · scan · asset · publish      │
│           analytics · collab                        │
│                                                     │
│  Services:                                          │
│    text_gen.py    ──► Groq LLaMA-3 / OpenAI GPT-4o │
│    image_gen.py   ──► Replicate FLUX → R2           │
│    bias_scan.py   ──► LLM structured JSON scan      │
│    social_publish ──► Meta Graph + Twitter v2       │
│    scheduler.py   ──► APScheduler (every 60s)       │
│    analytics_fetcher ► Meta Insights + Twitter v2   │
│    music_match.py ──► Freesound + Jamendo           │
│    r2_storage.py  ──► Cloudflare R2 (boto3/S3)      │
│    brand_kit.py   ──► Prompt enrichment             │
│                                                     │
│  DB / Auth: Supabase (PostgreSQL + GoTrue JWT)      │
└─────────────────────────────────────────────────────┘
```

### Request Lifecycle

1. Next.js sends `Authorization: Bearer <supabase_jwt>` on every request.
2. `get_current_user()` in `dependencies.py` decodes and validates the JWT using `SUPABASE_JWT_SECRET`.
3. The router handler runs business logic, calling services as needed.
4. All DB reads/writes use the `supabase-py` admin client (service role key).
5. All responses return `{ "success": true, "data": {...} }` or `{ "success": false, "error": "..." }`.

---

## Folder Structure

```
socialMediaBackend/
├── app/
│   ├── main.py                  FastAPI app, CORS, router registration, lifespan
│   ├── config.py                Pydantic BaseSettings — all env vars
│   ├── dependencies.py          get_current_user() JWT dependency
│   │
│   ├── routers/
│   │   ├── auth.py              POST /auth/google-callback
│   │   ├── vibe.py              POST /vibe/check, POST /vibe/generate, GET /vibe/pack/{id}
│   │   ├── scan.py              POST /scan/vibe
│   │   ├── asset.py             PATCH /asset/{id}, POST /asset/regenerate
│   │   ├── publish.py           POST /publish/now, POST /publish/schedule, GET /publish/calendar
│   │   ├── analytics.py         GET /analytics/vibe-report
│   │   └── collab.py            POST /collab/invite, GET /collab/project/{id}
│   │
│   ├── services/
│   │   ├── supabase_client.py   Supabase client singleton
│   │   ├── text_gen.py          Groq + OpenAI text generation
│   │   ├── image_gen.py         Replicate FLUX image generation + R2 upload
│   │   ├── bias_scan.py         LLM-based DEI + authenticity scanner
│   │   ├── music_match.py       Freesound + Jamendo music matching
│   │   ├── social_publish.py    Instagram / Twitter / LinkedIn publish
│   │   ├── scheduler.py         APScheduler background job
│   │   ├── analytics_fetcher.py Meta Insights + Twitter v2 analytics
│   │   ├── r2_storage.py        Cloudflare R2 upload via boto3
│   │   └── brand_kit.py         Brand kit → prompt injection
│   │
│   ├── models/
│   │   ├── user.py              UserProfile, UserCreate, AuthResponse
│   │   ├── project.py           Project, ProjectCreate, BrandKit
│   │   ├── content_pack.py      ContentPack, GeneratedAsset, AssetType, VibeCheckInput
│   │   ├── scan.py              VibeScan, ScanResult, InclusionFlag
│   │   ├── publish.py           ScheduledPost, PublishRequest, PostStatus
│   │   ├── analytics.py         Analytics, VibeReport, BurnoutScore
│   │   └── collab.py            Collaborator, CollabInvite, CollabRole
│   │
│   └── utils/
│       ├── prompt_builder.py    All LLM prompt engineering functions
│       ├── best_time.py         Best posting time algorithm per platform
│       └── burnout_calculator.py Burnout score formula
│
├── requirements.txt
├── .env.example                 All required env var names
├── Dockerfile                   Multi-stage production build
├── railway.toml                 Railway deployment config
└── README.md
```

---

## API Reference

All routes are prefixed with `/api/v1`. Full interactive docs available at `/docs` (Swagger UI) after startup.

### Authentication

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/auth/google-callback` | ❌ Public | Exchange Google OAuth tokens for Supabase session |

**Request body:**
```json
{
  "access_token": "google_oauth_access_token",
  "id_token": "google_oidc_id_token"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "supabase_jwt",
    "refresh_token": "supabase_refresh_token",
    "user": { "id": "uuid", "email": "user@example.com" },
    "expires_in": 3600
  }
}
```

---

### Vibe

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/vibe/check` | ✅ Bearer | Analyse topic vibe, return score + creative brief |
| `POST` | `/api/v1/vibe/generate` | ✅ Bearer | Generate full content pack (images, captions, quotes) |
| `GET` | `/api/v1/vibe/pack/{pack_id}` | ✅ Bearer | Fetch a generated content pack with all assets |

**POST /vibe/check — Request:**
```json
{
  "topic": "sustainable fashion tips for Gen Z",
  "platform": "instagram",
  "mood": "educational",
  "target_audience": "eco-conscious millennials"
}
```

**POST /vibe/generate — Request:**
```json
{
  "project_id": "uuid",
  "vibe_check_input": {
    "topic": "sustainable fashion tips",
    "platform": "instagram",
    "mood": "educational"
  },
  "asset_types": ["image", "caption", "quote"],
  "quantity_per_type": 3
}
```

---

### Scan

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/scan/vibe` | ✅ Bearer | Run LLM bias + inclusion scan on content text |

**Request:**
```json
{
  "text": "Our products are perfect for the modern girl boss!",
  "platform": "instagram",
  "asset_id": "uuid-optional"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "scan_id": "uuid",
    "result": {
      "authenticity_score": 62.5,
      "overall_safe": false,
      "flags": [
        {
          "flag_type": "gender_bias",
          "severity": "medium",
          "excerpt": "girl boss",
          "suggestion": "Consider 'ambitious entrepreneur' or 'modern founder' to be more inclusive."
        }
      ],
      "platform_fit": [
        { "platform": "instagram", "score": 70.0, "rationale": "..." }
      ],
      "summary": "Content has mild gender-coded language..."
    }
  }
}
```

---

### Assets

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `PATCH` | `/api/v1/asset/{id}` | ✅ Bearer | Edit asset content or metadata inline |
| `POST` | `/api/v1/asset/regenerate` | ✅ Bearer | Regenerate asset with new tone, style, or personal touch |

**POST /asset/regenerate — Request:**
```json
{
  "asset_id": "uuid",
  "tone_override": "playful",
  "personal_touch": "I always use 'bestie' and end posts with a food pun",
  "style_adjustments": { "aspect_ratio": "9:16" }
}
```

---

### Publish

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/publish/now` | ✅ Bearer | Immediately publish to selected platforms |
| `POST` | `/api/v1/publish/schedule` | ✅ Bearer | Schedule post for a future datetime |
| `GET` | `/api/v1/publish/calendar` | ✅ Bearer | Get all scheduled posts in calendar view |

**POST /publish/schedule — Request:**
```json
{
  "asset_id": "uuid",
  "platforms": ["instagram", "twitter"],
  "scheduled_at": "2026-03-01T10:00:00Z",
  "caption_override": "Drop everything! 👇",
  "hashtags": ["vibestudio", "contentcreator"],
  "use_best_time": false
}
```

> 💡 Set `use_best_time: true` to let the API override `scheduled_at` with the AI-computed optimal window for the first platform.

---

### Analytics

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/v1/analytics/vibe-report` | ✅ Bearer | Full vibe report with insights, burnout score, best times |

**Query params:** `?platform=instagram&days=7`

**Response includes:**
- Per-platform engagement summaries
- AI-generated insights narrative (3 paragraphs)
- Burnout score (0–100) with risk level and recommendation
- Best time recommendations per platform

---

### Collaboration

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `POST` | `/api/v1/collab/invite` | ✅ Bearer | Invite collaborator to a project by email |
| `GET` | `/api/v1/collab/project/{id}` | ✅ Bearer | Get project with full collaborator list |

---

## Setup — Local Development

### Prerequisites

- Python 3.11+
- A Supabase project (free tier works)
- API keys for: Groq, Replicate, Cloudflare R2

### 1. Clone and create virtual environment

```bash
git clone https://github.com/your-org/vibe-studio-api.git
cd vibe-studio-api

python -m venv venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
# Open .env and fill in all required values
```

See [Environment Variables](#environment-variables) for a full description of each key.

### 4. Run the development server

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at:
- **Swagger UI (interactive docs):** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health check:** http://localhost:8000/health
- **OpenAPI JSON:** http://localhost:8000/openapi.json

> On startup you will see:
> ```
> ✓ Supabase client initialised.
> ✓ APScheduler started.
> 🎵 Vibe Studio API ready.
> ```

---

## Environment Variables

Copy `.env.example` to `.env` and populate every value. **Never commit `.env` to version control.**

| Variable | Required | Description |
|---|---|---|
| `SUPABASE_URL` | ✅ | Your Supabase project URL |
| `SUPABASE_SERVICE_KEY` | ✅ | Supabase service role key (admin access) |
| `SUPABASE_JWT_SECRET` | ✅ | JWT secret from Supabase → Settings → API |
| `GROQ_API_KEY` | ✅ | Groq API key (primary LLM) |
| `OPENAI_API_KEY` | ✅ | OpenAI API key (fallback LLM) |
| `USE_GROQ` | ✅ | `true` = use Groq, `false` = use OpenAI |
| `REPLICATE_API_KEY` | ✅ | Replicate API token for image generation |
| `CLOUDFLARE_R2_BUCKET` | ✅ | R2 bucket name |
| `CLOUDFLARE_R2_ACCESS_KEY` | ✅ | R2 access key ID |
| `CLOUDFLARE_R2_SECRET_KEY` | ✅ | R2 secret access key |
| `CLOUDFLARE_R2_ENDPOINT` | ✅ | R2 endpoint URL (account-specific) |
| `META_APP_ID` | ✅ | Meta Developer App ID |
| `META_APP_SECRET` | ✅ | Meta App Secret |
| `TWITTER_API_KEY` | ✅ | Twitter/X Developer API key |
| `TWITTER_API_SECRET` | ✅ | Twitter/X API secret |
| `FREESOUND_API_KEY` | ✅ | Freesound API key for music matching |
| `FRONTEND_URL` | ✅ | Next.js frontend URL (CORS allow-origin) |
| `DEBUG` | ❌ | `false` in production, `true` for verbose logs |

---

## Running with Docker

### Build the image

```bash
docker build -t vibe-studio-api .
```

### Run locally

```bash
docker run -p 8000:8000 \
  --env-file .env \
  vibe-studio-api
```

Access at: http://localhost:8000/docs

### Docker Compose (with local Postgres, optional)

If you want to run fully offline without Supabase cloud, you can add a `docker-compose.yml`:

```yaml
version: "3.9"
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: vibe_studio
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

---

## Deploying to Railway

### 1. Push your repository to GitHub

```bash
git init
git add .
git commit -m "feat: initial Vibe Studio API scaffold"
git remote add origin https://github.com/your-org/vibe-studio-api.git
git push -u origin main
```

### 2. Create a Railway project

1. Go to [railway.app](https://railway.app) and create a new project.
2. Select **Deploy from GitHub repo** → select your repo.
3. Railway auto-detects the `Dockerfile` from `railway.toml`.

### 3. Set environment variables in Railway

Navigate to your service → **Variables** tab and add all keys from `.env.example`.

Railway injects a `PORT` variable automatically — the `CMD` in `Dockerfile` reads `${PORT:-8000}`.

### 4. Deploy

Railway will build the Docker image and deploy. Your API will be live at:
```
https://your-service-name.up.railway.app/docs
```

### 5. Health check

Railway uses `GET /health` (configured in `railway.toml`) to verify the service is up before routing traffic.

---

## Supabase Schema

Create the following tables in your Supabase SQL editor. Enable RLS as needed for your production security model.

```sql
-- Projects
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    brand_kit JSONB,
    platforms TEXT[] DEFAULT ARRAY['instagram'],
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Content Packs
CREATE TABLE content_packs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    owner_id UUID NOT NULL REFERENCES auth.users(id),
    vibe_score FLOAT NOT NULL DEFAULT 0,
    brief TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Generated Assets
CREATE TABLE generated_assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pack_id UUID REFERENCES content_packs(id) ON DELETE CASCADE,
    owner_id UUID NOT NULL REFERENCES auth.users(id),
    asset_type TEXT NOT NULL,
    content TEXT NOT NULL,
    platform TEXT NOT NULL DEFAULT 'instagram',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Scheduled Posts
CREATE TABLE scheduled_posts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id),
    asset_id UUID REFERENCES generated_assets(id),
    platforms TEXT[] NOT NULL,
    caption TEXT,
    hashtags TEXT[] DEFAULT '{}',
    scheduled_at TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    publish_result JSONB,
    platform_credentials JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Index for scheduler query (runs every 60s)
CREATE INDEX idx_scheduled_posts_due ON scheduled_posts (scheduled_at, status)
    WHERE status = 'pending';

-- Vibe Scans
CREATE TABLE vibe_scans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id),
    asset_id UUID REFERENCES generated_assets(id),
    input_text TEXT NOT NULL,
    result JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Analytics
CREATE TABLE analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id),
    post_id UUID REFERENCES scheduled_posts(id),
    platform TEXT NOT NULL,
    metrics JSONB NOT NULL DEFAULT '{}',
    fetched_at TIMESTAMPTZ DEFAULT now()
);

-- Collaborators
CREATE TABLE collaborators (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID REFERENCES auth.users(id),
    email TEXT NOT NULL,
    full_name TEXT,
    avatar_url TEXT,
    role TEXT NOT NULL DEFAULT 'viewer',
    status TEXT NOT NULL DEFAULT 'pending',
    invited_by UUID REFERENCES auth.users(id),
    message TEXT,
    invited_at TIMESTAMPTZ DEFAULT now(),
    accepted_at TIMESTAMPTZ,
    UNIQUE (project_id, email)
);

-- User Platform Connections (stores OAuth tokens per platform per user)
CREATE TABLE user_platform_connections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    platform TEXT NOT NULL,
    credentials JSONB NOT NULL DEFAULT '{}',
    connected_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (user_id, platform)
);
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Web Framework** | FastAPI 0.111 | Async HTTP API with OpenAPI docs |
| **Language** | Python 3.11+ | Modern Python with `from __future__ import annotations` |
| **Validation** | Pydantic v2 | Request/response models, settings |
| **Database + Auth** | Supabase | PostgreSQL + GoTrue JWT auth |
| **LLM (Primary)** | Groq LLaMA-3 70B | Fast, free-tier text generation |
| **LLM (Fallback)** | OpenAI GPT-4o-mini | High-quality fallback |
| **Image Gen** | Replicate FLUX Schnell | Fast, high-quality image generation |
| **File Storage** | Cloudflare R2 (via boto3) | S3-compatible, cheap egress |
| **Scheduling** | APScheduler 3.10 | In-process async job scheduler |
| **HTTP Client** | httpx | Async external API calls |
| **Social APIs** | Meta Graph v20, Twitter v2, LinkedIn UGC | Publishing |
| **Music** | Freesound API, Jamendo API | Music matching |
| **Deployment** | Railway + Docker | One-click cloud deploy |

---

## Key Design Decisions

### ✅ Groq as primary LLM with OpenAI fallback
Groq's LLaMA-3 70B offers near-GPT-4 quality at no cost on free tier and with ~10× faster inference. The `USE_GROQ` env flag makes swapping seamless — no code changes needed.

### ✅ Replicate polling architecture
Image generation is asynchronous by nature. `image_gen.py` starts a prediction, polls every 2s (up to 2 min), downloads the result, and uploads to R2 before returning a URL — this is all transparent to the caller.

### ✅ Idempotent scheduler job
`scheduler.py` marks posts as `publishing` before dispatching to prevent double-execution when the job overlaps job intervals. Posts are only marked `published`/`failed` after the dispatch completes.

### ✅ Structured JSON from LLM scans
`bias_scan.py` enforces a strict JSON schema in the system prompt and handles parse failures gracefully, returning a neutral fallback `ScanResult` rather than a 500 error.

### ✅ Brand kit → prompt injection at generation time
Brand colors, voice, and logo context are injected into both image prompts (as style tokens) and text prompts (as system context) by `brand_kit.py`, ensuring every generated asset stays on-brand without manual tuning.

### ✅ Consistent API response envelope
Every endpoint returns `{ "success": bool, "data": {...} }` or `{ "success": false, "error": "..." }` — making frontend error handling trivial.

### ✅ Multi-stage Docker build
The builder stage installs all dependencies in an isolated prefix; the runtime stage is a clean, minimal Python image with a non-root user — reducing image size and attack surface for Railway production.

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Make changes, run linting: `ruff check app/` and `black app/`
4. Open a pull request

---

## License

MIT © Vibe Studio
# AMD_Slingshot_Backend

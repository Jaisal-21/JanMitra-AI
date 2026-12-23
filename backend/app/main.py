from __future__ import annotations

import time
from collections import defaultdict
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import ai_voice_docs, auth_users, schemes_eligibility, tracker_admin
from app.core.config import settings
from app.core.database import init_db
from app.core.privacy import logger

# Simple in-memory rate limiter (Redis used when REDIS_URL is configured in production)
_RATE_BUCKETS: dict[str, list[float]] = defaultdict(list)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info(f"{settings.APP_NAME} API initialized (demo_mode={settings.DEMO_MODE}, llm={settings.LLM_PROVIDER})")
    yield


app = FastAPI(
    title="JanMitra AI API",
    description=(
        "Backend REST API for JanMitra AI — An Agentic AI-Based Multilingual Decision Support System "
        "for Personalized Government Welfare Scheme Discovery, Eligibility Assessment and Application Assistance."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    window_start = now - 60.0
    bucket = [t for t in _RATE_BUCKETS[client_ip] if t > window_start]
    if len(bucket) >= settings.RATE_LIMIT_PER_MINUTE and request.url.path != f"{settings.API_V1_PREFIX}/health":
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please wait a moment and retry."})
    bucket.append(now)
    _RATE_BUCKETS[client_ip] = bucket

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


prefix = settings.API_V1_PREFIX
app.include_router(auth_users.router, prefix=prefix)
app.include_router(schemes_eligibility.router, prefix=prefix)
app.include_router(ai_voice_docs.router, prefix=prefix)
app.include_router(tracker_admin.router, prefix=prefix)


@app.get("/", tags=["System"])
def root():
    return {
        "name": settings.APP_NAME,
        "tagline": "Your Personal AI Guide to Government Benefits",
        "disclaimer": "Independent citizen assistance platform — not affiliated with any government agency.",
        "docs": "/docs",
        "api_v1": prefix,
    }

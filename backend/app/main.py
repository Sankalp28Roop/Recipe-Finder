"""
main.py
=======
RuSank Labs — FastAPI Application Factory
------------------------------------------
Responsibilities
  1. Lifespan context manager → ``init_db()`` on startup, ``close_db()``
     on shutdown.
  2. CORS middleware — strict allow-list covering the two specified
     local dev origins (ports 8080 and 8000) plus the uvicorn server itself.
  3. Mount the aggregated ``api_router`` (all domain sub-routers under /api).
  4. Health-check endpoint at ``GET /api/health``.
  5. Static file serving for the ``/frontend`` directory.
  6. SPA wildcard catch-all — intercepts browser hard-refreshes on any
     client-side route and serves ``index.html`` so Alpine.js / the
     client router can re-hydrate.  FastAPI matches ``/api/*`` routes
     before this catch-all, so API calls are never swallowed.

Routing priority (FastAPI matches top-to-bottom)
  /api/docs          → Swagger UI (built-in)
  /api/openapi.json  → OpenAPI schema (built-in)
  /api/health        → health check (defined below)
  /api/**            → domain routers (api_router)
  /static/**         → static file mount
  /{full_path:path}  → SPA catch-all (index.html)
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from app.database import close_db, init_db
from app.routers.main import api_router

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Directory paths
# ---------------------------------------------------------------------------

# Resolves to <project_root>/frontend/ regardless of cwd when uvicorn starts.
_APP_DIR: Path = Path(__file__).resolve().parent          # /backend/app/
_FRONTEND_DIR: Path = _APP_DIR.parent.parent / "frontend"  # /frontend/


# ---------------------------------------------------------------------------
# Lifespan — database initialisation + graceful teardown
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager.

    Startup
      * Runs ``init_db()``: creates tables (idempotent), seeds admin account.
    Shutdown
      * Runs ``close_db()``: drains the async engine connection pool cleanly.
    """
    logger.info("RuSank Labs backend starting up …")
    await init_db()
    logger.info("Startup complete. Serving at http://0.0.0.0:8000")
    yield
    logger.info("RuSank Labs backend shutting down …")
    await close_db()
    logger.info("Shutdown complete.")


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title="RuSank Labs — Intelligent Recipe & Pantry API",
    description=(
        "Local-first recipe discovery, pantry management, fractional "
        "ingredient matching, and AI-assisted cooking powered by Ollama."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)


# ---------------------------------------------------------------------------
# CORS middleware
# ---------------------------------------------------------------------------
#
# Strict allow-list — only the two specified local development origins are
# permitted.  Add entries here if the frontend dev server port changes.
#
# allow_credentials=True is required for the Authorization: Bearer header
# to be forwarded across origins in preflight (OPTIONS) requests.

_CORS_ORIGINS: list[str] = [
    # Primary frontend dev server (Vite / custom local server)
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    # Uvicorn / FastAPI self-origin (allows same-port fetch calls)
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_origin_regex=r"^http://(?:localhost|127\.0\.0\.1|[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}):8080$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["X-Request-ID"],
    max_age=600,  # cache preflight responses for 10 minutes
)


# ---------------------------------------------------------------------------
# API routers
# ---------------------------------------------------------------------------

app.include_router(api_router)
# Effective routes after mounting:
#   /api/auth/*      — authentication
#   /api/search/*    — fractional ingredient search
#   /api/recipes/*   — recipe CRUD
#   /api/ai/*        — Ollama AI proxy


# ---------------------------------------------------------------------------
# Health-check
# ---------------------------------------------------------------------------

@app.get("/api/health", tags=["System"], include_in_schema=True)
async def health_check() -> JSONResponse:
    """
    Lightweight liveness probe — no database query, no dependencies.
    Returns instantly so load balancers and shell scripts can confirm
    the process is alive.
    """
    return JSONResponse(
        content={
            "status": "ok",
            "brand": "RuSank Labs",
            "version": "1.0.0",
            "docs": "/api/docs",
        }
    )


# ---------------------------------------------------------------------------
# Static file serving + SPA catch-all fallback
# ---------------------------------------------------------------------------

if _FRONTEND_DIR.exists():
    # Serve /frontend/** under the /static prefix.
    # CSS, JS, and asset files are reached at /static/css/styles.css etc.
    app.mount(
        "/static",
        StaticFiles(directory=str(_FRONTEND_DIR)),
        name="static",
    )
    logger.info("Static files mounted from: %s", _FRONTEND_DIR)
else:
    logger.warning(
        "Frontend directory not found at %s — static serving disabled.",
        _FRONTEND_DIR,
    )


@app.get("/{full_path:path}", include_in_schema=False)
async def spa_fallback(request: Request, full_path: str) -> Response:
    """
    SPA wildcard catch-all.

    When a user hard-refreshes a client-side route such as ``/recipes/42``
    or ``/dashboard``, the browser sends a GET request for that path.
    FastAPI has already matched all ``/api/*`` routes above; this handler
    intercepts everything else and returns ``index.html`` so the Alpine.js
    client router can initialise and re-render the correct view.

    Returns ``404 JSON`` only when ``index.html`` itself is absent (i.e.
    the frontend has not been built yet).
    """
    index_path = _FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))

    return JSONResponse(
        content={
            "error": "Frontend not found.",
            "hint": (
                "Run the frontend dev server or place index.html at "
                f"{_FRONTEND_DIR}"
            ),
        },
        status_code=404,
    )

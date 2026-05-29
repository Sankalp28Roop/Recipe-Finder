"""
routers/main.py  (router aggregator)
=====================================
RuSank Labs — API Router Aggregator
--------------------------------------
This module is the single import point for the complete API surface.
It assembles one master ``api_router`` under the ``/api`` prefix from
all four domain sub-routers.

``app/main.py`` mounts this aggregated router on the FastAPI application,
keeping the application factory free of domain-level routing logic.

Sub-router prefix map (after mounting at /api)
----------------------------------------------
  /api/auth/*          — authentication (auth.py)
  /api/recipes/*       — recipe CRUD   (recipes.py)
  /api/search/*        — ingredient search engine (search.py)
  /api/ai/*            — local AI / Ollama proxy (ai_agent.py)
"""

from __future__ import annotations

from fastapi import APIRouter

from app.routers.auth import router as auth_router
from app.routers.recipes import router as recipe_router
from app.routers.search import router as search_router
from app.routers.ai_agent import router as ai_router
from app.routers.bookmarks import router as bookmarks_router

__all__ = ["api_router"]

# ---------------------------------------------------------------------------
# Master API router — mounted at /api in app/main.py
# ---------------------------------------------------------------------------

api_router = APIRouter(prefix="/api")

api_router.include_router(auth_router)     # → /api/auth/*
api_router.include_router(search_router)   # → /api/search/*
api_router.include_router(recipe_router)   # → /api/recipes/*
api_router.include_router(bookmarks_router) # → /api/bookmarks/*
api_router.include_router(ai_router)       # → /api/ai/*

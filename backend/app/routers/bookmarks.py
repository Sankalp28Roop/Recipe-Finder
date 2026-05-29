"""
routers/bookmarks.py
====================
RuSank Labs — Bookmark CRUD Router
----------------------------------
Endpoints
  GET    /api/bookmarks/             — get all bookmarked recipes for current user
  POST   /api/bookmarks/{recipe_id}  — save a bookmark
  DELETE /api/bookmarks/{recipe_id}  — remove a bookmark
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Bookmark, Recipe, User
from app.routers.auth import get_current_user
# Import the response schema from recipes to return full recipe objects
from app.routers.recipes import RecipeListItem

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])

@router.get("/", response_model=list[RecipeListItem])
async def get_bookmarks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Fetch all bookmarked recipes for the current user."""
    # We fetch the bookmarks, joining the recipe and its ingredients
    stmt = (
        select(Bookmark)
        .where(Bookmark.user_id == current_user.id)
        .options(
            selectinload(Bookmark.recipe).selectinload(Recipe.ingredients)
        )
        .order_by(Bookmark.created_at.desc())
    )
    result = await db.execute(stmt)
    bookmarks = result.scalars().all()
    
    # Return just the recipes for ease of use in the frontend
    recipes = [b.recipe for b in bookmarks]
    
    # Map to RecipeListItem by adding ingredient_count manually (as in recipes router)
    response_data = []
    for r in recipes:
        # Create a dict from the ORM model
        r_dict = {
            "id": r.id,
            "title": r.title,
            "cooking_time": r.cooking_time,
            "servings": r.servings,
            "difficulty": r.difficulty,
            "category_badges": r.category_badges,
            "image_url": r.image_url,
            "ingredient_count": len(r.ingredients)
        }
        response_data.append(r_dict)
        
    return response_data

@router.post("/{recipe_id}", status_code=status.HTTP_201_CREATED)
async def add_bookmark(
    recipe_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Save a recipe to user's bookmarks."""
    # Check if recipe exists
    recipe = await db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    # Check if already bookmarked
    stmt = select(Bookmark).where(
        Bookmark.user_id == current_user.id,
        Bookmark.recipe_id == recipe_id
    )
    existing = await db.scalar(stmt)
    
    if existing:
        return {"status": "already_bookmarked"}
        
    # Add bookmark
    new_bookmark = Bookmark(user_id=current_user.id, recipe_id=recipe_id)
    db.add(new_bookmark)
    await db.commit()
    
    return {"status": "success", "message": "Bookmark added"}

@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def remove_bookmark(
    recipe_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a recipe from user's bookmarks."""
    stmt = select(Bookmark).where(
        Bookmark.user_id == current_user.id,
        Bookmark.recipe_id == recipe_id
    )
    existing = await db.scalar(stmt)
    
    if not existing:
        raise HTTPException(status_code=404, detail="Bookmark not found")
        
    await db.delete(existing)
    await db.commit()

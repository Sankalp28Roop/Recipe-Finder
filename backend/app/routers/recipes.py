"""
routers/recipes.py
==================
RuSank Labs — Recipe CRUD Router
----------------------------------
Endpoints
  GET    /api/recipes/           — paginated list of all recipes
  GET    /api/recipes/{id}       — single recipe with full ingredient list
  POST   /api/recipes/           — submit a new recipe (auth required)
  PATCH  /api/recipes/{id}       — partial update (owner or admin)
  DELETE /api/recipes/{id}       — remove a recipe (owner or admin)

Design notes
  * ``selectinload`` is used for all recipe fetches that need ingredient
    data, keeping SQL to exactly two queries regardless of result set size.
  * Recipe creation is atomic — Recipe + Ingredient rows are flushed in the
    same transaction; ``get_db()`` commits on clean exit or rolls back on any
    exception.
  * PATCH uses model_dump(exclude_unset=True) so only explicitly provided
    fields are written; omitting a field leaves the existing value untouched.
  * Only the recipe submitter or an admin can mutate / delete a recipe.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Ingredient, Recipe, RecipeDifficulty, User, UserRole
from app.routers.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recipes", tags=["Recipes"])


# ===========================================================================
# Pydantic schemas
# ===========================================================================

class IngredientCreate(BaseModel):
    """A single ingredient line submitted with a new recipe."""

    quantity: float = Field(..., gt=0, description="Positive numeric amount.")
    unit: str = Field(..., min_length=1, max_length=64, examples=["cups", "g"])
    item_name: str = Field(
        ..., min_length=1, max_length=255, examples=["all-purpose flour"]
    )

    @field_validator("item_name", "unit", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip()


class RecipeCreate(BaseModel):
    """Request body for POST /recipes/."""

    title: str = Field(
        ..., min_length=2, max_length=255, examples=["Spaghetti Carbonara"]
    )
    cooking_time: int = Field(
        ..., gt=0, description="Total cooking time in minutes.", examples=[30]
    )
    servings: int = Field(..., gt=0, examples=[4])
    difficulty: RecipeDifficulty = RecipeDifficulty.MEDIUM
    category_badges: list[str] = Field(
        default_factory=list,
        examples=[["Italian", "Pasta"]],
    )
    image_url: str | None = Field(default=None, max_length=2048)
    instructions_json: list[str] = Field(
        ...,
        min_length=1,
        description="Ordered list of cooking step strings.",
        examples=[["Boil water.", "Cook pasta al dente.", "Mix with sauce."]],
    )
    ingredients: list[IngredientCreate] = Field(
        ..., min_length=1, description="Must include at least one ingredient."
    )
    calories: int = Field(default=0, ge=0)
    protein: float = Field(default=0.0, ge=0.0)
    carbs: float = Field(default=0.0, ge=0.0)
    fat: float = Field(default=0.0, ge=0.0)
    cost_per_serving: float = Field(default=0.0, ge=0.0)

    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, v: str) -> str:
        return v.strip()

    @field_validator("instructions_json", mode="before")
    @classmethod
    def validate_steps(cls, v: list[str]) -> list[str]:
        steps = [s.strip() for s in v if s.strip()]
        if not steps:
            raise ValueError("instructions_json must contain at least one step.")
        return steps


class RecipePatch(BaseModel):
    """Request body for PATCH /recipes/{id} — all fields optional."""

    title: str | None = Field(default=None, min_length=2, max_length=255)
    cooking_time: int | None = Field(default=None, gt=0)
    servings: int | None = Field(default=None, gt=0)
    difficulty: RecipeDifficulty | None = None
    category_badges: list[str] | None = None
    image_url: str | None = None
    instructions_json: list[str] | None = None
    calories: int | None = Field(default=None, ge=0)
    protein: float | None = Field(default=None, ge=0.0)
    carbs: float | None = Field(default=None, ge=0.0)
    fat: float | None = Field(default=None, ge=0.0)
    cost_per_serving: float | None = Field(default=None, ge=0.0)


class IngredientOut(BaseModel):
    """Serialised ingredient row for API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    quantity: float
    unit: str
    item_name: str


class RecipeOut(BaseModel):
    """Full recipe representation returned by read endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    cooking_time: int
    servings: int
    difficulty: RecipeDifficulty
    category_badges: list[str]
    image_url: str | None
    instructions_json: list[str]
    submitted_by: int | None
    ingredients: list[IngredientOut]
    calories: int
    protein: float
    carbs: float
    fat: float
    cost_per_serving: float


class RecipeListItem(BaseModel):
    """Lightweight recipe card used in the paginated list response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    cooking_time: int
    servings: int
    difficulty: RecipeDifficulty
    category_badges: list[str]
    image_url: str | None
    ingredient_count: int
    calories: int
    protein: float
    carbs: float
    fat: float
    cost_per_serving: float


class RecipeListResponse(BaseModel):
    """Paginated envelope for GET /recipes/."""

    total: int
    page: int
    page_size: int
    results: list[RecipeListItem]


# ===========================================================================
# Helpers
# ===========================================================================

async def _get_recipe_or_404(
    recipe_id: int,
    db: AsyncSession,
    load_ingredients: bool = False,
) -> Recipe:
    """Fetch a recipe by PK or raise 404."""
    stmt = select(Recipe).where(Recipe.id == recipe_id)
    if load_ingredients:
        stmt = stmt.options(selectinload(Recipe.ingredients))
    recipe = await db.scalar(stmt)
    if recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recipe {recipe_id} not found.",
        )
    return recipe


def _assert_owner_or_admin(recipe: Recipe, current_user: User) -> None:
    """Raise 403 unless the caller owns the recipe or holds admin role."""
    is_owner = recipe.submitted_by == current_user.id
    is_admin = current_user.role == UserRole.ADMIN
    if not (is_owner or is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the recipe owner or an administrator can modify this recipe.",
        )


# ===========================================================================
# Endpoints
# ===========================================================================

@router.get(
    "/",
    response_model=RecipeListResponse,
    summary="Paginated list of all recipes.",
)
async def list_recipes(
    db: AsyncSession = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    difficulty: RecipeDifficulty | None = Query(default=None),
    category: str | None = Query(default=None),
) -> RecipeListResponse:
    """
    Returns a paginated list of recipe cards.  Each card includes a
    pre-computed ``ingredient_count`` so the frontend can display it
    without a detail fetch.

    **Optional filters**
    - ``difficulty`` — filter by easy / medium / hard.
    - ``category`` — filter by category badge (e.g. Breakfast, Lunch).
    """
    # Count query (respects optional difficulty filter)
    count_stmt = select(func.count(Recipe.id))
    list_stmt = (
        select(Recipe)
        .options(selectinload(Recipe.ingredients))
        .order_by(Recipe.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    from sqlalchemy import cast, String

    if difficulty is not None:
        count_stmt = count_stmt.where(Recipe.difficulty == difficulty)
        list_stmt = list_stmt.where(Recipe.difficulty == difficulty)

    if category is not None:
        # Since SQLite stores JSON as string, we can use an ilike query for simplicity
        # This matches ["Breakfast", ...] or [..., "Breakfast"] ignoring case
        count_stmt = count_stmt.where(cast(Recipe.category_badges, String).ilike(f'%"{category}"%'))
        list_stmt = list_stmt.where(cast(Recipe.category_badges, String).ilike(f'%"{category}"%'))

    total: int = await db.scalar(count_stmt) or 0
    result = await db.execute(list_stmt)
    recipes = list(result.scalars().all())

    items = [
        RecipeListItem(
            id=r.id,
            title=r.title,
            cooking_time=r.cooking_time,
            servings=r.servings,
            difficulty=r.difficulty,
            category_badges=r.category_badges or [],
            image_url=r.image_url,
            ingredient_count=len(r.ingredients),
            calories=r.calories,
            protein=r.protein,
            carbs=r.carbs,
            fat=r.fat,
            cost_per_serving=r.cost_per_serving,
        )
        for r in recipes
    ]

    return RecipeListResponse(
        total=total,
        page=page,
        page_size=page_size,
        results=items,
    )


@router.get(
    "/{recipe_id}",
    response_model=RecipeOut,
    summary="Retrieve a single recipe with its full ingredient list.",
)
async def get_recipe(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
) -> RecipeOut:
    """
    Returns the complete recipe card including ordered instructions and
    all ingredient rows.  Raises ``404`` when the ID does not exist.
    """
    recipe = await _get_recipe_or_404(recipe_id, db, load_ingredients=True)
    return RecipeOut.model_validate(recipe)


@router.post(
    "/",
    response_model=RecipeOut,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new recipe to the platform.",
)
async def create_recipe(
    body: RecipeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecipeOut:
    """
    **Authentication required.**

    Atomically creates a ``Recipe`` row and all associated ``Ingredient``
    rows in a single database transaction.  Rolls back cleanly on any error.

    The ``submitted_by`` field is set automatically from the Bearer token —
    callers cannot override it.
    """
    recipe = Recipe(
        title=body.title,
        cooking_time=body.cooking_time,
        servings=body.servings,
        difficulty=body.difficulty,
        category_badges=body.category_badges,
        image_url=body.image_url,
        instructions_json=body.instructions_json,
        submitted_by=current_user.id,
        calories=body.calories,
        protein=body.protein,
        carbs=body.carbs,
        fat=body.fat,
        cost_per_serving=body.cost_per_serving,
    )
    db.add(recipe)
    await db.flush()  # obtain recipe.id before inserting ingredients

    for ing_data in body.ingredients:
        ingredient = Ingredient(
            recipe_id=recipe.id,
            quantity=ing_data.quantity,
            unit=ing_data.unit,
            item_name=ing_data.item_name,
        )
        db.add(ingredient)

    await db.flush()  # materialise all ingredient rows in the session

    # Eagerly reload with ingredients so the response model can serialize
    await db.refresh(recipe, ["ingredients"])

    logger.info(
        "Recipe created: id=%s title=%r by user_id=%s",
        recipe.id,
        recipe.title,
        current_user.id,
    )
    return RecipeOut.model_validate(recipe)


@router.patch(
    "/{recipe_id}",
    response_model=RecipeOut,
    summary="Partially update a recipe (owner or admin only).",
)
async def patch_recipe(
    recipe_id: int,
    body: RecipePatch,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecipeOut:
    """
    **Authentication required — owner or admin only.**

    Only fields explicitly included in the request body are updated;
    omitting a field leaves the existing database value unchanged.
    """
    recipe = await _get_recipe_or_404(recipe_id, db, load_ingredients=True)
    _assert_owner_or_admin(recipe, current_user)

    updates = body.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(recipe, field, value)

    await db.flush()
    await db.refresh(recipe, ["ingredients"])

    logger.info(
        "Recipe patched: id=%s fields=%s by user_id=%s",
        recipe_id,
        list(updates.keys()),
        current_user.id,
    )
    return RecipeOut.model_validate(recipe)


@router.delete(
    "/{recipe_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a recipe (owner or admin only).",
)
async def delete_recipe(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """
    **Authentication required — owner or admin only.**

    Cascade-deletes all associated ``Ingredient`` rows (enforced by both
    the ORM relationship definition and the SQLite FK PRAGMA).
    Returns ``204 No Content`` on success.
    """
    recipe = await _get_recipe_or_404(recipe_id, db)
    _assert_owner_or_admin(recipe, current_user)

    await db.delete(recipe)
    logger.info(
        "Recipe deleted: id=%s by user_id=%s", recipe_id, current_user.id
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)

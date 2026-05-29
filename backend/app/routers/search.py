"""
routers/search.py
=================
RuSank Labs — Fractional Ingredient Match Engine
-------------------------------------------------
Endpoints
  POST  /api/search/   — accept a list of available ingredient tokens and
                         return recipes ranked by match completeness.

Algorithm
---------
For every recipe in the database:

  1. Load the recipe's normalised ingredient set  R  (item_name → lowercase).
  2. Compute the intersection  I = R ∩ U  where U is the user's token set.
  3. match_percentage  = |I| / |R| × 100   (0 when |R| = 0 → skip recipe)
  4. missing_ingredients = R ─ U  (what the user still needs to buy)

Sorting contract:
  • Primary   : match_percentage DESC   (100 % exact matches float to top)
  • Secondary : missing_count ASC       (fewest missing items before many)
  • Tertiary  : recipe.title ASC        (stable alphabetical tie-break)

Performance notes
  * ``selectinload`` loads ingredients in a single additional SELECT IN query,
    avoiding N+1 and Cartesian-product problems from joinedload.
  * Normalisation (strip + lower) happens once per token at request time.
  * No full-text index is required; the B-tree on ``item_name`` accelerates
    future WHERE-clause refinements in Phase 4.
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Ingredient, Recipe, RecipeDifficulty

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/search", tags=["Search"])


# ===========================================================================
# Pydantic schemas
# ===========================================================================

class IngredientSearchRequest(BaseModel):
    """
    POST body for the fractional match search.

    ``available_ingredients``
        A list of ingredient name tokens the user currently has in their
        pantry.  Each token is normalised (stripped, lowercased) before
        comparison so "Olive Oil" matches "olive oil".

    ``min_match_pct``
        Optional minimum match percentage filter (0–100).
        Set to ``0`` (default) to return all recipes regardless of coverage.
    """

    available_ingredients: list[str] = Field(
        ...,
        min_length=1,
        description="Ingredient name tokens the user has available.",
        examples=[["eggs", "milk", "flour", "butter"]],
    )
    min_match_pct: float = Field(
        default=0.0,
        ge=0.0,
        le=100.0,
        description="Filter: exclude recipes below this match percentage.",
    )

    @model_validator(mode="after")
    def deduplicate_and_validate(self) -> "IngredientSearchRequest":
        cleaned = [t.strip().lower() for t in self.available_ingredients if t.strip()]
        if not cleaned:
            raise ValueError(
                "available_ingredients must contain at least one non-blank token."
            )
        self.available_ingredients = cleaned
        return self


class IngredientDetail(BaseModel):
    """Serialised representation of a single ingredient row."""

    model_config = {"from_attributes": True}

    id: int
    item_name: str
    quantity: float
    unit: str


class RecipeMatchResult(BaseModel):
    """
    A single recipe entry in the search results list.

    ``match_percentage``
        0.0–100.0 indicating what fraction of the recipe's required
        ingredients the user already possesses.

    ``missing_ingredients``
        Sorted list of ingredient names the user still needs to source.
        Empty when match_percentage == 100.0.

    ``can_cook_now``
        Convenience boolean — True only when match_percentage == 100.0.
    """

    recipe_id: int
    title: str
    cooking_time: int
    servings: int
    difficulty: RecipeDifficulty
    category_badges: list[str]
    image_url: str | None
    total_ingredients: int
    matched_count: int
    missing_count: int
    match_percentage: float
    matched_ingredients: list[str]
    missing_ingredients: list[str]
    can_cook_now: bool
    all_ingredients: list[IngredientDetail]


class SearchResponse(BaseModel):
    """Top-level response envelope for the search endpoint."""

    query_tokens: list[str]
    min_match_pct_filter: float
    total_recipes_scanned: int
    total_results: int
    exact_match_count: int
    results: list[RecipeMatchResult]


# ===========================================================================
# Core fractional matching logic
# ===========================================================================

def _compute_match(
    recipe: Recipe,
    user_set: frozenset[str],
) -> RecipeMatchResult | None:
    """
    Compute the fractional match for a single *recipe* against *user_set*.

    Returns ``None`` when the recipe has no ingredients (unscored / draft)
    so it is silently excluded from search results.
    """
    if not recipe.ingredients:
        return None

    recipe_set: frozenset[str] = frozenset(
        ing.item_name.strip().lower() for ing in recipe.ingredients
    )
    total = len(recipe_set)

    matched: frozenset[str] = recipe_set & user_set
    missing: frozenset[str] = recipe_set - user_set

    match_pct = round(len(matched) / total * 100, 2)

    return RecipeMatchResult(
        recipe_id=recipe.id,
        title=recipe.title,
        cooking_time=recipe.cooking_time,
        servings=recipe.servings,
        difficulty=recipe.difficulty,
        category_badges=recipe.category_badges or [],
        image_url=recipe.image_url,
        total_ingredients=total,
        matched_count=len(matched),
        missing_count=len(missing),
        match_percentage=match_pct,
        matched_ingredients=sorted(matched),
        missing_ingredients=sorted(missing),
        can_cook_now=(match_pct == 100.0),
        all_ingredients=[
            IngredientDetail.model_validate(ing) for ing in recipe.ingredients
        ],
    )


# ===========================================================================
# Endpoint
# ===========================================================================

@router.post(
    "/",
    response_model=SearchResponse,
    summary="Fractional ingredient match search.",
)
async def search_recipes(
    body: IngredientSearchRequest,
    db: AsyncSession = Depends(get_db),
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> SearchResponse:
    """
    **Culinary Engine — Fractional Ingredient Matching**

    Submit a list of ingredients you have in your pantry and receive a
    ranked list of matching recipes.

    **Ranking rules (applied in order):**

    1. ``match_percentage`` descending — 100 % exact matches float to top.
    2. ``missing_count`` ascending — fewest shopping-list gaps come next.
    3. ``title`` ascending — stable alphabetical tie-breaker.

    **Query parameters**
    - ``limit`` — cap the result list (1–200, default 50).

    The ``min_match_pct`` field in the request body acts as a pre-filter;
    recipes below that threshold are excluded before ranking.
    """
    # Normalise user tokens once — frozenset for O(1) lookups
    user_set: frozenset[str] = frozenset(body.available_ingredients)

    # Load every recipe with its ingredients in exactly two SQL queries
    # (selectinload: one SELECT recipes, one SELECT … WHERE recipe_id IN (…))
    stmt = (
        select(Recipe)
        .options(selectinload(Recipe.ingredients))
        .order_by(Recipe.title)
    )
    result = await db.execute(stmt)
    all_recipes: list[Recipe] = list(result.scalars().all())

    logger.debug(
        "Search: %d ingredient tokens against %d recipes.",
        len(user_set),
        len(all_recipes),
    )

    # Compute match for every recipe
    raw_results: list[RecipeMatchResult] = []
    for recipe in all_recipes:
        match = _compute_match(recipe, user_set)
        if match is None:
            continue
        if match.match_percentage < body.min_match_pct:
            continue
        raw_results.append(match)

    # Apply three-key sort: pct DESC → missing ASC → title ASC
    raw_results.sort(
        key=lambda r: (-r.match_percentage, r.missing_count, r.title)
    )

    # Apply result cap
    paginated = raw_results[:limit]

    exact_count = sum(1 for r in raw_results if r.can_cook_now)

    logger.info(
        "Search complete: %d results (%d exact matches) for %d tokens.",
        len(raw_results),
        exact_count,
        len(user_set),
    )

    return SearchResponse(
        query_tokens=sorted(user_set),
        min_match_pct_filter=body.min_match_pct,
        total_recipes_scanned=len(all_recipes),
        total_results=len(raw_results),
        exact_match_count=exact_count,
        results=paginated,
    )

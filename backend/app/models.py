"""
models.py
=========
RuSank Labs — Complete SQLAlchemy ORM Schema
---------------------------------------------
Defines four production-ready relational tables:

    users          — platform accounts (customer + admin roles)
    recipes        — crowd-sourced and imported recipe cards
    ingredients    — normalised, individually indexed ingredient rows
    shopping_list  — per-user check-off shopping queue

Design decisions
----------------
* ``UserRole`` and ``RecipeDifficulty`` are typed Python Enums stored as
  VARCHAR in SQLite so raw SQL queries remain human-readable and the values
  are validated at the ORM layer before any INSERT reaches the database.
* ``category_badges`` and ``instructions_json`` use SQLAlchemy's ``JSON``
  column type, which serialises Python lists to a TEXT column on SQLite and
  parses them back transparently on read — no manual json.loads() required.
* ``item_name`` on ``Ingredient`` carries a dedicated B-tree index that the
  fractional-match search engine (Phase 3) uses for covering scans.
* All timestamp columns use ``func.now()`` as the server default so the DB
  engine — not the application — is the authoritative time source.
* Foreign-key ``cascade="all, delete-orphan"`` on parent→child relationships
  ensures that deleting a Recipe removes its Ingredients atomically and
  deleting a User cascades cleanly through all owned rows.
* ``seed_admin()`` is the sole public seeding entry-point. It is called from
  ``database.init_db()`` after ``create_all`` completes and is idempotent.

Import graph (no cycles)
------------------------
    database.py  →  models.py  →  passlib (stdlib-level dep)
    database.py  →  security.py
    models.py    does NOT import database.py or security.py at module level.
"""

from __future__ import annotations

import enum
import logging
import os
from datetime import datetime
from typing import TYPE_CHECKING

from passlib.context import CryptContext
from sqlalchemy import (
    Boolean,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    func,
    UniqueConstraint,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.database import Base

if TYPE_CHECKING:
    pass  # future: resolve forward-ref annotations without runtime imports

__all__ = [
    "User",
    "Recipe",
    "Ingredient",
    "ShoppingList",
    "Bookmark",
    "UserRole",
    "RecipeDifficulty",
    "seed_admin",
]

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Bcrypt context — self-contained within models.py so the seeder has no
# external dependency beyond passlib (already required by security.py).
# ---------------------------------------------------------------------------
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------------------------------------------------------------------
# Seed constants
# ---------------------------------------------------------------------------
_ADMIN_NAME: str = "Sankalp Swarup"
_ADMIN_EMAIL: str = "sankalp.swarup@rusanklabs.local"
_ADMIN_ROLE: str = "admin"
_ADMIN_DEFAULT_PASSWORD: str = "SankalpCooks2026!"


# ===========================================================================
# Enums
# ===========================================================================

class UserRole(str, enum.Enum):
    """
    Platform access roles.

    ``str`` mixin allows direct comparison with raw string literals
    (e.g. ``user.role == "admin"``) without calling ``.value``.
    """

    CUSTOMER = "customer"
    ADMIN = "admin"


class RecipeDifficulty(str, enum.Enum):
    """
    Subjective difficulty rating assigned by the recipe submitter.

    Stored as VARCHAR so cookbook-style queries ("show me all Easy recipes")
    read naturally in SQL without a JOIN to a lookup table.
    """

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


# ===========================================================================
# ORM Models
# ===========================================================================

class User(Base):
    """
    Platform user account.

    Columns
    -------
    id             — auto-incrementing surrogate primary key.
    name           — display name; not required to be unique.
    email          — login identifier; unique + indexed for O(log n) lookups.
    password_hash  — bcrypt digest; plain-text password is NEVER stored.
    role           — UserRole enum: 'customer' | 'admin'.
    created_at     — UTC timestamp set by the database engine at INSERT time.

    Relationships
    -------------
    recipes        — recipes submitted by this user (one-to-many).
    shopping_list  — shopping list items owned by this user (one-to-many).
    bookmarks      — recipes bookmarked by this user (one-to-many).
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Surrogate primary key.",
    )
    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        comment="User display name.",
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique login email address.",
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="bcrypt digest of the user's password.",
    )
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
        default=UserRole.CUSTOMER,
        server_default=UserRole.CUSTOMER.value,
        comment="Access role: customer or admin.",
    )
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="Row creation timestamp (UTC, set by DB).",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    recipes: Mapped[list["Recipe"]] = relationship(
        "Recipe",
        back_populates="submitter",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    shopping_list: Mapped[list["ShoppingList"]] = relationship(
        "ShoppingList",
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    bookmarks: Mapped[list["Bookmark"]] = relationship(
        "Bookmark",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return (
            f"<User id={self.id!r} email={self.email!r} role={self.role!r}>"
        )


# ---------------------------------------------------------------------------

class Recipe(Base):
    """
    A single recipe card stored in the platform.

    Columns
    -------
    id                — surrogate PK.
    title             — short display name, e.g. "Thai Green Curry".
    cooking_time      — total cook time in minutes (Integer).
    servings          — number of portions the recipe yields.
    difficulty        — RecipeDifficulty enum: easy | medium | hard.
    category_badges   — JSON array of tag strings, e.g. ["Vegan", "Gluten-Free"].
    image_url         — optional URL or relative path to a hero image.
    instructions_json — JSON array of ordered step strings, index-0 first.
    submitted_by      — FK → users.id; nullable so orphaned recipes survive
                        if a user account is deleted via a separate soft-delete
                        strategy (set to NULL on delete).
    created_at        — UTC insert timestamp.

    Relationships
    -------------
    submitter    — the User who created this recipe (many-to-one).
    ingredients  — normalised ingredient rows (one-to-many).
    bookmarks    — bookmark entries for this recipe (one-to-many).
    """

    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Surrogate primary key.",
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
        comment="Recipe display title.",
    )
    cooking_time: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Total cooking time in minutes.",
    )
    servings: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Number of portions the recipe yields.",
    )
    difficulty: Mapped[RecipeDifficulty] = mapped_column(
        SAEnum(
            RecipeDifficulty,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=RecipeDifficulty.MEDIUM,
        server_default=RecipeDifficulty.MEDIUM.value,
        comment="Subjective difficulty rating.",
    )
    # JSON mapped columns automatically serialize/deserialize Python lists
    category_badges: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
        comment='JSON array of badge tags, e.g. ["Vegan", "Gluten-Free"].',
    )
    image_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
        comment="URL or relative path to the recipe hero image.",
    )
    instructions_json: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
        comment="JSON array of ordered instruction step strings.",
    )
    calories: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
        comment="Nutritional value: total calories.",
    )
    protein: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        server_default="0.0",
        comment="Nutritional value: protein in grams.",
    )
    carbs: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        server_default="0.0",
        comment="Nutritional value: carbs in grams.",
    )
    fat: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        server_default="0.0",
        comment="Nutritional value: fat in grams.",
    )
    cost_per_serving: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        server_default="0.0",
        comment="Estimated cost per serving in USD.",
    )
    submitted_by: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="FK → users.id. NULL if the submitting account was deleted.",
    )
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="Row creation timestamp (UTC, set by DB).",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    submitter: Mapped["User | None"] = relationship(
        "User",
        back_populates="recipes",
        lazy="select",
    )
    ingredients: Mapped[list["Ingredient"]] = relationship(
        "Ingredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )
    bookmarks: Mapped[list["Bookmark"]] = relationship(
        "Bookmark",
        back_populates="recipe",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="select",
    )

    def __repr__(self) -> str:
        return (
            f"<Recipe id={self.id!r} title={self.title!r} "
            f"difficulty={self.difficulty!r}>"
        )


# ---------------------------------------------------------------------------

class Ingredient(Base):
    """
    A single ingredient row belonging to exactly one Recipe.

    Columns
    -------
    id         — surrogate PK.
    recipe_id  — FK → recipes.id with CASCADE DELETE.
    quantity   — numeric amount (float to support 0.5, 1.25, etc.).
    unit       — measurement unit string, e.g. "cups", "grams", "tsp".
    item_name  — canonical ingredient name, e.g. "all-purpose flour".
                 Carries a dedicated B-tree index (``ix_ingredients_item_name``)
                 used by the fractional-match search engine to quickly compute
                 set intersections across the user's pantry.

    Relationships
    -------------
    recipe  — the parent Recipe (many-to-one).
    """

    __tablename__ = "ingredients"

    # Explicit index on item_name declared via __table_args__
    __table_args__ = (
        Index("ix_ingredients_item_name", "item_name"),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Surrogate primary key.",
    )
    recipe_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("recipes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="FK → recipes.id. Cascades on parent delete.",
    )
    quantity: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Numeric ingredient amount, e.g. 2.5.",
    )
    unit: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        comment='Measurement unit, e.g. "cups", "grams", "tbsp".',
    )
    item_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Canonical ingredient name; B-tree indexed for search.",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="ingredients",
        lazy="select",
    )

    def __repr__(self) -> str:
        return (
            f"<Ingredient id={self.id!r} item={self.item_name!r} "
            f"qty={self.quantity} {self.unit}>"
        )


# ---------------------------------------------------------------------------

class ShoppingList(Base):
    """
    A single ingredient line in a user's shopping check-off list.

    This table is intentionally de-normalised from ``ingredients`` so that
    users can freely edit quantities and names without mutating recipe data.

    Columns
    -------
    id               — surrogate PK.
    user_id          — FK → users.id with CASCADE DELETE.
    ingredient_name  — free-text name; may differ from canonical item_name.
    quantity         — numeric amount the user wishes to buy.
    unit             — measurement unit string.
    is_checked       — True once the item has been ticked off in the UI.

    Relationships
    -------------
    owner  — the User who owns this shopping list row (many-to-one).
    """

    __tablename__ = "shopping_list"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Surrogate primary key.",
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="FK → users.id. Cascades on parent delete.",
    )
    ingredient_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Free-text ingredient name entered by the user.",
    )
    quantity: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Amount the user needs to purchase.",
    )
    unit: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        comment='Measurement unit, e.g. "kg", "liters".',
    )
    is_checked: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
        comment="True when the item has been checked off.",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    owner: Mapped["User"] = relationship(
        "User",
        back_populates="shopping_list",
        lazy="select",
    )

    def __repr__(self) -> str:
        checked = "✔" if self.is_checked else "☐"
        return (
            f"<ShoppingList id={self.id!r} [{checked}] "
            f"{self.quantity} {self.unit} {self.ingredient_name!r}>"
        )


# ---------------------------------------------------------------------------

class Bookmark(Base):
    """
    A user's saved recipe bookmark.

    Columns
    -------
    id         — surrogate PK.
    user_id    — FK → users.id with CASCADE DELETE.
    recipe_id  — FK → recipes.id with CASCADE DELETE.
    created_at — UTC insert timestamp.

    Relationships
    -------------
    user    — the User who owns this bookmark.
    recipe  — the Recipe being bookmarked.
    """

    __tablename__ = "bookmarks"

    __table_args__ = (
        UniqueConstraint("user_id", "recipe_id", name="uq_user_recipe_bookmark"),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="Surrogate primary key.",
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recipe_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("recipes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="Row creation timestamp.",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------

    user: Mapped["User"] = relationship(
        "User",
        back_populates="bookmarks",
        lazy="select",
    )
    recipe: Mapped["Recipe"] = relationship(
        "Recipe",
        back_populates="bookmarks",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Bookmark user={self.user_id} recipe={self.recipe_id}>"


# ===========================================================================
# Superuser Seeding
# ===========================================================================

async def seed_admin(session) -> None:  # type: ignore[type-arg]
    """
    Insert the RuSank Labs master administrator account if absent.

    Seeding contract
    ----------------
    * **Idempotent** — queries the ``users`` table by email before inserting;
      no-ops silently if the row already exists.
    * **Triggered by** ``database.init_db()`` immediately after
      ``Base.metadata.create_all`` completes on every server start.
    * **Password storage** — the plain-text password 'SankalpCooks2026!' is
      hashed with bcrypt and only the digest is written to the database.
      The plain-text warning is emitted once to the console warning the
      administrator to update this temporary token on their first profile update.

    Parameters
    ----------
    session : AsyncSession
        An open SQLAlchemy async session.  The caller (``init_db``) is
        responsible for committing the transaction after this function returns.
    """
    from sqlalchemy import select  # noqa: PLC0415

    # Check if a user with our admin email exists
    existing = await session.scalar(
        select(User).where(User.email == _ADMIN_EMAIL)
    )
    if existing is None:
        # Seed the master admin with the exact requested default password
        temp_password: str = _ADMIN_DEFAULT_PASSWORD
        password_hash: str = _pwd_context.hash(temp_password)

        admin = User(
            name=_ADMIN_NAME,
            email=_ADMIN_EMAIL,
            password_hash=password_hash,
            role=UserRole.ADMIN,
        )
        session.add(admin)
        await session.flush()  # Obtain DB-assigned id
        admin_id = admin.id
        _print_seed_banner(temp_password)
    else:
        admin_id = existing.id
        logger.debug(
            "Admin account already present (%s) — skipping admin seed.", _ADMIN_EMAIL
        )

    # Delegate to the comprehensive multi-tier seed pipeline (seed.py).
    # This is idempotent — it checks existing titles before every INSERT.
    from app.seed import seed_all_recipes  # noqa: PLC0415
    await seed_all_recipes(session, admin_id)


def _print_seed_banner(temp_password: str) -> None:
    """
    Write a clear, prominent credential warning notice to both the logger
    and standard output to guarantee console visibility.
    """
    border: str = "=" * 72
    warning_banner = f"""
{border}
 🔐  RUSANK LABS — SECURE MASTER SUPER-ADMINISTRATOR BOOTSTRAP
{border}
  Authorized Name : {_ADMIN_NAME}
  Registered Email: {_ADMIN_EMAIL}
  Assigned Role   : {_ADMIN_ROLE}
  Seeded Password : {temp_password}
{border}
  ⚠  CRITICAL SECURITY NOTICE FOR OPERATOR:
     This account was bootstrapped with a temporary password token.
     You MUST log in and immediately update this token on your first
     profile update to protect the platform.
     
     Profile Update Target: /dashboard/profile → Change Password
{border}
"""
    logger.warning(warning_banner)
    print(warning_banner)  # Direct stdout print to ensure it hits the Uvicorn shell console


async def seed_demo_recipes(session, admin_id: int) -> None:
    """
    Populates the local SQLite data warehouse with 61 high-fidelity regional and global
    culinary records if the table is empty or contains old low-fidelity placeholders.
    """
    from sqlalchemy import select, func, delete  # noqa: PLC0415
    from .seed_data import RECIPES_SEED_DATA

    # Check if recipes already exist
    existing_count = await session.scalar(select(func.count(Recipe.id)))
    
    # If the database contains fewer than 61 recipes, it means we have old demo placeholder data.
    # Wiping and re-injecting the complete 61-recipe high-fidelity regional data matrix.
    if existing_count > 0:
        if existing_count < len(RECIPES_SEED_DATA):
            logger.info("Upgrading recipe data warehouse: clearing old demo data and injecting 61 high-fidelity regional recipes...")
            await session.execute(delete(Ingredient))
            await session.execute(delete(Recipe))
            await session.flush()
        else:
            logger.info("Recipe data warehouse already seeded with %d records.", existing_count)
            return

    logger.info("Seeding 61 high-fidelity demo recipes into local SQLite data warehouse...")

    for r_data in RECIPES_SEED_DATA:
        # Resolve difficulty string to enum value safely
        diff_val = RecipeDifficulty(r_data["difficulty"].lower())
        
        recipe = Recipe(
            title=r_data["title"],
            cooking_time=r_data["cooking_time"],
            servings=r_data["servings"],
            difficulty=diff_val,
            category_badges=r_data["category_badges"],
            image_url=r_data["image_url"],
            instructions_json=r_data["instructions_json"],
            submitted_by=admin_id,
            calories=r_data["calories"],
            protein=r_data["protein"],
            carbs=r_data["carbs"],
            fat=r_data["fat"],
            cost_per_serving=r_data["cost_per_serving"],
        )
        session.add(recipe)
        await session.flush()  # Obtain DB ID for FK reference

        for ing in r_data["ingredients"]:
            ingredient = Ingredient(
                recipe_id=recipe.id,
                quantity=ing["quantity"],
                unit=ing["unit"],
                item_name=ing["item_name"],
            )
            session.add(ingredient)

    await session.flush()
    success_msg = f"Successfully injected {len(RECIPES_SEED_DATA)} active records into local data warehouse!"
    logger.info(success_msg)
    print(f"\n🚀 [RuSank Labs] {success_msg}\n")

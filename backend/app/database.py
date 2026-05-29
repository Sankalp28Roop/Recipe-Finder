"""
database.py
===========
RuSank Labs — Async SQLite Engine, Session Factory & Lifecycle Hooks
---------------------------------------------------------------------
Responsibilities
  1. Build a SQLAlchemy 2.x async engine pointed at ``rusank_recipes.db``.
  2. Register SQLite-specific PRAGMAs on every raw DBAPI connection.
  3. Expose ``AsyncSessionLocal`` — an ``async_sessionmaker`` factory used
     internally and by the FastAPI dependency below.
  4. Expose ``get_db()`` — an async generator dependency that yields a clean
     transactional ``AsyncSession`` to every downstream API router.
  5. Expose ``Base`` — the shared ``DeclarativeBase`` imported by all models.
  6. Expose ``init_db()`` / ``close_db()`` lifecycle coroutines for the
     FastAPI lifespan context manager in ``main.py``.

Seeding
  Superuser seeding is fully delegated to ``app.models.seed_admin()``.
  This module contains zero seed constants or credential logic.

PEP 8 compliance
  • Lines ≤ 88 characters.
  • Two blank lines between top-level definitions.
  • Public names exported via ``__all__``.
  • Type annotations on every function signature.
  • f-strings preferred; no %-formatting.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import AsyncGenerator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

__all__ = [
    "Base",
    "AsyncSessionLocal",
    "engine",
    "get_db",
    "init_db",
    "close_db",
    "DATABASE_URL",
    "DB_PATH",
]

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------

# Resolves to: <project_root>/backend/
_BACKEND_DIR: Path = Path(__file__).resolve().parent.parent

# The SQLite database file sits at the backend package root so it persists
# across server restarts and is excluded from version control via .gitignore.
DB_PATH: Path = _BACKEND_DIR / "rusank_recipes.db"
DATABASE_URL: str = f"sqlite+aiosqlite:///{DB_PATH}"

# ---------------------------------------------------------------------------
# Async engine
# ---------------------------------------------------------------------------

def _build_engine() -> AsyncEngine:
    """
    Construct and return a fully configured SQLAlchemy async engine.

    SQLite / aiosqlite notes
    ------------------------
    * ``check_same_thread=False`` is **required** — aiosqlite off-loads I/O
      to a dedicated background thread; SQLAlchemy must not enforce the
      single-thread restriction at the Python level.
    * ``pool_pre_ping=True`` validates connection health before each use,
      preventing "database is locked" surprises after an idle period.
    * ``pool_recycle=1800`` returns connections to the pool every 30 minutes,
      preventing stale file-handle accumulation on macOS / Linux.
    * ``pool_size`` and ``max_overflow`` are accepted by the async engine but
      SQLite's file-level locking means only one *writer* is active at a time.
      The WAL PRAGMA (registered below) lifts the reader-blocking restriction.
    """
    return create_async_engine(
        DATABASE_URL,
        echo=False,
        future=True,
        connect_args={
            "check_same_thread": False,
            "timeout": 30,
        },
        pool_pre_ping=True,
        pool_recycle=1800,
    )


engine: AsyncEngine = _build_engine()


# ---------------------------------------------------------------------------
# SQLite PRAGMAs — fired once per raw DBAPI connection
# ---------------------------------------------------------------------------

@event.listens_for(engine.sync_engine, "connect")
def _configure_sqlite_connection(  # type: ignore[no-untyped-def]
    dbapi_conn,
    _connection_record,
) -> None:
    """
    Apply SQLite PRAGMAs immediately after each new low-level connection.

    WAL (Write-Ahead Logging)
        Readers no longer block writers; multiple concurrent reads are
        possible while a single write transaction is in progress.

    foreign_keys = ON
        Referential integrity is OFF by default in SQLite. Enabling it here
        ensures FK constraints defined in ORM models are actually enforced.

    synchronous = NORMAL
        A balanced durability/performance trade-off: data is flushed to the
        OS kernel buffer before returning, but not forced to physical storage
        on every write. Safe for local development; use FULL for production
        if data-loss risk is unacceptable.

    cache_size = -32000
        Negative value → units are KiB. Allocates a 32 MiB in-process page
        cache, reducing disk I/O for repeated reads over the recipe dataset.

    temp_store = MEMORY
        Keeps temporary tables and indices in RAM rather than in temp files,
        improving ORDER BY / GROUP BY performance on ingredient searches.
    """
    cursor = dbapi_conn.cursor()
    try:
        cursor.execute("PRAGMA journal_mode = WAL;")
        cursor.execute("PRAGMA foreign_keys = ON;")
        cursor.execute("PRAGMA synchronous = NORMAL;")
        cursor.execute("PRAGMA cache_size = -32000;")
        cursor.execute("PRAGMA temp_store = MEMORY;")
    finally:
        cursor.close()


# ---------------------------------------------------------------------------
# Async session factory
# ---------------------------------------------------------------------------

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    # Keep ORM attributes accessible after the session commits without issuing
    # additional lazy-load SELECT statements.
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ---------------------------------------------------------------------------
# Declarative ORM base
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    """
    Shared ``DeclarativeBase`` for all ORM model classes.

    Every model module must import this class and subclass it::

        from app.database import Base

        class Recipe(Base):
            __tablename__ = "recipes"
            id: Mapped[int] = mapped_column(primary_key=True)
            ...

    ``Base.metadata`` is used by ``init_db()`` to drive ``create_all()``
    idempotently on each server startup.
    """


# ---------------------------------------------------------------------------
# FastAPI dependency — async session per request
# ---------------------------------------------------------------------------

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Async generator dependency that yields one ``AsyncSession`` per request.

    Guarantees
    ----------
    * **Commit on success** — if the route handler completes without raising,
      the transaction is committed before the session is closed.
    * **Rollback on error** — any unhandled exception triggers a full rollback
      so partial writes never reach the database.
    * **Always closes** — the ``finally`` block runs even if the caller
      cancels the request (e.g. client disconnect).

    Usage in a router
    -----------------
    ::

        from fastapi import APIRouter, Depends
        from sqlalchemy.ext.asyncio import AsyncSession
        from app.database import get_db

        router = APIRouter()

        @router.get("/recipes")
        async def list_recipes(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Recipe))
            return result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ---------------------------------------------------------------------------
# Lifecycle coroutines — called from main.py lifespan
# ---------------------------------------------------------------------------

async def init_db() -> None:
    """
    Initialise the database on application startup.

    Steps
    -----
    1. Import ``app.models`` so every ORM class registers itself on
       ``Base.metadata`` before ``create_all`` runs.
    2. Open a connection-level transaction and call ``create_all`` —
       idempotent and safe to run on every server restart.
    3. Delegate superuser seeding to ``models.seed_admin()``.

    Call from the FastAPI lifespan context manager::

        from contextlib import asynccontextmanager
        from app.database import init_db, close_db

        @asynccontextmanager
        async def lifespan(app: FastAPI):
            await init_db()
            yield
            await close_db()
    """
    # Importing models registers all ORM Table objects on Base.metadata.
    import app.models as _models  # noqa: PLC0415

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database ready: %s", DB_PATH)

    # Seed the admin account exactly once; models.seed_admin() is idempotent.
    async with AsyncSessionLocal() as session:
        await _models.seed_admin(session)
        await session.commit()


async def close_db() -> None:
    """
    Dispose the engine connection pool on application shutdown.

    Drains all pooled connections and releases file handles, ensuring a
    clean shutdown that does not leave the WAL journal in an inconsistent
    state.

    Call from the FastAPI lifespan context manager's shutdown phase::

        @asynccontextmanager
        async def lifespan(app: FastAPI):
            await init_db()
            yield
            await close_db()   # ← runs on SIGTERM / server stop
    """
    await engine.dispose()
    logger.info("Database connection pool disposed.")

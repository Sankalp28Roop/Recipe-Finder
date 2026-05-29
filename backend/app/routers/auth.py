"""
routers/auth.py
===============
RuSank Labs — Authentication Router
-------------------------------------
Endpoints
  POST  /api/auth/signup   — register a new customer account
  POST  /api/auth/login    — authenticate and receive a JWT (OAuth2 form)
  POST  /api/auth/token    — identical to /login; satisfies Swagger Authorize
  GET   /api/auth/me       — return the authenticated caller's profile

Exported dependencies (imported by other routers)
  get_current_user   — extracts + validates JWT; yields active User row
  require_admin      — like get_current_user but enforces admin role

Design notes
  * OAuth2PasswordRequestForm maps its ``username`` field to our email column.
    The Swagger UI "Authorize" dialog uses this form — document accordingly.
  * Passwords are verified with passlib bcrypt; plain-text is never returned.
  * JWT sub claim stores str(user.id); email and role are embedded as extra
    claims so downstream dependencies don't need a DB round-trip for RBAC.
  * All DB queries use SQLAlchemy 2.x scalar() — returns None on miss.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, EmailStr, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, UserRole
from app.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    TokenData,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Auth"])

# OAuth2 scheme — tokenUrl must match the mounted path FastAPI sees.
# When api_router is mounted at /api the effective URL is /api/auth/login.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# ===========================================================================
# Pydantic schemas
# ===========================================================================

class SignupRequest(BaseModel):
    """Body for POST /auth/signup."""

    name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.CUSTOMER

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name must not be blank.")
        return v.strip()


class UserResponse(BaseModel):
    """Safe public representation of a user row — no password hash exposed."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: UserRole


class TokenResponse(BaseModel):
    """JWT bearer token payload returned on successful authentication."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_MINUTES * 60  # seconds
    user: UserResponse


# ===========================================================================
# Reusable FastAPI dependencies — exported for use in other routers
# ===========================================================================

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Dependency: parse the Bearer JWT and return the matching ``User`` row.

    Raises ``401 Unauthorized`` when:
      * The Authorization header is absent or malformed.
      * The token signature / expiry is invalid.
      * The user_id encoded in the token no longer exists in the database.

    Usage::

        @router.get("/protected")
        async def endpoint(user: User = Depends(get_current_user)):
            ...
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        token_data: TokenData = decode_access_token(token)
    except ValueError as exc:
        logger.debug("JWT decode failed: %s", exc)
        raise credentials_error from exc

    user = await db.scalar(
        select(User).where(User.id == token_data.user_id)
    )
    if user is None:
        logger.debug(
            "JWT references non-existent user_id=%s", token_data.user_id
        )
        raise credentials_error

    return user


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency: like ``get_current_user`` but additionally enforces that the
    caller holds the ``admin`` role.

    Raises ``403 Forbidden`` when the authenticated user is a customer.

    Usage::

        @router.delete("/recipes/{id}")
        async def delete(user: User = Depends(require_admin)):
            ...
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator role required for this action.",
        )
    return current_user


# ===========================================================================
# Helpers
# ===========================================================================

def _build_token_response(user: User) -> TokenResponse:
    """Build a ``TokenResponse`` for an authenticated user."""
    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value,
        },
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )


# ===========================================================================
# Endpoints
# ===========================================================================

@router.post(
    "/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account.",
)
async def signup(
    body: SignupRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    Create a new platform account and return a JWT immediately so the
    caller does not need a separate login round-trip after registration.

    Raises ``409 Conflict`` when the email is already registered.
    """
    existing = await db.scalar(
        select(User).where(User.email == body.email)
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An account with email '{body.email}' already exists.",
        )

    user = User(
        name=body.name,
        email=body.email,
        password_hash=hash_password(body.password),
        role=body.role,
    )
    db.add(user)
    await db.flush()  # populate user.id before building the token

    logger.info("New account created: id=%s email=%s", user.id, user.email)
    return _build_token_response(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate with email + password; receive a JWT.",
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    Authenticate using the OAuth2 password flow.

    **Field mapping** — the standard OAuth2 form uses ``username``;
    pass your email address in that field.

    Returns a signed JWT on success.  Raises ``401 Unauthorized`` on any
    credential mismatch (intentionally non-specific to prevent enumeration).
    """
    # Intentionally the same error for both "not found" and "wrong password"
    # to prevent user enumeration via timing differences.
    auth_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user = await db.scalar(
        select(User).where(User.email == form_data.username)
    )
    if user is None:
        logger.debug("Login attempt for unknown email: %s", form_data.username)
        raise auth_error

    if not verify_password(form_data.password, user.password_hash):
        logger.debug("Bad password for user id=%s", user.id)
        raise auth_error

    logger.info("Successful login: user_id=%s role=%s", user.id, user.role)
    return _build_token_response(user)


@router.post(
    "/token",
    response_model=TokenResponse,
    include_in_schema=False,  # alias of /login; hides from public docs
)
async def token_alias(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    Alias of ``/login`` satisfying the ``tokenUrl`` contract for clients
    that POST to ``/token`` by OAuth2 convention.
    """
    return await login(form_data=form_data, db=db)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Return the currently authenticated user's profile.",
)
async def me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    Protected endpoint — requires a valid Bearer JWT in the Authorization
    header.  Returns the caller's non-sensitive profile fields.
    """
    return UserResponse.model_validate(current_user)

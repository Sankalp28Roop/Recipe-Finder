"""
security.py
===========
RuSank Labs — Cryptographic Utilities
--------------------------------------
Responsibilities
  1. bcrypt password hashing and verification via passlib.
  2. JWT creation and decoding via PyJWT (pyjwt[crypto]).
  3. A single, re-usable ``TokenData`` payload dataclass.

PyJWT migration note (from python-jose)
  ``jwt.encode()``  → returns str  (PyJWT ≥ 2.x; no .decode() needed)
  ``jwt.decode()``  → raises ``jwt.exceptions.InvalidTokenError``
                       (parent of DecodeError + ExpiredSignatureError)
  Secret must be at least 32 bytes for HS256; override via env var.

Import graph
  security.py imports nothing from this project — safe for any module to use.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

import jwt
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext

__all__ = [
    "hash_password",
    "verify_password",
    "create_access_token",
    "decode_access_token",
    "TokenData",
    "SECRET_KEY",
    "ALGORITHM",
    "ACCESS_TOKEN_EXPIRE_MINUTES",
]

# ---------------------------------------------------------------------------
# Configuration — read from environment; never hardcode in production
# ---------------------------------------------------------------------------

SECRET_KEY: str = os.getenv(
    "RUSANK_SECRET_KEY",
    # Dev-only fallback — 64 hex chars = 32 bytes, satisfies HS256 minimum.
    # Set RUSANK_SECRET_KEY in your .env before any public deployment.
    "6d72757361e6e6b2d6c6162732d736563726574e2d6b65792d6465762d6f6e6c79",
)
ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)

# ---------------------------------------------------------------------------
# Password hashing (bcrypt, cost-12 by passlib default)
# ---------------------------------------------------------------------------

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Return a bcrypt digest of *plain*. The plain-text is never stored."""
    return _pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Return ``True`` if *plain* matches the stored *hashed* digest."""
    return _pwd_context.verify(plain, hashed)


# ---------------------------------------------------------------------------
# JWT payload dataclass
# ---------------------------------------------------------------------------

@dataclass(slots=True, frozen=True)
class TokenData:
    """Parsed, validated claims extracted from a verified JWT."""

    user_id: int
    email: str
    role: str


# ---------------------------------------------------------------------------
# JWT creation
# ---------------------------------------------------------------------------

def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Encode a signed HS256 JWT.

    Parameters
    ----------
    data:
        Arbitrary claims to embed.  Callers must provide at least
        ``{"sub": str(user_id), "email": email, "role": role.value}``.
    expires_delta:
        Optional custom TTL.  Defaults to ``ACCESS_TOKEN_EXPIRE_MINUTES``.

    Returns
    -------
    str
        Compact serialized JWT string (header.payload.signature).
    """
    payload = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload["exp"] = expire
    payload["iat"] = datetime.now(timezone.utc)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ---------------------------------------------------------------------------
# JWT decoding
# ---------------------------------------------------------------------------

def decode_access_token(token: str) -> TokenData:
    """
    Decode and verify a JWT, returning typed ``TokenData``.

    Raises
    ------
    ValueError
        Wraps any ``jwt.exceptions.InvalidTokenError`` (expired, malformed,
        wrong signature, etc.) so callers only need to catch one exception
        type without importing PyJWT internals.
    """
    try:
        payload: dict = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM]
        )
    except InvalidTokenError as exc:
        raise ValueError(f"Invalid token: {exc}") from exc

    try:
        return TokenData(
            user_id=int(payload["sub"]),
            email=payload["email"],
            role=payload["role"],
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Token payload malformed: {exc}") from exc

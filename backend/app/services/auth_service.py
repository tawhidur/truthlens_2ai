"""
Admin authentication: env-configured single admin + JWT bearer tokens.

The admin credentials come from settings (ADMIN_EMAIL / ADMIN_PASSWORD env
vars). Passwords are compared against a bcrypt hash computed at import time, so
the plaintext is never stored beyond config. Successful login returns a signed
JWT; protected endpoints validate the bearer token.
"""

from __future__ import annotations

import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt

from app.core.config import settings


def _to_bytes(password: str) -> bytes:
    # bcrypt only inspects the first 72 bytes; truncate to avoid errors.
    return (password or "").encode("utf-8")[:72]


# Hash the configured admin password once at startup.
_ADMIN_PASSWORD_HASH = bcrypt.hashpw(_to_bytes(settings.admin_password), bcrypt.gensalt())


def verify_credentials(email: str, password: str) -> bool:
    """Constant-time check of email + bcrypt password."""
    email_ok = hmac.compare_digest(
        (email or "").strip().lower(), settings.admin_email.strip().lower()
    )
    try:
        password_ok = bcrypt.checkpw(_to_bytes(password), _ADMIN_PASSWORD_HASH)
    except Exception:
        password_ok = False
    return email_ok and password_ok


def create_access_token(subject: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "role": "admin",
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError:
        return None

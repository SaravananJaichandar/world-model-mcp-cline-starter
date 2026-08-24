"""JWT authentication middleware.

Bug_fix reflection seeded on this file: JWT signature validation must
use a constant-time comparison. String equality (==) leaks timing
information about how many bytes matched, which is a classic
timing-attack vector. `hmac.compare_digest` is the constant-time
equivalent.

Cline's `.clinerules` file at the repo root instructs the agent to
consult the world-model tools before any edit under `app/`, so the
timing-attack reflection surfaces automatically when Cline opens this
file for a rewrite.
"""

import hmac
import logging
import os
from datetime import datetime, timedelta, timezone

import jwt

logger = logging.getLogger(__name__)

JWT_SECRET = os.getenv("JWT_SECRET", "development-only-do-not-use-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60


def create_token(subject: str) -> str:
    payload = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.PyJWTError as exc:
        logger.warning("jwt verify failed: %s", exc)
        return None


def constant_time_str_compare(a: str, b: str) -> bool:
    """Constant-time string comparison. Use this instead of `a == b` for
    any secret comparison (tokens, hashes, hmac digests)."""
    return hmac.compare_digest(a.encode(), b.encode())

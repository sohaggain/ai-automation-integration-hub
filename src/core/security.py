"""
Authentication and security utilities.

Implements:
- API key verification for service-to-service calls (internal automation triggers)
- JWT issuance/verification for authenticated user sessions
- Webhook signature verification (HMAC) for inbound webhooks (Stripe, Shopify, Slack, n8n)
"""
import hashlib
import hmac
import time
from datetime import datetime, timedelta, timezone

from fastapi import Header, HTTPException, status
from jose import JWTError, jwt

from src.core.config import get_settings

settings = get_settings()


def create_access_token(subject: str, expires_minutes: int | None = None) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=expires_minutes or settings.jwt_expire_minutes
    )
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def verify_access_token(token: str) -> str:
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return payload["sub"]
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc


async def verify_internal_api_key(
    x_api_key: str = Header(default="", alias="X-API-Key")
) -> None:
    """Guard for internal/service endpoints (e.g. triggered by n8n)."""
    if not settings.internal_api_key or not hmac.compare_digest(x_api_key, settings.internal_api_key):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")


def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Generic HMAC-SHA256 webhook verification (adapt per-provider format as needed)."""
    if not secret:
        return False
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


class SimpleRateLimiter:
    """In-memory sliding-window limiter for local/dev use. Use Redis-backed limiter in production."""

    def __init__(self, limit_per_minute: int = 60):
        self.limit = limit_per_minute
        self._hits: dict[str, list[float]] = {}

    def allow(self, key: str) -> bool:
        now = time.time()
        window = self._hits.setdefault(key, [])
        window[:] = [t for t in window if now - t < 60]
        if len(window) >= self.limit:
            return False
        window.append(now)
        return True

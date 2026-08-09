"""Unit tests for the in-memory rate limiter."""
from src.core.security import SimpleRateLimiter


def test_rate_limiter_allows_within_limit():
    limiter = SimpleRateLimiter(limit_per_minute=3)
    key = "test-client"
    assert limiter.allow(key) is True
    assert limiter.allow(key) is True
    assert limiter.allow(key) is True


def test_rate_limiter_blocks_over_limit():
    limiter = SimpleRateLimiter(limit_per_minute=2)
    key = "test-client-2"
    assert limiter.allow(key) is True
    assert limiter.allow(key) is True
    assert limiter.allow(key) is False

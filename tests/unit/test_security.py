"""Unit tests for JWT + webhook signature verification."""
import hashlib
import hmac

from src.core.security import verify_webhook_signature


def test_webhook_signature_valid():
    secret = "test_secret"
    payload = b'{"event": "test"}'
    signature = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    assert verify_webhook_signature(payload, signature, secret) is True


def test_webhook_signature_invalid():
    assert verify_webhook_signature(b"data", "bad_signature", "secret") is False


def test_webhook_signature_no_secret_fails_closed():
    assert verify_webhook_signature(b"data", "any", "") is False

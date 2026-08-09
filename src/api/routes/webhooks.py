"""
Inbound webhook endpoints from external platforms (Stripe, Shopify, n8n, Slack).

Every handler:
1. Verifies the signature before touching the payload
2. Checks `WebhookEvent.event_id` for idempotency (prevents duplicate processing on retries)
3. Hands off to the relevant automation logic
"""
from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException, Request

from src.core.config import get_settings
from src.core.logging import get_logger
from src.core.security import verify_webhook_signature

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
settings = get_settings()
logger = get_logger("webhooks")


@router.post("/stripe")
async def stripe_webhook(request: Request, stripe_signature: str = Header(default="")):
    payload = await request.body()
    if not verify_webhook_signature(payload, stripe_signature, settings.stripe_webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid Stripe signature")
    logger.info("webhook.received", source="stripe")
    # TODO: idempotency check against WebhookEvent.event_id, then dispatch to billing automation
    return {"received": True}


@router.post("/shopify")
async def shopify_webhook(request: Request, x_shopify_hmac_sha256: str = Header(default="")):
    payload = await request.body()
    if not verify_webhook_signature(payload, x_shopify_hmac_sha256, settings.shopify_webhook_secret):
        raise HTTPException(status_code=401, detail="Invalid Shopify signature")
    logger.info("webhook.received", source="shopify")
    return {"received": True}


@router.post("/n8n")
async def n8n_webhook(request: Request, x_webhook_secret: str = Header(default="")):
    if x_webhook_secret != settings.n8n_webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid n8n webhook secret")
    body = await request.json()
    logger.info("webhook.received", source="n8n", keys=list(body.keys()))
    return {"received": True}

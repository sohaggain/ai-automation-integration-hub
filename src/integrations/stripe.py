"""Stripe connector — payment/customer lookups and webhook-driven billing automation."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class StripeConnector(BaseConnector):
    provider_name = "stripe"
    base_url = "https://api.stripe.com/v1"

    def is_configured(self) -> bool:
        return bool(settings.stripe_secret_key)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {settings.stripe_secret_key}"}

    async def create_customer(self, email: str, name: str) -> dict:
        response = await self._request("POST", "/customers", data={"email": email, "name": name})
        return response.json()

    async def get_customer(self, customer_id: str) -> dict:
        response = await self._request("GET", f"/customers/{customer_id}")
        return response.json()

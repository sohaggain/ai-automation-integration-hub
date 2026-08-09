"""Shopify connector — order/product lookups for e-commerce automation workflows."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class ShopifyConnector(BaseConnector):
    provider_name = "shopify"

    def __init__(self):
        self.base_url = (
            f"https://{settings.shopify_store_domain}/admin/api/2024-01" if settings.shopify_store_domain else ""
        )
        super().__init__()

    def is_configured(self) -> bool:
        return bool(settings.shopify_store_domain and settings.shopify_admin_api_token)

    def _headers(self) -> dict[str, str]:
        return {"X-Shopify-Access-Token": settings.shopify_admin_api_token}

    async def get_recent_orders(self, limit: int = 10) -> dict:
        response = await self._request("GET", f"/orders.json?limit={limit}&status=any")
        return response.json()

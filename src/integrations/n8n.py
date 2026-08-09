"""
n8n connector — trigger and manage n8n workflows from the hub.

The hub can either:
1. Act as the SOURCE, calling n8n webhooks to kick off a workflow, or
2. Act as the TARGET, receiving webhooks FROM n8n after a workflow completes
   (see src/api/routes/webhooks.py).
"""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class N8NConnector(BaseConnector):
    provider_name = "n8n"

    def __init__(self):
        self.base_url = settings.n8n_base_url.rstrip("/")
        super().__init__()

    def is_configured(self) -> bool:
        return bool(settings.n8n_base_url)

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if settings.n8n_api_key:
            headers["X-N8N-API-KEY"] = settings.n8n_api_key
        return headers

    async def trigger_webhook(self, webhook_path: str, payload: dict) -> dict:
        response = await self._request("POST", f"/webhook/{webhook_path}", json=payload)
        return response.json() if response.content else {}

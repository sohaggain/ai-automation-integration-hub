"""ClickUp connector — create tasks in a target list."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class ClickUpConnector(BaseConnector):
    provider_name = "clickup"
    base_url = "https://api.clickup.com/api/v2"

    def is_configured(self) -> bool:
        return bool(settings.clickup_api_token)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": settings.clickup_api_token}

    async def create_task(self, list_id: str, name: str, description: str) -> dict:
        payload = {"name": name, "description": description}
        response = await self._request("POST", f"/list/{list_id}/task", json=payload)
        return response.json()

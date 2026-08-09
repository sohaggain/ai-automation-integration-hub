"""Asana connector — create tasks assigned from AI agent decisions."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class AsanaConnector(BaseConnector):
    provider_name = "asana"
    base_url = "https://app.asana.com/api/1.0"

    def is_configured(self) -> bool:
        return bool(settings.asana_access_token and settings.asana_workspace_id)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {settings.asana_access_token}"}

    async def create_task(self, name: str, notes: str, project_gid: str | None = None) -> dict:
        payload = {
            "data": {
                "name": name,
                "notes": notes,
                "workspace": settings.asana_workspace_id,
            }
        }
        if project_gid:
            payload["data"]["projects"] = [project_gid]
        response = await self._request("POST", "/tasks", json=payload)
        return response.json()

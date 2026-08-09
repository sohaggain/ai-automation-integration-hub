"""GoHighLevel (GHL) connector — leads/contacts/pipeline updates for agency-style automations."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class GoHighLevelConnector(BaseConnector):
    provider_name = "gohighlevel"
    base_url = "https://services.leadconnectorhq.com"

    def is_configured(self) -> bool:
        return bool(settings.gohighlevel_api_key and settings.gohighlevel_location_id)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {settings.gohighlevel_api_key}",
            "Version": "2021-07-28",
        }

    async def create_contact(self, email: str, name: str, phone: str = "") -> dict:
        payload = {
            "locationId": settings.gohighlevel_location_id,
            "email": email,
            "name": name,
            "phone": phone,
        }
        response = await self._request("POST", "/contacts/", json=payload)
        return response.json()

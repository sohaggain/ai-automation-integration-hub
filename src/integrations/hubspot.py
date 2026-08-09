"""HubSpot connector — CRM contact/deal creation from Sales/CRM agent output."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class HubSpotConnector(BaseConnector):
    provider_name = "hubspot"
    base_url = "https://api.hubapi.com"

    def is_configured(self) -> bool:
        return bool(settings.hubspot_access_token)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {settings.hubspot_access_token}"}

    async def create_contact(self, email: str, first_name: str, last_name: str, company: str = "") -> dict:
        payload = {
            "properties": {
                "email": email,
                "firstname": first_name,
                "lastname": last_name,
                "company": company,
            }
        }
        response = await self._request("POST", "/crm/v3/objects/contacts", json=payload)
        return response.json()

    async def create_deal(self, deal_name: str, amount: float, stage: str) -> dict:
        payload = {"properties": {"dealname": deal_name, "amount": str(amount), "dealstage": stage}}
        response = await self._request("POST", "/crm/v3/objects/deals", json=payload)
        return response.json()

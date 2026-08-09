"""Salesforce connector — username/password + security token flow, Lead/Opportunity creation."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class SalesforceConnector(BaseConnector):
    provider_name = "salesforce"

    def __init__(self):
        super().__init__()
        self._instance_url: str | None = None
        self._access_token: str | None = None

    def is_configured(self) -> bool:
        return bool(
            settings.salesforce_client_id
            and settings.salesforce_client_secret
            and settings.salesforce_username
            and settings.salesforce_password
        )

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._access_token or ''}"}

    async def _authenticate(self) -> None:
        async with self._client as client:
            response = await client.post(
                "https://login.salesforce.com/services/oauth2/token",
                data={
                    "grant_type": "password",
                    "client_id": settings.salesforce_client_id,
                    "client_secret": settings.salesforce_client_secret,
                    "username": settings.salesforce_username,
                    "password": f"{settings.salesforce_password}{settings.salesforce_security_token}",
                },
            )
            response.raise_for_status()
            data = response.json()
            self._access_token = data["access_token"]
            self._instance_url = data["instance_url"]

    async def create_lead(self, last_name: str, company: str, email: str) -> dict:
        if not self._access_token:
            await self._authenticate()
        self.base_url = self._instance_url or ""
        payload = {"LastName": last_name, "Company": company, "Email": email}
        response = await self._request("POST", "/services/data/v59.0/sobjects/Lead", json=payload)
        return response.json()

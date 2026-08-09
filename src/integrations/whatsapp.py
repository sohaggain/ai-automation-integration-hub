"""WhatsApp connector via Twilio — send WhatsApp notifications/alerts."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class WhatsAppConnector(BaseConnector):
    provider_name = "whatsapp"
    base_url = "https://api.twilio.com/2010-04-01"

    def is_configured(self) -> bool:
        return bool(settings.twilio_account_sid and settings.twilio_auth_token and settings.twilio_whatsapp_from)

    def _headers(self) -> dict[str, str]:
        # Twilio uses Basic Auth (sid:token) instead of Bearer — handled via httpx auth param.
        return {}

    async def send_message(self, to_number: str, body: str) -> dict:
        if not self.is_configured():
            raise RuntimeError("WhatsApp connector not configured")
        url = f"/Accounts/{settings.twilio_account_sid}/Messages.json"
        data = {
            "From": f"whatsapp:{settings.twilio_whatsapp_from}",
            "To": f"whatsapp:{to_number}",
            "Body": body,
        }
        response = await self._client.post(
            url,
            data=data,
            auth=(settings.twilio_account_sid, settings.twilio_auth_token),
        )
        response.raise_for_status()
        return response.json()

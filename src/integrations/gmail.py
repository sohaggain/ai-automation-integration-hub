"""Gmail connector — send transactional/notification emails via Gmail API (OAuth)."""
from __future__ import annotations

import base64
from email.mime.text import MIMEText

from src.core.config import get_settings
from src.integrations.base import BaseConnector
from src.integrations.google_workspace import GoogleWorkspaceConnector

settings = get_settings()


class GmailConnector(BaseConnector):
    provider_name = "gmail"
    base_url = "https://gmail.googleapis.com"

    def __init__(self):
        super().__init__()
        self._google = GoogleWorkspaceConnector()

    def is_configured(self) -> bool:
        return self._google.is_configured() and bool(settings.gmail_sender_address)

    def _headers(self) -> dict[str, str]:
        return self._google._headers()

    async def send_email(self, to: str, subject: str, body: str) -> dict:
        if not self._google._access_token:
            await self._google._refresh_access_token()
        message = MIMEText(body)
        message["to"] = to
        message["from"] = settings.gmail_sender_address
        message["subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        response = await self._request(
            "POST", "/gmail/v1/users/me/messages/send", json={"raw": raw}
        )
        return response.json()

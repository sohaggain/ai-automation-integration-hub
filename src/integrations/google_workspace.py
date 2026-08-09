"""
Google Workspace connector — Calendar + Drive + Sheets via OAuth2 refresh token flow.

Uses a refresh token (obtained once via OAuth consent) to mint short-lived access
tokens for Calendar/Drive/Sheets API calls. No user-facing login flow is implemented
here; that is expected to happen once during setup (see docs/setup.md).
"""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class GoogleWorkspaceConnector(BaseConnector):
    provider_name = "google_workspace"
    base_url = "https://www.googleapis.com"

    def __init__(self):
        super().__init__()
        self._access_token: str | None = None

    def is_configured(self) -> bool:
        return bool(
            settings.google_client_id and settings.google_client_secret and settings.google_refresh_token
        )

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._access_token or ''}"}

    async def _refresh_access_token(self) -> None:
        async with self._client as client:
            response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "refresh_token": settings.google_refresh_token,
                    "grant_type": "refresh_token",
                },
            )
            response.raise_for_status()
            self._access_token = response.json()["access_token"]

    async def create_calendar_event(self, summary: str, start_iso: str, end_iso: str) -> dict:
        if not self._access_token:
            await self._refresh_access_token()
        payload = {
            "summary": summary,
            "start": {"dateTime": start_iso},
            "end": {"dateTime": end_iso},
        }
        response = await self._request(
            "POST", f"/calendar/v3/calendars/{settings.google_calendar_id}/events", json=payload
        )
        return response.json()

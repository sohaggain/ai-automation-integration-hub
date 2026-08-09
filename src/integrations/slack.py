"""Slack connector — send messages, post notifications to channels."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class SlackConnector(BaseConnector):
    provider_name = "slack"
    base_url = "https://slack.com/api"

    def is_configured(self) -> bool:
        return bool(settings.slack_bot_token)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {settings.slack_bot_token}"}

    async def send_message(self, channel: str, text: str, blocks: list | None = None) -> dict:
        payload: dict = {"channel": channel, "text": text}
        if blocks:
            payload["blocks"] = blocks
        response = await self._request("POST", "/chat.postMessage", json=payload)
        return response.json()

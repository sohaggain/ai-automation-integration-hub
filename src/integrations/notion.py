"""Notion connector — create knowledge pages (meeting summaries, agent reports) in a database."""
from __future__ import annotations

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class NotionConnector(BaseConnector):
    provider_name = "notion"
    base_url = "https://api.notion.com/v1"
    NOTION_VERSION = "2022-06-28"

    def is_configured(self) -> bool:
        return bool(settings.notion_api_key and settings.notion_database_id)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {settings.notion_api_key}",
            "Notion-Version": self.NOTION_VERSION,
            "Content-Type": "application/json",
        }

    async def create_page(self, title: str, content_markdown: str) -> dict:
        payload = {
            "parent": {"database_id": settings.notion_database_id},
            "properties": {
                "Name": {"title": [{"text": {"content": title}}]}
            },
            "children": [
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {"rich_text": [{"type": "text", "text": {"content": content_markdown[:2000]}}]},
                }
            ],
        }
        response = await self._request("POST", "/pages", json=payload)
        return response.json()

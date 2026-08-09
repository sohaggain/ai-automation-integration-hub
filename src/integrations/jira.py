"""Jira Cloud connector — create/update issues (used for task sync from AI/agent output)."""
from __future__ import annotations

import base64

from src.core.config import get_settings
from src.integrations.base import BaseConnector

settings = get_settings()


class JiraConnector(BaseConnector):
    provider_name = "jira"

    def __init__(self):
        self.base_url = settings.jira_base_url.rstrip("/") if settings.jira_base_url else ""
        super().__init__()

    def is_configured(self) -> bool:
        return bool(settings.jira_base_url and settings.jira_email and settings.jira_api_token)

    def _headers(self) -> dict[str, str]:
        token = base64.b64encode(
            f"{settings.jira_email}:{settings.jira_api_token}".encode()
        ).decode()
        return {"Authorization": f"Basic {token}", "Content-Type": "application/json"}

    async def create_issue(self, project_key: str, summary: str, description: str, issue_type: str = "Task") -> dict:
        payload = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [{"type": "paragraph", "content": [{"type": "text", "text": description}]}],
                },
                "issuetype": {"name": issue_type},
            }
        }
        response = await self._request("POST", "/rest/api/3/issue", json=payload)
        return response.json()

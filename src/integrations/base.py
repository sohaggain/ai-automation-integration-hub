"""
Base connector interface.

Every third-party integration (Slack, Jira, Notion, HubSpot, Stripe, etc.)
implements this interface so the AI agents and API layer can treat all
integrations uniformly: same error handling, same retry policy, same
logging/observability, same "is this configured" check.

Design goals:
- Fail safe: a connector with missing credentials reports `is_configured() == False`
  instead of crashing the whole app.
- Consistent errors: connectors raise `IntegrationError` so callers don't need
  to know provider-specific exception types.
- Testable: HTTP calls go through `self._client`, which can be swapped/mocked in tests.
"""
from __future__ import annotations

import abc
from typing import Any

import httpx

from src.core.logging import get_logger
from src.core.retry import default_retry

logger = get_logger("integration")


class IntegrationError(Exception):
    """Raised for any integration failure (auth, network, bad response)."""

    def __init__(self, provider: str, message: str, status_code: int | None = None):
        self.provider = provider
        self.status_code = status_code
        super().__init__(f"[{provider}] {message}")


class BaseConnector(abc.ABC):
    """Abstract base class all integration connectors must implement."""

    provider_name: str = "base"
    base_url: str = ""

    def __init__(self, timeout: float = 10.0):
        self._client = httpx.AsyncClient(base_url=self.base_url, timeout=timeout)

    @abc.abstractmethod
    def is_configured(self) -> bool:
        """Return True if required credentials/config are present."""
        raise NotImplementedError

    @abc.abstractmethod
    def _headers(self) -> dict[str, str]:
        """Return auth headers for this provider."""
        raise NotImplementedError

    @default_retry
    async def _request(
        self, method: str, path: str, **kwargs: Any
    ) -> httpx.Response:
        if not self.is_configured():
            raise IntegrationError(self.provider_name, "Connector is not configured (missing credentials)")

        headers = {**self._headers(), **kwargs.pop("headers", {})}
        logger.info("integration.request", provider=self.provider_name, method=method, path=path)
        response = await self._client.request(method, path, headers=headers, **kwargs)

        if response.status_code >= 400:
            logger.error(
                "integration.error",
                provider=self.provider_name,
                status_code=response.status_code,
                body=response.text[:500],
            )
            raise IntegrationError(
                self.provider_name,
                f"Request failed: {response.text[:300]}",
                status_code=response.status_code,
            )
        return response

    async def close(self) -> None:
        await self._client.aclose()

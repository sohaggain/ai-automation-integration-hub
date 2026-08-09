"""
Central connector registry.

Lets AI agents and API routes fetch a connector by name without importing
every module directly — makes it trivial to add a new integration (register
it here) without touching agent logic.
"""
from __future__ import annotations

from src.integrations.asana import AsanaConnector
from src.integrations.clickup import ClickUpConnector
from src.integrations.gmail import GmailConnector
from src.integrations.gohighlevel import GoHighLevelConnector
from src.integrations.google_workspace import GoogleWorkspaceConnector
from src.integrations.hubspot import HubSpotConnector
from src.integrations.jira import JiraConnector
from src.integrations.n8n import N8NConnector
from src.integrations.notion import NotionConnector
from src.integrations.salesforce import SalesforceConnector
from src.integrations.shopify import ShopifyConnector
from src.integrations.slack import SlackConnector
from src.integrations.stripe import StripeConnector
from src.integrations.whatsapp import WhatsAppConnector

CONNECTOR_REGISTRY = {
    "asana": AsanaConnector,
    "clickup": ClickUpConnector,
    "gmail": GmailConnector,
    "gohighlevel": GoHighLevelConnector,
    "google_workspace": GoogleWorkspaceConnector,
    "hubspot": HubSpotConnector,
    "jira": JiraConnector,
    "n8n": N8NConnector,
    "notion": NotionConnector,
    "salesforce": SalesforceConnector,
    "shopify": ShopifyConnector,
    "slack": SlackConnector,
    "stripe": StripeConnector,
    "whatsapp": WhatsAppConnector,
}


def get_connector(name: str):
    """Instantiate and return a connector by registry key. Raises KeyError if unknown."""
    if name not in CONNECTOR_REGISTRY:
        raise KeyError(f"Unknown connector '{name}'. Available: {list(CONNECTOR_REGISTRY)}")
    return CONNECTOR_REGISTRY[name]()


def list_configured_connectors() -> dict[str, bool]:
    """Return a status map of which connectors have valid configuration — used by /health/integrations."""
    status = {}
    for name, cls in CONNECTOR_REGISTRY.items():
        try:
            instance = cls()
            status[name] = instance.is_configured()
        except Exception:
            status[name] = False
    return status

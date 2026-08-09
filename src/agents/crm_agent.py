"""CRM Agent — writes qualified leads into the configured CRM (HubSpot / Salesforce / GoHighLevel)."""
from __future__ import annotations

from src.agents.base_agent import AgentContext, BaseAgent
from src.core.logging import get_logger
from src.integrations.registry import get_connector

logger = get_logger("agent.crm")


class CRMAgent(BaseAgent):
    name = "crm_agent"

    def __init__(self, crm_provider: str = "hubspot"):
        self.crm_provider = crm_provider

    async def run(self, context: AgentContext) -> AgentContext:
        sales = context.results.get("sales", {})
        if not sales.get("qualified"):
            context.results["crm"] = {"skipped": True, "reason": "lead not qualified"}
            return context

        lead = context.input_data
        connector = get_connector(self.crm_provider)
        if not connector.is_configured():
            context.results["crm"] = {"skipped": True, "reason": f"{self.crm_provider} not configured"}
            return context

        if self.crm_provider == "hubspot":
            record = await connector.create_contact(
                email=lead.get("email", ""),
                first_name=lead.get("first_name", ""),
                last_name=lead.get("last_name", ""),
                company=lead.get("company", ""),
            )
        else:
            record = await connector.create_contact(
                email=lead.get("email", ""), name=lead.get("full_name", "")
            )

        context.results["crm"] = {"skipped": False, "record": record}
        return context

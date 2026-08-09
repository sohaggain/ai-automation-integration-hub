"""Email Agent — drafts and sends a personalized follow-up email via Gmail connector."""
from __future__ import annotations

from src.agents.base_agent import AgentContext, BaseAgent
from src.agents.llm_client import complete
from src.integrations.registry import get_connector

DRAFT_PROMPT = """You are an Email Agent. Write a short, professional, non-salesy follow-up email
based on the sales recommendation provided. Return plain text only — no subject line, no markdown."""


class EmailAgent(BaseAgent):
    name = "email_agent"

    async def run(self, context: AgentContext) -> AgentContext:
        sales = context.results.get("sales", {})
        if not sales.get("qualified"):
            context.results["email"] = {"skipped": True, "reason": "lead not qualified"}
            return context

        body = await complete(DRAFT_PROMPT, f"Sales recommendation: {sales.get('recommended_action')}")
        connector = get_connector("gmail")
        if not connector.is_configured():
            context.results["email"] = {"skipped": True, "reason": "gmail not configured", "draft": body}
            return context

        to_email = context.input_data.get("email")
        result = await connector.send_email(to=to_email, subject="Following up", body=body)
        context.results["email"] = {"skipped": False, "sent_to": to_email, "provider_response": result}
        return context

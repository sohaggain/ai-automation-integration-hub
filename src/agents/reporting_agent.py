"""Reporting Agent — summarizes the full pipeline run and notifies the team via Slack."""
from __future__ import annotations

from src.agents.base_agent import AgentContext, BaseAgent
from src.integrations.registry import get_connector


class ReportingAgent(BaseAgent):
    name = "reporting_agent"

    async def run(self, context: AgentContext) -> AgentContext:
        summary_lines = [f"Pipeline run `{context.run_id}` complete."]
        for step, result in context.results.items():
            summary_lines.append(f"• {step}: {result if not isinstance(result, dict) else list(result.keys())}")
        if context.errors:
            summary_lines.append(f"Errors: {context.errors}")
        summary = "\n".join(summary_lines)

        connector = get_connector("slack")
        if connector.is_configured():
            from src.core.config import get_settings

            settings = get_settings()
            await connector.send_message(channel=settings.slack_default_channel or "#general", text=summary)
            context.results["reporting"] = {"notified": True}
        else:
            context.results["reporting"] = {"notified": False, "summary": summary}
        return context

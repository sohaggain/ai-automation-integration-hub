"""Sales Agent — scores/qualifies a lead and drafts a recommended next action."""
from __future__ import annotations

from src.agents.base_agent import AgentContext, BaseAgent
from src.agents.llm_client import complete_structured

SYSTEM_PROMPT = """You are a Sales Qualification Agent. Given research findings about a lead,
return ONLY valid JSON: {"qualified": bool, "score": int (0-100), "reasoning": str, "recommended_action": str}
"""


class SalesAgent(BaseAgent):
    name = "sales_agent"

    async def run(self, context: AgentContext) -> AgentContext:
        research = context.results.get("research", {})
        result = await complete_structured(SYSTEM_PROMPT, f"Lead research: {research}", max_tokens=500)
        context.results["sales"] = result
        if result.get("score", 0) >= 80:
            context.requires_human_approval = True  # high-value leads get human review before CRM push
        return context

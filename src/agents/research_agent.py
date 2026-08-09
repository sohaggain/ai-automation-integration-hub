"""Research Agent — gathers/summarizes information about a lead, company, or topic."""
from __future__ import annotations

from src.agents.base_agent import AgentContext, BaseAgent
from src.agents.llm_client import complete_structured

SYSTEM_PROMPT = """You are a Research Agent in a business automation pipeline.
Given raw input about a company or lead, return ONLY valid JSON (no markdown fences) with:
{"summary": str, "industry": str, "key_facts": [str], "confidence": "low"|"medium"|"high"}
"""


class ResearchAgent(BaseAgent):
    name = "research_agent"

    async def run(self, context: AgentContext) -> AgentContext:
        payload = context.input_data
        result = await complete_structured(
            SYSTEM_PROMPT, f"Research this input: {payload}", max_tokens=800
        )
        context.results["research"] = result
        return context

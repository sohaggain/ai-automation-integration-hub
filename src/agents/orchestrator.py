"""
Multi-agent pipeline orchestrator.

This mirrors a LangGraph state-machine pipeline:

    Research Agent -> Sales Agent -> [human approval gate] -> CRM Agent -> Email Agent -> Reporting Agent

For simplicity/portability this is implemented as a plain async sequence with an
explicit human-in-the-loop gate. A LangGraph `StateGraph` version with the same
node functions is documented in docs/agent-architecture.md and is a drop-in swap.
"""
from __future__ import annotations

import uuid

from src.agents.base_agent import AgentContext
from src.agents.crm_agent import CRMAgent
from src.agents.email_agent import EmailAgent
from src.agents.reporting_agent import ReportingAgent
from src.agents.research_agent import ResearchAgent
from src.agents.sales_agent import SalesAgent
from src.core.logging import get_logger

logger = get_logger("orchestrator")


async def run_business_automation_pipeline(input_data: dict) -> AgentContext:
    context = AgentContext(run_id=str(uuid.uuid4()), input_data=input_data)

    pipeline = [ResearchAgent(), SalesAgent()]
    for agent in pipeline:
        context = await agent.safe_run(context)

    if context.requires_human_approval:
        # Pipeline pauses here. In the API layer, this run is persisted with
        # status="awaiting_approval" and resumed via POST /pipelines/{run_id}/approve.
        logger.info("orchestrator.awaiting_approval", run_id=context.run_id)
        return context

    for agent in [CRMAgent(), EmailAgent(), ReportingAgent()]:
        context = await agent.safe_run(context)

    return context


async def resume_after_approval(context: AgentContext) -> AgentContext:
    """Continue the pipeline after a human has approved a high-value lead."""
    for agent in [CRMAgent(), EmailAgent(), ReportingAgent()]:
        context = await agent.safe_run(context)
    return context

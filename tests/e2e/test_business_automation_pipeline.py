"""
End-to-end test of the Research -> Sales -> CRM -> Email -> Reporting pipeline
with the LLM client and all connectors mocked (no real API calls / no live credentials needed).
"""
from unittest.mock import AsyncMock, patch

import pytest

from src.agents.orchestrator import run_business_automation_pipeline


@pytest.mark.asyncio
async def test_pipeline_runs_end_to_end_with_low_score_lead():
    with patch("src.agents.research_agent.complete_structured", new=AsyncMock(
        return_value={"summary": "Small local business", "industry": "retail", "key_facts": [], "confidence": "low"}
    )), patch("src.agents.sales_agent.complete_structured", new=AsyncMock(
        return_value={"qualified": False, "score": 20, "reasoning": "too small", "recommended_action": "nurture"}
    )):
        context = await run_business_automation_pipeline(
            {"first_name": "Jane", "last_name": "Doe", "email": "jane@example.com", "company": "Acme"}
        )

    assert context.results["research"]["confidence"] == "low"
    assert context.results["sales"]["qualified"] is False
    assert context.requires_human_approval is False
    # CRM/email should be skipped since lead is not qualified
    assert context.results["crm"]["skipped"] is True

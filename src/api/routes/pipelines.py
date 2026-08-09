"""
Pipeline endpoints — trigger and manage the multi-agent business automation pipeline.

POST /pipelines/business-automation      -> starts Research -> Sales -> (approval gate) -> CRM -> Email -> Reporting
POST /pipelines/{run_id}/approve         -> resumes a run that is awaiting human approval
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from src.agents.base_agent import AgentContext
from src.agents.orchestrator import resume_after_approval, run_business_automation_pipeline
from src.core.security import verify_internal_api_key
from src.schemas.pipeline import ApprovalRequest, LeadInput, PipelineRunResponse

router = APIRouter(prefix="/pipelines", tags=["pipelines"])

# NOTE: in-memory store used for this reference implementation.
# Production version persists PipelineRun/AgentStep rows via src/db/models.py.
_RUN_STORE: dict[str, AgentContext] = {}


@router.post("/business-automation", response_model=PipelineRunResponse, dependencies=[Depends(verify_internal_api_key)])
async def start_business_automation(lead: LeadInput):
    context = await run_business_automation_pipeline(lead.model_dump())
    _RUN_STORE[context.run_id] = context
    status = "awaiting_approval" if context.requires_human_approval else "completed"
    return PipelineRunResponse(run_id=context.run_id, status=status, results=context.results, errors=context.errors)


@router.post("/{run_id}/approve", response_model=PipelineRunResponse, dependencies=[Depends(verify_internal_api_key)])
async def approve_pipeline_run(run_id: str, approval: ApprovalRequest):
    context = _RUN_STORE.get(run_id)
    if not context:
        raise HTTPException(status_code=404, detail="Run not found")
    if not approval.approved:
        return PipelineRunResponse(run_id=run_id, status="rejected", results=context.results)

    context = await resume_after_approval(context)
    _RUN_STORE[run_id] = context
    return PipelineRunResponse(run_id=run_id, status="completed", results=context.results, errors=context.errors)


@router.get("/{run_id}", response_model=PipelineRunResponse, dependencies=[Depends(verify_internal_api_key)])
async def get_pipeline_run(run_id: str):
    context = _RUN_STORE.get(run_id)
    if not context:
        raise HTTPException(status_code=404, detail="Run not found")
    return PipelineRunResponse(run_id=run_id, status="completed", results=context.results, errors=context.errors)

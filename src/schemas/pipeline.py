"""Pydantic request/response schemas for pipeline endpoints."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, EmailStr


class LeadInput(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    company: str = ""
    notes: str = ""


class PipelineRunResponse(BaseModel):
    run_id: str
    status: str
    results: dict[str, Any] = {}
    errors: list[str] = []


class ApprovalRequest(BaseModel):
    run_id: str
    approved: bool
    reviewer: str

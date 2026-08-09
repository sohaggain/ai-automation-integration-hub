"""Health and readiness endpoints — used by Docker/K8s health checks and monitoring."""
from fastapi import APIRouter

from src.integrations.registry import list_configured_connectors

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def liveness():
    return {"status": "ok"}


@router.get("/integrations")
async def integrations_status():
    """Returns which integrations currently have valid credentials configured."""
    return list_configured_connectors()

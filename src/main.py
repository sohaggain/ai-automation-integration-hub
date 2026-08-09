"""FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import health, pipelines, webhooks
from src.core.config import get_settings
from src.core.logging import configure_logging, get_logger

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger = get_logger("startup")
    logger.info("app.startup", env=settings.app_env)
    yield
    logger.info("app.shutdown")


app = FastAPI(
    title="AI Automation Integration Hub",
    description="Unified AI + automation platform connecting business applications (Slack, Jira, Asana, "
    "ClickUp, Notion, Google Workspace, HubSpot, GoHighLevel, Salesforce, Gmail, Calendar, WhatsApp, "
    "Stripe, Shopify) via n8n, Make, and LLM-powered agents.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.app_env == "development" else [],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(pipelines.router)
app.include_router(webhooks.router)


@app.get("/")
async def root():
    return {
        "service": "ai-automation-integration-hub",
        "status": "running",
        "docs": "/docs",
    }

# Architecture

## Overview

The AI Automation Integration Hub is a single FastAPI service with three
internal layers, plus an external automation layer (n8n/Make) that handles
triggers and simple branching:

1. **API layer** (`src/api/routes/`) — HTTP surface: pipeline triggers, webhook
   receivers, health checks.
2. **Agent layer** (`src/agents/`) — the AI reasoning + business logic. Each
   agent is a small, single-responsibility class implementing `BaseAgent`.
3. **Integration layer** (`src/integrations/`) — one connector per third-party
   app, all implementing `BaseConnector`, accessed through a single registry
   (`get_connector(name)`).

## Why this layering

- **Agents don't know about HTTP.** They receive/return an `AgentContext`
  object. This makes them independently testable and reusable — the same
  `SalesAgent` could be called from an n8n-triggered pipeline, a scheduled
  batch job, or a CLI script without modification.
- **Connectors don't know about agents.** Any code (an agent, an API route, a
  future scheduled job) can call `get_connector("slack").send_message(...)`.
  Adding a new integration means adding one file + one registry line — no
  changes to agent or API code.
- **The orchestrator is the only place that knows the pipeline order.** This
  keeps business logic (e.g. "score ≥ 80 requires human approval") in one
  place instead of scattered across n8n nodes and Python code.

## Component Diagram

```mermaid
flowchart LR
    subgraph External
        N8N[n8n / Make]
        LLM[Anthropic Claude API]
        Apps[14 Business Apps]
    end

    subgraph Hub[AI Automation Integration Hub]
        API[FastAPI Routes]
        ORCH[Orchestrator]
        AGENTS[Agents]
        REG[Connector Registry]
        DB[(PostgreSQL)]
    end

    N8N -->|HTTP trigger| API
    API --> ORCH
    ORCH --> AGENTS
    AGENTS -->|LLM calls| LLM
    AGENTS --> REG
    REG --> Apps
    ORCH --> DB
    Apps -->|webhooks| API
```

## Request Lifecycle (business automation pipeline)

1. n8n receives a form submission and calls
   `POST /pipelines/business-automation` with the lead payload, authenticated
   via `X-API-Key`.
2. The orchestrator creates an `AgentContext` with a new `run_id` and runs
   `ResearchAgent → SalesAgent` sequentially.
3. If `SalesAgent` scores the lead ≥ 80, `context.requires_human_approval`
   is set and the pipeline **returns immediately** with status
   `awaiting_approval` — nothing is written to the CRM yet.
4. A human reviews the summary (delivered via Slack in the n8n workflow) and
   calls `POST /pipelines/{run_id}/approve`.
5. On approval, `CRMAgent → EmailAgent → ReportingAgent` run, writing to the
   CRM, sending the follow-up email, and posting a Slack summary.

## Deployment Topology

```mermaid
flowchart TD
    LB[Load Balancer / Reverse Proxy] --> API1[API Container]
    LB --> API2[API Container]
    API1 --> PG[(PostgreSQL)]
    API2 --> PG
    API1 --> Redis[(Redis)]
    API2 --> Redis
    N8N[n8n Container] --> API1
    Ext[External Webhooks] --> LB
```

See [deployment.md](deployment.md) for concrete deployment steps.

# AI Automation Integration Hub

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal)
![LangGraph](https://img.shields.io/badge/LangGraph-agents-purple)
![n8n](https://img.shields.io/badge/n8n-automation-orange)
![Docker](https://img.shields.io/badge/Docker-ready-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)
![License](https://img.shields.io/badge/License-MIT-green)

A unified AI + business-automation platform where LLM-powered agents read, decide,
and act across a company's real application ecosystem — CRM, project management,
communication, calendar, and payments — instead of just one isolated tool.

## Table of Contents

- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Solution](#solution)
- [Key Features](#key-features)
- [Use Cases](#use-cases)
- [System Architecture](#system-architecture)
- [Workflow](#workflow)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Prerequisites](#prerequisites)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Automation Workflow (n8n)](#automation-workflow-n8n)
- [AI Architecture](#ai-architecture)
- [Agent Architecture](#agent-architecture)
- [Database Design](#database-design)
- [Screenshots](#screenshots)
- [Demo Video](#demo-video)
- [Live Demo](#live-demo)
- [Testing](#testing)
- [Security](#security)
- [Error Handling](#error-handling)
- [Monitoring & Observability](#monitoring--observability)
- [Cost Considerations](#cost-considerations)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [Troubleshooting](#troubleshooting)
- [Author](#author)
- [License](#license)

## Project Overview

**AI Automation Integration Hub** is a backend platform that connects an LLM-driven
multi-agent pipeline to 14 real business applications (Slack, Jira, Asana, ClickUp,
Notion, Google Workspace, HubSpot, GoHighLevel, Salesforce, Gmail, Google Calendar,
WhatsApp/Twilio, Stripe, Shopify) through a consistent connector layer, orchestrated
via n8n/Make and exposed through a FastAPI service.

It exists to prove one specific, deliberately chosen capability: **integrating
business ecosystems, not just individual tools.** Most "AI automation" demos wire
one API to one LLM call. This project wires a shared agent pipeline to a whole
stack of business systems with the same reliability, auth, and error-handling
standards applied everywhere.

It is built for AI Automation Engineers, technical recruiters, and business owners
evaluating whether an automation system can be trusted to touch real CRM, task, and
payment data — not just a chatbot demo.

## Business Problem

Businesses run on 6-15 disconnected SaaS tools. Manually keeping a lead's data in
sync across a CRM, a task tracker, a calendar, and a Slack channel — while also
personalizing outreach — is repetitive, error-prone, and does not scale with lead
volume. Point-to-point "connect App A to App B" automations (a single Zap or a
single n8n workflow) solve one link at a time, but don't share a decision-making
layer, so business logic gets duplicated and drifts between workflows.

## Solution

A single FastAPI service exposes an **agent pipeline** (Research → Sales → CRM →
Email → Reporting) plus a **connector registry** covering every downstream app
through one consistent interface (`BaseConnector`). n8n/Make handle triggers,
scheduling, and simple branching, while the Hub owns the AI reasoning, business
rules (e.g., "only auto-push a lead to CRM if score ≥ threshold, else escalate for
human approval"), retries, and audit logging — so every automation workflow reuses
the same tested logic instead of reimplementing it per integration.

## Key Features

- **14 integrated business applications** behind one uniform connector interface
- **Multi-agent AI pipeline** (Research, Sales, CRM, Email, Reporting agents) with
  a human-in-the-loop approval gate for high-value decisions
- **n8n + Make orchestration** for triggers, scheduling, and cross-tool workflows
- **Idempotent webhook handling** with HMAC signature verification (Stripe, Shopify)
- **Consistent retry/backoff policy** applied to every outbound integration call
- **Structured, provider-agnostic error handling** (`IntegrationError`)
- **Audit trail** of every pipeline run and per-agent step in PostgreSQL
- **Health/readiness endpoint** reporting which integrations are actually configured
- **Dockerized**, with CI (lint + test + build) via GitHub Actions

## Use Cases

1. **Inbound lead automation** — a form submission triggers research, qualification,
   CRM entry, a personalized follow-up email, and a Slack summary — with high-score
   leads held for human review before anything is written to the CRM.
2. **Meeting-to-task automation** — a meeting transcript becomes a Notion knowledge
   page, is split into action items, and those items become Asana/Jira tasks with a
   Slack notification, with Google Calendar as the trigger source.
3. **E-commerce/payment operations** — Stripe/Shopify webhooks feed into the same
   agent pipeline for order-related customer communication and reporting.

## System Architecture

```mermaid
flowchart TD
    subgraph Triggers
        A1[Web Form / Webhook]
        A2[Google Calendar Event]
        A3[Stripe / Shopify Webhook]
    end

    subgraph Automation["n8n / Make"]
        B1[Validate & Route]
    end

    subgraph Hub["AI Automation Integration Hub (FastAPI)"]
        C1[API Layer]
        C2[Agent Orchestrator]
        C3[Research Agent]
        C4[Sales Agent]
        C5{Human Approval Gate}
        C6[CRM Agent]
        C7[Email Agent]
        C8[Reporting Agent]
        C9[Connector Registry]
        C10[(PostgreSQL: runs / steps / webhook log)]
    end

    subgraph Integrations["Business Applications"]
        D1[Slack]
        D2[Jira / Asana / ClickUp]
        D3[Notion]
        D4[Google Workspace]
        D5[HubSpot / Salesforce / GoHighLevel]
        D6[Gmail / WhatsApp]
        D7[Stripe / Shopify]
    end

    A1 --> B1 --> C1
    A2 --> B1
    A3 --> C1
    C1 --> C2
    C2 --> C3 --> C4 --> C5
    C5 -->|approved| C6 --> C7 --> C8
    C2 --> C10
    C3 -.LLM call.-> LLM[(Anthropic Claude)]
    C4 -.LLM call.-> LLM
    C6 --> C9
    C7 --> C9
    C8 --> C9
    C9 --> D1
    C9 --> D2
    C9 --> D3
    C9 --> D4
    C9 --> D5
    C9 --> D6
    C9 --> D7
```

## Workflow

**End-to-end (business automation pipeline):**

```text
Trigger (n8n webhook / form submission)
    ↓
Research Agent   — gathers/summarizes lead & company context (LLM)
    ↓
Sales Agent      — qualifies lead, produces a 0-100 score (LLM)
    ↓
[score ≥ 80?] → Human Approval Gate (Slack notification, pipeline pauses)
    ↓ approved
CRM Agent        — writes qualified lead into HubSpot / Salesforce / GHL
    ↓
Email Agent      — drafts + sends personalized follow-up (Gmail)
    ↓
Reporting Agent  — posts run summary to Slack, closes out audit record
```

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI, Pydantic v2, Uvicorn |
| AI | Anthropic Claude (default), OpenAI-compatible client available |
| AI Engineering | LangChain, LangGraph-compatible agent design, structured JSON outputs, tool/connector calling |
| Automation | n8n, Make |
| Database | PostgreSQL (SQLAlchemy async + Alembic), Redis (rate limiting/cache) |
| Integrations | Slack, Jira, Asana, ClickUp, Notion, Google Workspace (Calendar/Gmail), HubSpot, GoHighLevel, Salesforce, WhatsApp (Twilio), Stripe, Shopify |
| Cloud/DevOps | Docker, Docker Compose, GitHub Actions CI |
| Security | JWT auth, API-key auth for service calls, HMAC webhook verification, `.env`-based secrets |
| Monitoring | structlog (structured logging), Sentry-ready, `/health/integrations` status endpoint |

## Project Structure

```text
ai-automation-integration-hub/
├── src/
│   ├── main.py                 # FastAPI app entrypoint
│   ├── core/                   # config, logging, security, retry policy
│   ├── integrations/           # one connector per third-party app + registry
│   ├── agents/                 # Research/Sales/CRM/Email/Reporting agents + orchestrator
│   ├── api/routes/             # health, pipelines, webhooks
│   ├── db/                     # SQLAlchemy models + session
│   └── schemas/                # Pydantic request/response models
├── tests/{unit,integration,e2e}
├── workflows/                  # n8n/Make workflow documentation + exports
├── prompts/                    # versioned system prompts per agent
├── docker/                     # Dockerfile + docker-compose.yml
├── docs/                       # architecture, security, deployment, etc.
├── .github/workflows/ci.yml
├── .env.example
└── requirements.txt
```

## Installation

```bash
git clone https://github.com/sohaggain/ai-automation-integration-hub.git
cd ai-automation-integration-hub
cp .env.example .env        # fill in the credentials you have
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --reload
```

Or with Docker:

```bash
docker compose -f docker/docker-compose.yml up --build
```

API docs (Swagger UI) available at `http://localhost:8000/docs` once running.

## Prerequisites

- Python 3.12+
- PostgreSQL 16 (or Docker)
- Redis (for rate limiting; optional in dev)
- Anthropic API key (for AI agents)
- Credentials for whichever integrations you want active (all connectors are
  optional — the app runs fine with zero integrations configured; each one
  simply reports `is_configured: false`)

## Environment Variables

See [.env.example](.env.example) for the complete list, grouped by:
`App`, `Database`, `Auth`, `LLM Providers`, `Automation Platforms`, and one
block per integration (Slack, Jira, Asana, ClickUp, Notion, Google Workspace,
HubSpot, GoHighLevel, Salesforce, Gmail, WhatsApp, Stripe, Shopify).

No real secrets are stored anywhere in this repository.

## API Documentation

Full endpoint reference: [docs/api.md](docs/api.md)

Quick reference:

| Endpoint | Method | Auth | Purpose |
|---|---|---|---|
| `/health/live` | GET | none | Liveness probe |
| `/health/integrations` | GET | none | Which connectors are configured |
| `/pipelines/business-automation` | POST | API key | Start the lead pipeline |
| `/pipelines/{run_id}/approve` | POST | API key | Resume a pipeline awaiting human approval |
| `/pipelines/{run_id}` | GET | API key | Fetch a pipeline run's status/results |
| `/webhooks/stripe` | POST | HMAC signature | Stripe event ingestion |
| `/webhooks/shopify` | POST | HMAC signature | Shopify event ingestion |
| `/webhooks/n8n` | POST | shared secret | n8n → Hub callback |

## Automation Workflow (n8n)

Documented in full, with error-handling behavior, in
[workflows/README.md](workflows/README.md). Covers both the business
automation trigger workflow and the meeting-to-Notion-to-task workflow.

## AI Architecture

Documented in [docs/ai-architecture.md](docs/ai-architecture.md): model choice,
prompt strategy, structured output enforcement, guardrails, and evaluation approach.

## Agent Architecture

Documented in [docs/agent-architecture.md](docs/agent-architecture.md): agent
roles, shared state object, human-approval gate, and the LangGraph-equivalent
state machine this sequential implementation mirrors.

## Database Design

Documented in [docs/database-schema.md](docs/database-schema.md), including an
ER diagram for `pipeline_runs`, `agent_steps`, `integration_credentials`, and
`webhook_events`.

## Screenshots

Screenshots have not been captured yet. Planned filenames (see
[docs/screenshots](docs/screenshots)):

```text
docs/screenshots/01-api-docs-swagger.png
docs/screenshots/02-pipeline-run-response.png
docs/screenshots/03-slack-notification.png
docs/screenshots/04-n8n-workflow.png
docs/screenshots/05-database-runs-table.png
docs/screenshots/06-health-integrations.png
```

## Demo Video

Demo video will be added after implementation.

## Live Demo

Live demo: Not publicly deployed yet.

## Testing

```bash
pytest                          # run all tests
pytest --cov=src                # with coverage
pytest tests/unit                # unit only
pytest tests/e2e                 # end-to-end pipeline test (LLM calls mocked)
```

See [docs/testing.md](docs/testing.md) for the full test strategy.

## Security

See [docs/security.md](docs/security.md). Highlights: fail-closed connectors
(no credentials = disabled, never a crash), HMAC-verified webhooks, internal
API-key auth on pipeline endpoints, secrets never logged, prompt-injection
awareness in agent prompts.

## Error Handling

Every connector call goes through a shared retry policy (`src/core/retry.py`)
with exponential backoff on timeouts/connection errors, and raises a single
`IntegrationError` type so calling code doesn't need provider-specific
exception handling. Agent failures are isolated per step (`safe_run`) so one
failing agent doesn't crash the whole pipeline — it's recorded in
`context.errors` and surfaced in the Reporting Agent's summary.

## Monitoring & Observability

Structured JSON logs (via `structlog`) in production, human-readable console
logs in development. `/health/integrations` gives a live view of which
connectors are usable. Sentry integration is wired but optional
(`SENTRY_DSN`). Token usage/cost tracking is a documented future improvement
(see [docs/cost-analysis.md](docs/cost-analysis.md)).

## Cost Considerations

See [docs/cost-analysis.md](docs/cost-analysis.md) for a breakdown of LLM
cost drivers, API rate-limit considerations per integration, and
infrastructure cost categories. No fabricated benchmark numbers are included.

## Limitations

- In-memory pipeline run store in the reference implementation (`_RUN_STORE`)
  — production deployment should persist runs via the provided SQLAlchemy
  models instead.
- OAuth flows for Google Workspace and Salesforce assume a refresh
  token/security token already obtained manually; no OAuth consent UI is
  included.
- No multi-tenant credential isolation yet — one set of integration
  credentials per deployment.
- LLM outputs are only as reliable as the structured-JSON parsing in
  `agents/llm_client.py`; no output-validation retry loop is implemented yet.

## Future Improvements

- Swap the sequential orchestrator for a LangGraph `StateGraph` with
  conditional edges (documented equivalent already in
  `docs/agent-architecture.md`)
- Persist pipeline runs to PostgreSQL instead of the in-memory store
- Add per-tenant credential storage (encrypted at rest)
- Add token-usage/cost tracking per pipeline run
- Add a retrieval layer (RAG) for company-specific knowledge in the Research Agent
- Add OAuth consent flows for Google Workspace and Salesforce

## Troubleshooting

See [docs/troubleshooting.md](docs/troubleshooting.md) for common setup and
integration issues.

## Author

**Sohag Gain**
AI Automation Engineer | AI Agent Engineer | AI Solutions Builder | Entrepreneur

- Website: https://sohaggain.com
- GitHub: https://github.com/sohaggain
- LinkedIn: https://www.linkedin.com/in/sohaggain/
- Email: sohaggain650@gmail.com

## License

MIT License — see [LICENSE](LICENSE). Free to use, modify, and learn from,
with attribution appreciated.

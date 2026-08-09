# Setup Guide

## 1. Clone and configure

```bash
git clone https://github.com/sohaggain/ai-automation-integration-hub.git
cd ai-automation-integration-hub
cp .env.example .env
```

Fill in `.env` with the credentials for whichever integrations you plan to use.
**You do not need every credential** — every connector reports
`is_configured: false` gracefully if its variables are missing, and the app
runs fine with zero integrations configured (useful for local development of
the agent logic alone).

## 2. Local Python setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Database

Using Docker (recommended):

```bash
docker compose -f docker/docker-compose.yml up -d postgres redis
```

Or point `DATABASE_URL` in `.env` at an existing PostgreSQL 16 instance.

Run migrations (once Alembic migrations are generated for your schema version):

```bash
bash scripts/run_migrations.sh
```

## 4. Run the API

```bash
uvicorn src.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive Swagger docs, and
`http://localhost:8000/health/integrations` to confirm which connectors are active.

## 5. (Optional) Run n8n locally

```bash
docker compose -f docker/docker-compose.yml up -d n8n
```

n8n will be available at `http://localhost:5678`. Import workflow definitions
from `workflows/exports/` once added, and configure credentials directly in
n8n's credential store (never in workflow JSON).

## 6. Obtaining integration credentials

| Integration | Where to get credentials |
|---|---|
| Slack | Create a Slack App → Bot Token Scopes → install to workspace |
| Jira | Atlassian account → API tokens (id.atlassian.com) |
| Asana | Asana → Developer Console → Personal Access Token |
| ClickUp | ClickUp → Settings → Apps → API Token |
| Notion | Notion → Integrations → New Integration → share target database with it |
| Google Workspace | Google Cloud Console → OAuth Client → obtain a refresh token via the OAuth consent flow (one-time, manual) |
| HubSpot | HubSpot → Private Apps → generate access token |
| GoHighLevel | GHL → Settings → API Keys |
| Salesforce | Salesforce → Setup → App Manager → Connected App (Client ID/Secret) + Reset Security Token |
| Twilio (WhatsApp) | Twilio Console → WhatsApp Sandbox or approved sender |
| Stripe | Stripe Dashboard → Developers → API Keys + Webhook signing secret |
| Shopify | Shopify Admin → Apps → Develop apps → Admin API access token |

## Verifying setup

```bash
curl http://localhost:8000/health/live
curl http://localhost:8000/health/integrations
```

# Database Schema

## ER Diagram

```mermaid
erDiagram
    PIPELINE_RUNS ||--o{ AGENT_STEPS : contains
    PIPELINE_RUNS {
        string id PK
        string pipeline_name
        string status
        json input_data
        json result_data
        text error_message
        datetime created_at
        datetime updated_at
    }
    AGENT_STEPS {
        string id PK
        string run_id FK
        string agent_name
        string status
        json output
        int duration_ms
        datetime created_at
    }
    INTEGRATION_CREDENTIALS {
        string id PK
        string provider
        bool is_active
        datetime last_verified_at
        datetime created_at
    }
    WEBHOOK_EVENTS {
        string id PK
        string source
        string event_id UK
        json payload
        bool processed
        datetime created_at
    }
```

## Table Notes

### `pipeline_runs`
One row per pipeline execution. `status` moves through
`running → awaiting_approval → completed` (or `failed`). `input_data` and
`result_data` are JSON columns — this keeps the schema stable even as agent
output shapes evolve, at the cost of not being queryable via SQL `WHERE`
clauses on nested fields (acceptable tradeoff at current scale; would move to
typed columns or a JSONB + GIN index if query patterns demanded it).

### `agent_steps`
One row per agent per run — powers the audit trail described in the README
and lets a failed step be pinpointed without re-running the whole pipeline.

### `integration_credentials`
Metadata only — **never stores raw secrets**. Tracks which providers are
active and when they were last verified, for an admin-facing "integration
health" view (beyond the current `/health/integrations` live check).

### `webhook_events`
`event_id` has a unique constraint — this is the idempotency mechanism for
inbound webhooks. Before processing a Stripe/Shopify event, the handler
checks whether that `event_id` already exists; if so, it's a retry/duplicate
delivery and is skipped.

## Indexes (recommended, to be added via Alembic migration)

```sql
CREATE INDEX idx_pipeline_runs_status ON pipeline_runs(status);
CREATE INDEX idx_agent_steps_run_id ON agent_steps(run_id);
CREATE UNIQUE INDEX idx_webhook_events_event_id ON webhook_events(event_id);
```

## Important Queries

```sql
-- All runs currently awaiting human approval
SELECT id, pipeline_name, created_at FROM pipeline_runs WHERE status = 'awaiting_approval';

-- Failure rate per agent over the last 7 days
SELECT agent_name, status, COUNT(*) 
FROM agent_steps
WHERE created_at > NOW() - INTERVAL '7 days'
GROUP BY agent_name, status;

-- Which integrations have never been verified
SELECT provider FROM integration_credentials WHERE last_verified_at IS NULL;
```

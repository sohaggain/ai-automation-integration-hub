# Automation Workflows (n8n / Make)

This directory documents the automation workflows that orchestrate calls to the
Integration Hub API alongside native n8n nodes. Actual n8n workflow exports
(`.json`) should be added here **after credentials have been stripped** —
n8n exports credentials by reference (ID only) by default, but always verify
before committing.

## Workflow 1 — Business Automation Trigger (n8n)

```text
Webhook Trigger (new lead form submission)
    ↓
Validate Input (n8n Function node — required fields present)
    ↓
HTTP Request → POST /pipelines/business-automation (Integration Hub API)
    ↓
IF requires_human_approval == true
    ↓ yes                              ↓ no
Slack: notify sales lead for review    (pipeline already completed downstream)
    ↓
Wait for manual n8n resume / external approval webhook
    ↓
HTTP Request → POST /pipelines/{run_id}/approve
    ↓
Log result to PostgreSQL (n8n Postgres node)
```

**Error workflow:** n8n's built-in "Error Trigger" node is attached to this
workflow and posts failures to a dedicated `#automation-alerts` Slack channel,
including the failed node name and the last HTTP response body.

## Workflow 2 — AI Notion Knowledge & Task System (n8n)

```text
Trigger: Google Calendar event ends (meeting) OR manual Webhook
    ↓
Fetch meeting transcript/notes (Google Drive / manual input)
    ↓
HTTP Request → LLM extraction endpoint (uses prompts/extraction_prompt.txt)
    ↓
Notion: Create Page (meeting summary)
    ↓
Split Out: action_items[]
    ↓
FOR EACH action item:
    ↓
    IF owner specified → Asana: Create Task (assignee mapped from owner)
    ELSE → Jira: Create Task (unassigned, backlog)
    ↓
Slack: Post summary + task links to team channel
```

**Idempotency:** the calendar-event ID is stored as the n8n execution's
external key; duplicate webhook deliveries for the same event are skipped
using an n8n "NoOp if already processed" check against the `webhook_events`
table exposed via the Hub's Postgres connection.

## Credentials in n8n

- All third-party credentials (Slack token, Notion key, Asana token, etc.) are
  stored in n8n's built-in credential store, never inline in node parameters.
- The Hub itself only needs **one** credential from n8n's perspective: the
  `INTERNAL_API_KEY` used in the `X-API-Key` header for HTTP Request nodes.
- The Hub calls back into n8n (via `N8NConnector.trigger_webhook`) using a
  shared `N8N_WEBHOOK_SECRET`, verified in `src/api/routes/webhooks.py`.

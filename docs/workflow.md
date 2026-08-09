# Detailed Workflow

## Business Automation Pipeline — Step by Step

1. **Trigger**: n8n webhook receives a lead submission (web form, ad platform
   lead form, or manual entry) and performs basic field validation.
2. **API call**: n8n's HTTP Request node calls
   `POST /pipelines/business-automation` with the lead payload and the
   `X-API-Key` header.
3. **Research Agent**: calls the LLM with the lead's raw info, returns a
   structured summary (`summary`, `industry`, `key_facts`, `confidence`).
   No fabricated facts — low-confidence findings are flagged, not padded.
4. **Sales Agent**: calls the LLM with the research output, returns
   `qualified`, `score` (0-100), `reasoning`, `recommended_action`.
5. **Decision point**: if `score >= 80`, `requires_human_approval = True` and
   the pipeline **stops here**, returning `status: awaiting_approval`.
6. **Human review** (outside the Hub, via n8n → Slack): a sales rep sees the
   research + score + reasoning and decides to approve or reject.
7. **Resume**: `POST /pipelines/{run_id}/approve` continues the pipeline.
8. **CRM Agent**: if qualified, writes a Contact (and optionally a Deal) to
   the configured CRM (HubSpot by default, Salesforce/GHL supported).
9. **Email Agent**: LLM drafts a short, personalized follow-up based on the
   Sales Agent's `recommended_action`; sent via Gmail connector.
10. **Reporting Agent**: compiles a summary of every step (including any
    errors) and posts it to Slack; the pipeline run is marked `completed`.

## AI Notion Knowledge & Task System — Step by Step

1. **Trigger**: Google Calendar event ends, or a meeting transcript is
   manually submitted via webhook.
2. **AI Summary**: transcript is sent through the extraction prompt
   (`prompts/extraction_prompt.txt`), returning a summary + structured
   `action_items` list (task, owner, due_date — only items explicitly
   present in the transcript, no inference of unstated details).
3. **Notion Page**: summary is written to the configured Notion database via
   `NotionConnector.create_page`.
4. **Task creation**: each action item becomes a task — Asana if an owner is
   specified (owner mapped to an Asana user), Jira backlog item if
   unassigned.
5. **Slack Notification**: summary + task links posted to the team channel.

## Error Handling Across Both Workflows

- Any connector failure raises `IntegrationError`, which is caught by
  `BaseAgent.safe_run` (or the equivalent n8n Error Trigger node) and logged
  — it does not silently fail or crash the whole workflow.
- Duplicate trigger deliveries (e.g. a webhook retried by the sending
  platform) are deduplicated using `webhook_events.event_id` (business
  automation) or the calendar event ID (Notion workflow).

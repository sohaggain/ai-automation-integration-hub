# Cost Analysis

No fabricated benchmark numbers are included here — costs depend entirely on
usage volume, chosen model, and which integrations are active. This document
explains the cost **drivers** so they can be estimated for a specific deployment.

## LLM Costs

Each business-automation pipeline run makes **2-3 LLM calls**:
1. Research Agent (structured JSON output, ~500-800 max tokens)
2. Sales Agent (structured JSON output, ~300-500 max tokens)
3. Email Agent (plain text draft, only if the lead is qualified)

Cost per run = (input tokens + output tokens across these calls) × the
per-token rate of the configured model (see Anthropic's current pricing
page for `claude-sonnet-4-6` — pricing is not reproduced here since it
changes independently of this repository and should always be checked live).

**To estimate your own cost**: multiply expected leads/month × ~3 LLM calls ×
average tokens per call (loggable via the Anthropic API response's usage
field — capturing this per-run is a documented monitoring improvement) × the
current per-token rate.

## Third-Party API Costs

Most integrations used here (Slack, Notion, Asana, Jira, HubSpot free tier,
Gmail API) have **no per-call cost** at the volumes a single business would
generate, but are subject to **rate limits**, not billing, at scale — see
each provider's API documentation for current limits.

Paid-by-usage services to budget for explicitly:
- **Twilio (WhatsApp)** — per-message cost, varies by country/conversation type
- **Stripe** — percentage + fixed fee per transaction (unrelated to this Hub's automation, but relevant if webhook volume implies transaction volume)
- **Salesforce/HubSpot paid tiers** — API call limits are higher on paid plans; free tiers may throttle high-volume automation

## Infrastructure Costs

| Component | Cost driver |
|---|---|
| API compute (ECS Fargate / EC2) | vCPU-hours, scales with concurrent pipeline runs |
| RDS PostgreSQL | Instance size + storage; low at this schema's row sizes |
| ElastiCache Redis | Small instance sufficient for rate-limiting use case |
| n8n hosting | Self-hosted (EC2/ECS) or n8n Cloud subscription |
| Data transfer | Outbound calls to ~14 third-party APIs — negligible unless payloads are large |

## Automation Platform Costs

- **n8n**: free if self-hosted; n8n Cloud has tiered subscription pricing
- **Make**: usage-based "operations" pricing if used instead of/alongside n8n

## Cost Control Recommendations

- Set `max_tokens` conservatively per agent (already done — see each agent's
  `complete_structured` call) to bound worst-case LLM spend per run
- The human-approval gate for high-value leads also naturally limits
  downstream email-sending volume to genuinely qualified leads
- Add per-run token/cost logging (documented in [monitoring.md](monitoring.md))
  before scaling to high lead volumes, so real cost-per-lead can be measured
  rather than estimated

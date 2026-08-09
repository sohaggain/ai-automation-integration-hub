# Monitoring & Observability

## Logging

Structured logging via `structlog` (`src/core/logging.py`):
- **Development**: human-readable console output
- **Production** (`APP_ENV=production`): JSON logs, suitable for ingestion by
  CloudWatch Logs, Datadog, or any JSON-aware log pipeline

Every integration call logs `provider`, `method`, `path` on request, and
`status_code` + truncated body on error — enough to debug a failed
integration without needing to reproduce locally.

## Key Log Events

| Event | Meaning |
|---|---|
| `agent.start` / `agent.success` / `agent.failed` | Per-agent execution lifecycle |
| `integration.request` / `integration.error` | Every outbound connector call |
| `orchestrator.awaiting_approval` | Pipeline paused for human review |
| `webhook.received` | Inbound webhook accepted (post-signature-verification) |

## Health Endpoints

- `GET /health/live` — process liveness (used by Docker/ALB health checks)
- `GET /health/integrations` — which connectors currently have valid config

## Error Tracking

`SENTRY_DSN` is wired into dependencies (`sentry-sdk[fastapi]` in
`requirements.txt`) but Sentry initialization itself is a documented next
step (not yet called in `main.py`) — included in Future Improvements.

## Metrics (planned, not yet implemented)

The following are documented as future improvements rather than claimed as
built:
- Token usage and estimated cost per pipeline run (captured from the
  Anthropic API response and stored on `agent_steps`)
- Pipeline success/failure rate dashboard (derived from `pipeline_runs.status`)
- P50/P95 latency per agent (derived from `agent_steps.duration_ms`, which
  the schema already supports — population of this field in `BaseAgent` is
  the remaining work)
- Integration-specific error rate alerting (e.g. alert if a single connector's
  error rate exceeds a threshold over 15 minutes)

## Tracing

`OTEL_EXPORTER_OTLP_ENDPOINT` is present in configuration for future
OpenTelemetry integration — distributed tracing across the API → agent →
connector call chain is not yet instrumented.

# MCP Architecture

## Status: Not yet implemented in this project

This project's integrations are implemented as direct REST API connectors
(`src/integrations/`) rather than MCP servers/clients, because the target
platforms (Slack, HubSpot, Stripe, etc.) are consumed as **backend service
integrations**, not as tools exposed to an interactive AI assistant session —
MCP's primary use case.

## Where MCP would fit

If this hub were extended to let an interactive AI assistant (e.g. Claude in
an IDE or chat client) directly query pipeline state or trigger automations
on a user's behalf, the natural integration point would be:

- **MCP Server**: expose a subset of Hub capabilities as MCP tools/resources
  — e.g. a `get_pipeline_run` resource and a `start_business_automation` tool
  — so an assistant could report on or trigger pipelines conversationally.
- **MCP Client**: the Hub itself could act as an MCP client to call
  MCP-native tools (e.g. a company's internal MCP-exposed data warehouse)
  from within the Research Agent, rather than a bespoke REST connector.

## Planned interface (future work)

```text
MCP Server: automation-hub-mcp
Tools:
  - start_business_automation(lead: LeadInput) -> PipelineRunResponse
  - get_pipeline_run(run_id: str) -> PipelineRunResponse
  - approve_pipeline_run(run_id: str, approved: bool) -> PipelineRunResponse
Resources:
  - pipeline-runs/{run_id}  (read-only run status/results)
Authentication:
  - Same INTERNAL_API_KEY scheme as the REST API, passed via MCP server config
Security:
  - Tools that write to real business systems (CRM, email) require the same
    human-approval gate as the REST pipeline — MCP does not bypass it
```

This is intentionally scoped as a documented extension point rather than
implemented code, to avoid overstating the current capability of the project.

# Interview Preparation

## Project-Specific Questions

**1. Why does the pipeline stop for human approval instead of always acting autonomously?**
High-value decisions (writing to a CRM, sending outbound email) carry real
business and reputational risk if the AI misjudges a lead. A score ≥ 80
threshold routes those cases to a human reviewer via Slack before anything
external happens — the AI accelerates judgment, it doesn't replace it for
consequential actions.

**2. Why is there a single `BaseConnector` interface instead of calling each API directly from the agents?**
It decouples "what the agent decides" from "how we talk to Slack/HubSpot/etc."
Every connector shares retry logic, error typing (`IntegrationError`), and a
consistent `is_configured()` check — adding a 15th integration means adding
one file, not touching agent code.

**3. What happens if the LLM returns malformed JSON?**
`complete_structured()` strips markdown fences defensively, then attempts
`json.loads`. If that fails, it's logged with the raw output and the
exception propagates up to `BaseAgent.safe_run`, which catches it, records it
in `context.errors`, and lets the pipeline continue with whatever prior
results exist rather than crashing.

**4. How do you prevent duplicate pipeline runs from a retried webhook?**
The `webhook_events` table has a unique constraint on the provider's
`event_id`; before processing, the handler checks whether that ID was
already recorded. (Full wiring of this check into the webhook routes is
listed as a near-term TODO in the code comments — the schema and idempotency
strategy are in place.)

**5. Why sequential Python instead of LangGraph from the start?**
Predictability and simplicity for a v1 with a fixed pipeline order. The node
functions (`BaseAgent.safe_run`) are already shaped to be a drop-in
LangGraph `StateGraph` — documented in `docs/agent-architecture.md` — so
migrating for checkpointing/visual inspection is additive, not a rewrite.

**6. How is a lead's data kept private from unrelated integrations?**
Each agent only receives the subset of `AgentContext` it needs; connectors
are stateless and only see what a specific agent method passes them (e.g.
`CRMAgent` passes only CRM-relevant fields to `create_contact`).

**7. Why JSON columns for `input_data`/`result_data` instead of a fully normalized schema?**
Agent output shapes evolve as prompts change; JSON columns keep the schema
stable without an Alembic migration every time a prompt's output fields
change. Tradeoff: less efficient ad-hoc SQL querying on nested fields — a
documented, accepted tradeoff at current scale.

**8. What's the actual cost per lead processed?**
Not measured yet — see `docs/cost-analysis.md`. Token usage per run isn't
currently logged; that's an explicit near-term addition before scaling
volume, rather than a guessed number.

**9. How would you add a 15th integration (say, Pipedrive)?**
Create `src/integrations/pipedrive.py` implementing `BaseConnector`
(`is_configured`, `_headers`, and the relevant methods), add it to
`CONNECTOR_REGISTRY` in `registry.py`, add its env vars to `.env.example`.
No agent or API code changes required.

**10. What's the biggest limitation of the current implementation?**
The in-memory `_RUN_STORE` in `pipelines.py` — pipeline state doesn't
survive a process restart. The SQLAlchemy models for persisting runs already
exist; wiring the API routes to use them instead of the dict is the next
concrete step before this could run in production.

## Architecture Questions

- Why FastAPI over Flask/Django for this use case?
- How would you scale this to handle 10,000 leads/day?
- Why PostgreSQL over a NoSQL store for pipeline run data?
- How does the retry/backoff policy avoid hammering a rate-limited API?
- What's the tradeoff of the connector registry pattern vs. dependency injection?
- How would you version the API if `/pipelines/business-automation`'s request shape changed?
- Why does `BaseConnector.__init__` create an `httpx.AsyncClient` per instance rather than sharing one globally?
- How would you support multiple tenants (different companies) with different integration credentials?
- What would change if this needed to process leads in near-real-time (sub-second) vs. the current async/queued style?
- How do you decide what belongs in `core/` vs `agents/` vs `integrations/`?

## AI/Automation Questions

- Why give the LLM structured-JSON output requirements instead of parsing free text?
- How do you keep the Research Agent from hallucinating company facts?
- Why not let the LLM directly call connector tools (function calling)?
- How would you detect prompt injection from a scraped web page fed into Research Agent?
- What would an evaluation set for the Sales Agent's scoring look like?
- How do you handle a lead whose language the LLM doesn't map cleanly to English fields?
- Why max_tokens limits per agent, and how were they chosen?
- How would you A/B test two different Sales Agent prompts safely?
- What's the failure mode if Anthropic's API has an outage?
- How would memory/RAG improve the Research Agent, and what would you retrieve?

## Security Questions

- Walk through exactly how a Stripe webhook is verified before being trusted.
- Why `hmac.compare_digest` instead of `==` for signature comparison?
- Where do secrets live in this system, and what's never allowed to log them?
- What happens if `INTERNAL_API_KEY` leaks — what's the blast radius?
- How would you add per-tenant credential isolation without a major rewrite?

## Failure / Scalability Questions

- What happens if the CRM Agent succeeds but the Email Agent fails?
- How would you handle Stripe rate-limiting the Hub during a traffic spike?
- What's your strategy for zero-downtime deploys with in-flight pipeline runs?
- How would you shard/partition `pipeline_runs` if it grew to 100M rows?
- If n8n goes down, what happens to in-flight automations, and how do you recover?

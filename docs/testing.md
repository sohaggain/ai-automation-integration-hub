# Testing Strategy

## Levels of testing

| Level | Location | What it covers |
|---|---|---|
| Unit | `tests/unit/` | Connector `is_configured()` logic, webhook signature verification, rate limiter |
| Integration | `tests/integration/` | FastAPI routes via `TestClient` — auth enforcement, health endpoints |
| End-to-end | `tests/e2e/` | Full agent pipeline (Research → Sales → CRM → Email → Reporting) with LLM and connector calls mocked |

## Running tests

```bash
pytest                        # everything
pytest tests/unit -v          # unit only, verbose
pytest --cov=src --cov-report=term-missing   # with coverage report
```

## AI-specific testing approach

Because LLM output is non-deterministic, agent tests **mock the LLM client**
(`complete_structured`) rather than calling the real API — this keeps tests
fast, free, and deterministic while still exercising the full pipeline
control flow (including the human-approval branching logic).

For evaluating actual prompt quality (not covered by unit tests), the
recommended approach — documented as a future improvement — is a small offline
eval set: a CSV of sample leads with expected `qualified`/`score` ranges, run
against the real model periodically to catch prompt regressions.

## What is NOT yet tested

- Real API calls to third-party integrations (would require live credentials
  and would be flaky/costly in CI) — connectors are tested for
  configuration-detection logic only, not live request/response handling.
- Load/performance testing has not been performed — no benchmark numbers are
  claimed anywhere in this repo.

## Example commands for manual API testing

```bash
# Health check
curl http://localhost:8000/health/live

# Trigger pipeline (requires INTERNAL_API_KEY set in .env)
curl -X POST http://localhost:8000/pipelines/business-automation \
  -H "X-API-Key: $INTERNAL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Jane","last_name":"Doe","email":"jane@example.com","company":"Acme"}'
```

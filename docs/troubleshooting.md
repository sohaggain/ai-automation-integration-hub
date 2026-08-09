# Troubleshooting

## "401 Unauthorized" on `/pipelines/*`

Cause: missing or incorrect `X-API-Key` header.
Fix: confirm `INTERNAL_API_KEY` is set in `.env` and matches the header value
you're sending.

## `/health/integrations` shows everything as `false`

Cause: no `.env` file, or it wasn't loaded.
Fix: confirm `.env` exists (copied from `.env.example`) and the app was
started from the project root so `pydantic-settings` can find it.

## `IntegrationError: Connector is not configured`

Cause: you're calling a connector method whose required env vars are missing.
Fix: check the specific `is_configured()` method in
`src/integrations/<provider>.py` for the exact variables required, and set
them in `.env`.

## LLM calls fail with `RuntimeError: ANTHROPIC_API_KEY is not configured`

Fix: set `ANTHROPIC_API_KEY` in `.env`. The Research/Sales/Email agents all
depend on this.

## Pipeline stuck at `awaiting_approval`

This is expected behavior for leads scoring ≥ 80 — it's a deliberate human
review gate, not a bug. Call `POST /pipelines/{run_id}/approve` with
`"approved": true` to continue, or `false` to reject and stop.

## Docker container fails healthcheck

Check container logs: `docker compose -f docker/docker-compose.yml logs api`.
Common cause: `DATABASE_URL` pointing at a host unreachable from inside the
container (use the service name `postgres`, not `localhost`, in Docker Compose).

## `pytest` fails with async-related errors

Confirm `pytest-asyncio` is installed and `pytest.ini` sets
`asyncio_mode = auto` (already configured in this repo).

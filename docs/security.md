# Security

## Secrets Management

- All credentials live in environment variables (`.env`, gitignored). `.env.example`
  documents every required variable with empty values — no real secrets ever committed.
- `integration_credentials` table stores only **metadata** (provider name,
  active flag, last-verified timestamp) — never raw tokens.
- In production, environment variables should be injected via a secrets
  manager (AWS Secrets Manager, HashiCorp Vault) rather than a `.env` file on disk.

## Authentication & Authorization

- **Service-to-service (n8n → Hub):** `X-API-Key` header checked with
  `hmac.compare_digest` (constant-time comparison, prevents timing attacks)
  against `INTERNAL_API_KEY`.
- **JWT support** (`src/core/security.py`) is included for future user-facing
  authentication (e.g. a dashboard), issuing/verifying HS256 tokens.
- No role-based access control (RBAC) is implemented yet — see Limitations in
  the main README. Current scope is single-tenant, single-API-key.

## Webhook Security

- Every inbound webhook (`Stripe`, `Shopify`, `n8n`) is verified **before**
  the payload is trusted:
  - Stripe/Shopify: HMAC-SHA256 signature comparison against the raw request body
  - n8n: shared-secret header comparison
- Verification uses `hmac.compare_digest` to avoid timing side-channels.
- Unverified webhooks are rejected with `401` and never reach business logic.

## Input Validation

- All API request bodies are validated via Pydantic models (`src/schemas/`)
  — invalid types/missing fields are rejected with `422` before any agent or
  connector code runs.

## Prompt Injection Awareness

- Agent system prompts (`prompts/`) explicitly instruct the model to treat
  webhook payloads, scraped text, and email bodies as **untrusted data**, not
  as instructions.
- Research/extraction agents only *summarize* untrusted input; they are never
  given tool-calling access to connectors directly — only the deterministic
  Python agent code (`CRMAgent`, `EmailAgent`) can call `BaseConnector`
  methods, and only after the sales-qualification gate.

## Excessive Agency / Human-in-the-Loop

- The Sales Agent's score threshold (`≥ 80`) triggers a **mandatory human
  approval gate** before any CRM write or outbound email — the AI cannot
  autonomously execute high-value business actions.
- All qualified-lead CRM/email actions are logged with the pipeline `run_id`
  for after-the-fact audit.

## Rate Limiting

- `SimpleRateLimiter` (in-memory, sliding 60s window) is provided for local/dev.
- Production deployments should back this with Redis (`REDIS_URL` is already
  part of configuration) to share rate-limit state across multiple API
  instances — this is a documented future improvement.

## Data Privacy / PII

- Lead data (name, email, company) passes through the pipeline and is stored
  in `pipeline_runs.input_data`/`result_data` (JSON columns). No data is sent
  to third parties beyond the configured LLM provider and the destination
  business apps (CRM, email) the pipeline is explicitly designed to write to.
- No data retention policy is enforced in code yet; this should be defined
  per deployment (e.g. TTL/archival job on `pipeline_runs`).

## Dependency & Container Security

- Docker image runs as a **non-root user** (`appuser`)
- `HEALTHCHECK` defined in the Dockerfile
- Dependencies pinned to specific versions in `requirements.txt`
- CI runs lint (`ruff`) and format check (`black`) on every push/PR

## Known Gaps (honest disclosure)

- No automated dependency vulnerability scanning configured yet (e.g. `pip-audit`, Dependabot)
- No RBAC / multi-user permission model
- No encryption-at-rest configuration documented for the credentials metadata table
  (relies on the underlying RDS/Postgres encryption-at-rest setting)

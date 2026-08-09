# Deployment Guide

## Current maturity level: **Development / Prototype**

This project is documented and structured for production deployment, but has
**not** been deployed to a live environment yet. The steps below describe the
intended deployment path.

## Docker (single host)

```bash
docker compose -f docker/docker-compose.yml up --build -d
```

This starts the API, PostgreSQL, Redis, and (optionally) n8n on one host.
Suitable for a demo/staging environment, not for production traffic.

## Production-oriented architecture (AWS)

For a production deployment, the recommended target architecture is:

```mermaid
flowchart TD
    Users[n8n / External Webhooks] --> APIGW[API Gateway / ALB]
    APIGW --> ECS[ECS Fargate: API containers]
    ECS --> RDS[(RDS PostgreSQL)]
    ECS --> ElastiCache[(ElastiCache Redis)]
    ECS --> SecretsManager[AWS Secrets Manager]
    ECS --> CloudWatch[CloudWatch Logs/Metrics]
    N8NHost[n8n — ECS or EC2] --> APIGW
```

- **ECS Fargate** — run the API container without managing servers; scale on CPU/req count
- **RDS PostgreSQL** — managed database, automated backups
- **ElastiCache Redis** — managed rate-limiting/cache store
- **AWS Secrets Manager** — replaces `.env` in production; injected as ECS task environment
- **CloudWatch** — log aggregation and alarms (see [monitoring.md](monitoring.md))
- **Application Load Balancer** — TLS termination + health checks against `/health/live`

## Health checks

- Liveness: `GET /health/live` (used by the Docker `HEALTHCHECK` and ALB target group)
- Readiness for integrations: `GET /health/integrations`

## Zero-downtime deploys

- Run at least 2 API tasks behind the load balancer
- Use ECS rolling deployments with the health check above as the deployment gate
- Database migrations (Alembic) run as a separate one-off task **before** the
  new API revision receives traffic

## Restart strategy

- `docker/docker-compose.yml` uses `restart: unless-stopped` for local/staging
- In ECS, task definitions specify a restart policy via the service's desired
  count and health-check-triggered replacement

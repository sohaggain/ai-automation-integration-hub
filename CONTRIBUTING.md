# Contributing Guide

This is currently a solo portfolio project maintained by Sohag Gain, but it is
built to professional open-source standards so it can accept contributions.

## Development Setup

1. Fork and clone the repository
2. Create a virtual environment: `python -m venv .venv && source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in local values
5. Run the app: `uvicorn src.main:app --reload`

## Branch Strategy

- `main` — stable, deployable branch
- `feature/*` — new features
- `fix/*` — bug fixes
- `docs/*` — documentation-only changes

## Commit Convention

This project follows [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add HubSpot connector
fix: correct retry backoff in n8n client
docs: update architecture diagram
test: add unit tests for CRM agent
```

## Pull Request Checklist

- [ ] Code follows existing module structure
- [ ] New integrations implement the `BaseConnector` interface
- [ ] Tests added/updated and passing (`pytest`)
- [ ] No secrets or credentials committed
- [ ] Documentation updated if behavior changed

## Code Style

- Python: `black`, `ruff`, type hints required on public functions
- Commit only through pre-commit hooks where configured

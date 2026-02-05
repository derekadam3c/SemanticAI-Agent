# [PROJECT_NAME] Tech Stack

> **See also**: [Constitution](constitution.md) for project principles and governance.

## Tech Stack

### Languages

- Python 3.11 (primary)

### Frameworks

- FastAPI (optional HTTP API)
- Typer (CLI)

### Libraries

- pandas, pyarrow (data processing)
- SQLAlchemy (schema introspection)
- pydantic (data validation)
- azure-identity, azure-keyvault-secrets (auth & secrets)
- requests (HTTP client)
- rich, structlog (logging & CLI experience)

## Infrastructure

### Hosting

- Container-based (Docker), run in Azure Foundry agents or GitHub Actions for CI.

### Cloud Provider

- Azure (Preferred) — Fabric workspaces and Azure services.

### Database

- Not required for initial MVP; artifacts stored in Azure Blob Storage or git-backed artifact registry.

## Deployment

### CI/CD Pipeline

- GitHub Actions (example workflows provided in `.github/workflows/`)

### Deployment Strategy

- Dry-run in PRs, staging auto-deploys, production behind approval gates (manual/GitHub approval).

### Environments

- Development (local), Staging, Production

# Azure DevOps Repository Governance

V1.0 is a read-only repository governance dashboard.

## Quick start

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Open http://localhost:3000.

## Services

- Frontend: http://localhost:3000
- Governance API: http://localhost:8001/docs
- Integration API: http://localhost:8002/docs

Mock mode is the default. Azure mode requires `AZURE_DEVOPS_ORG_URL`, `AZURE_DEVOPS_PROJECT`, and `AZURE_DEVOPS_PAT` in the integration service environment.

See [docs/README.md](docs/README.md) for details.

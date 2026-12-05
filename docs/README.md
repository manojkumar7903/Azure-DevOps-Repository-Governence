# Azure DevOps Repository Governance V1.0

V1.0 provides read-only repository inventory and governance assessment for Azure DevOps.

## Run with Docker

1. Copy `.env.example` to `.env` and choose `APP_MODE=mock` or `azure`.
2. For Azure mode, set `AZURE_DEVOPS_ORG_URL`, `AZURE_DEVOPS_PROJECT`, and `AZURE_DEVOPS_PAT`.
3. Run `docker compose up --build`.
4. Open http://localhost:3000.

## Ports

- Frontend: 3000
- Governance: 8001
- Integration: 8002

## API

Both services expose `/api/v1/health`. Governance is read-only; no POST, PUT, PATCH, or DELETE mutation endpoints are provided.

## Security

PAT credentials are environment-only. They are never written to SQLite or included in API responses.

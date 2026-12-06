# Azure DevOps Repository Governance V1.0

V1.0 provides read-only repository inventory and governance assessment for Azure DevOps.

## Run with Docker

1. Copy `.env.example` to `.env`. The default Docker mode is mock; set `APP_MODE=azure` explicitly for live Azure DevOps access.
2. Set `AZURE_DEVOPS_ORG_URL` and `AZURE_DEVOPS_PAT`. Leave `AZURE_DEVOPS_PROJECT` empty to scan all accessible projects.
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

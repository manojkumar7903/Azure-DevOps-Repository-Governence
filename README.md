# Azure DevOps Repository Governance Dashboard

V1.0 is a read-only, microservices-based dashboard for repository inventory and basic branch governance assessment.

## Features

- Dashboard overview and repository inventory
- Default branch and branch policy visibility
- Five basic governance rules with PASS, FAIL, and NEEDS_REVIEW results
- Configurable weighted governance scoring
- SQLite assessment history
- Mock mode for credential-free development
- Optional live Azure DevOps read-only integration

## Architecture

The React frontend calls only the governance service. The governance service calls the integration service, which is the only component that communicates with Azure DevOps.

See [docs/architecture.md](docs/architecture.md) for the Mermaid architecture diagram.

## Prerequisites

- Docker Desktop with Docker Compose
- For local service development: Python 3.12+, Node.js 20+

## Docker quick start

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Open `http://localhost:3000`.

- Frontend: `http://localhost:3000`
- Governance API: `http://localhost:8001/docs`
- Integration API: `http://localhost:8002/docs`

## Mock mode

Mock mode is the default. It loads synthetic repositories and policies from [sample-data/repositories.json](sample-data/repositories.json) and [sample-data/policies.json](sample-data/policies.json). No Azure DevOps credentials are required.

## Azure DevOps mode

Set these environment variables on the integration service:

```text
APP_MODE=azure
AZURE_DEVOPS_ORG_URL=https://dev.azure.com/your-org
AZURE_DEVOPS_PROJECT=your-project
AZURE_DEVOPS_PAT=your-read-only-pat
AZURE_DEVOPS_API_TIMEOUT_SECONDS=10
```

Use the PAT only for local development. It must have narrowly scoped read permissions and must be rotated and protected. TLS verification remains enabled.

## Local development

Integration:

```powershell
cd services/azure-devops-integration-service
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002
```

Governance:

```powershell
cd services/governance-service
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Frontend:

```powershell
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 3000
```

Set `VITE_API_BASE_URL` to the governance service URL. The frontend does not receive Azure DevOps credentials.

## Tests

```powershell
cd services/azure-devops-integration-service
python -m pytest tests -q

cd ../governance-service
python -m pytest tests -q

cd ../../frontend
npm test -- --run
npm run build
```

## API documentation

See [docs/api-documentation.md](docs/api-documentation.md).

## Security

See [docs/security.md](docs/security.md). V1.0 is read-only and has no policy modification, permission modification, pull request, or repository write endpoints.

## Known limitations

- SQLite is the only supported V1.0 database.
- Azure DevOps policy permissions may require additional API fields and may produce NEEDS_REVIEW results.
- There is no interactive login or Entra ID/OIDC authentication in V1.0.
- Live Azure DevOps project and repository access depends on PAT scopes and project configuration.

# API Documentation

## Azure DevOps Integration Service

Base URL: `http://localhost:8002`

- `GET /health`
- `GET /api/v1/azure-devops/connection` (base connection mode)
- `GET /api/v1/azure-devops/projects`
- `GET /api/v1/azure-devops/repositories`
- `GET /api/v1/azure-devops/repositories/{repository_id}`
- `GET /api/v1/azure-devops/repositories/{repository_id}/policies`

The implementation routes for repository operations are also exposed under `/api/v1/projects`, `/api/v1/repositories`, and `/api/v1/repositories/{repository_id}/policies` for the governance client.

## Governance Service

Base URL: `http://localhost:8001`

- `GET /health`
- `GET /api/v1/dashboard/summary`
- `GET /api/v1/repositories`
- `GET /api/v1/repositories/{repository_id}`
- `POST /api/v1/assessments/run`
- `GET /api/v1/assessments`
- `GET /api/v1/assessments/{assessment_id}`
- `GET /api/v1/findings`
- `GET /api/v1/history`

POST requests are limited to assessment execution. V1.1 has no Azure DevOps mutation endpoints. Integration timeout and upstream 502/503/504 failures are converted to governance HTTP 502 responses. Malformed upstream JSON is also reported as an integration unavailable condition. Governance exposes `/api/v1/health`; the Docker health probes use the root `/health` aliases consistently.

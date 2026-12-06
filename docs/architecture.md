# Architecture

V1.1 uses three independent services. The frontend never calls Azure DevOps directly.

```mermaid
flowchart LR
  User[Browser] --> Frontend[React / Vite / Port 3000]
  Frontend -->|REST JSON| Governance[Governance FastAPI / Port 8001]
  Governance -->|REST JSON| Integration[Azure DevOps Integration / Port 8002]
  Integration -->|HTTPS read-only| Azure[Azure DevOps REST API]
  Governance --> SQLite[(SQLite volume)]

  subgraph V1.1 Docker network
    Frontend
    Governance
    Integration
    SQLite
  end
```

## Runtime boundaries

- Frontend: presentation and API calls only.
- Governance: repository synchronization, rule evaluation, scoring, and assessment history.
- Integration: mock or live Azure DevOps data access and response normalization.
- SQLite: local assessment and repository persistence.

## Reliability and configuration

- Docker Compose base configuration is in `docker-compose.yml`; local port publication and development defaults are in `docker-compose.override.yml`.
- Mock mode is the credential-free default. Live mode is selected explicitly with `APP_MODE=azure`.
- Governance uses `DATABASE_URL`, `INTEGRATION_BASE_URL`, and `INTEGRATION_TIMEOUT_SECONDS`.
- Database initialization failure is fatal outside tests. Tests may use an explicit SQLite in-memory fallback.
- Integration requests retry timeout and 502/503/504 failures, with malformed JSON or unrelated HTTP errors returned immediately.
- Weighted scoring and rule configuration are loaded from `config/governance-rules.json`.

## Read-only constraint

All HTTP mutation methods are excluded from CORS and no policy or repository modification endpoints exist. Azure DevOps credentials remain in the integration service environment and are never returned to the frontend.

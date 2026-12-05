# Architecture

V1.0 uses three independent services. The frontend never calls Azure DevOps directly.

```mermaid
flowchart LR
  User[Browser] --> Frontend[React / Vite / Port 3000]
  Frontend -->|REST JSON| Governance[Governance FastAPI / Port 8001]
  Governance -->|REST JSON| Integration[Azure DevOps Integration / Port 8002]
  Integration -->|HTTPS read-only| Azure[Azure DevOps REST API]
  Governance --> SQLite[(SQLite volume)]

  subgraph V1.0 Docker network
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

## Read-only constraint

All HTTP mutation methods are excluded from CORS and no policy or repository modification endpoints exist. Azure DevOps credentials remain in the integration service environment and are never returned to the frontend.

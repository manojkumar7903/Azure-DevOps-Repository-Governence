# API Documentation

The browser communicates only with same-origin frontend paths. Nginx/Vite proxy `/auth/*` to Integration and `/api/v1/*` to Governance. Backend ports are internal in the standard Compose configuration.

## Authentication routes (Integration Service)

- `GET /auth/login?organization={organization}`: validates an organization slug and starts Entra authorization-code sign-in.
- `POST /auth/callback`: server-side authorization-code callback. Sets an opaque HttpOnly session cookie; token response is not returned to the browser.
- `GET /auth/session`: returns authenticated state, display name, organization, and session expiry. Never includes access/refresh tokens.
- `POST /auth/logout`: verifies same-origin request, deletes the Integration session, and expires the cookie.

## Integration routes

- `GET /health`
- `GET /api/v1/health`
- `GET /api/v1/azure-devops/connection`
- `GET /api/v1/azure-devops/projects`
- `GET /api/v1/azure-devops/repositories`
- `GET /api/v1/azure-devops/repositories/{repository_id}`
- `GET /api/v1/azure-devops/repositories/{repository_id}/policies`
- `GET /api/v1/projects`, `/repositories`, and `/repositories/{repository_id}/policies`: internal compatibility routes used by Governance.

Every live organization data request requires the session cookie. Azure calls use a server-side bearer token and read-only REST operations.

## Governance routes

- `GET /health`
- `GET /api/v1/health`
- `GET /api/v1/dashboard/summary`
- `GET /api/v1/overview`
- `GET /api/v1/repositories`
- `GET /api/v1/repositories/{repository_id}`
- `GET /api/v1/repositories/{repository_id}/assessment`
- `POST /api/v1/assessments/run`
- `GET /api/v1/assessments`
- `GET /api/v1/assessments/{assessment_id}`
- `GET /api/v1/findings`
- `GET /api/v1/history`
- `GET /api/v1/settings`
- `POST /api/v1/session/clear`: same-origin authenticated deletion of the current in-memory workspace.

All organization data routes require a live session. `POST` actions validate the browser Origin and SameSite cookie. Governance keeps no persistent database; each session has an isolated bounded workspace that expires or is cleared on sign-out.

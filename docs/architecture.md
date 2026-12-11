# Architecture

The public application preserves three services while using Microsoft Entra delegated sign-in and no persistent repository database.

```mermaid
flowchart LR
  Browser[Browser]
  Web[Frontend Nginx / React]
  Gov[Governance FastAPI]
  Int[Integration FastAPI]
  Entra[Microsoft Entra ID]
  ADO[Azure DevOps Services]
  Mem1[(Integration memory: OAuth sessions)]
  Mem2[(Governance memory: per-session workspace)]

  Browser -->|same-origin /auth| Web
  Browser -->|same-origin /api/v1| Web
  Web -->|/auth proxy| Int
  Web -->|/api/v1 proxy| Gov
  Int -->|Authorization Code + PKCE/state| Entra
  Int -->|Bearer token, read-only calls| ADO
  Int --> Mem1
  Gov -->|session cookie forwarded internally| Int
  Gov --> Mem2
```

## Request lifecycle

1. The user enters an Azure DevOps organization name on the connect page.
2. The browser redirects to Microsoft Entra ID using the `organizations` authority and the app's delegated Azure DevOps permissions.
3. Integration exchanges the authorization code server-side. The access token is kept in an expiring in-memory session; the browser receives only an opaque HttpOnly cookie.
4. Frontend API requests use same-origin paths. Nginx proxies `/api/v1` to Governance and `/auth` to Integration.
5. Governance validates the session through Integration, then forwards the opaque cookie internally for user-scoped read-only requests.
6. Repository inventory, findings, and history remain in an expiring, session-keyed memory workspace. Nothing is written to SQLite or another persistent data store.

## Deployment modes

- Local development defaults to explicit mock data with `APP_MODE=mock`.
- Public deployment requires `APP_MODE=entra`, a multi-tenant Entra web app registration, HTTPS callback URL, Secure session cookies, and `APP_ENVIRONMENT=production`.
- Base Compose publishes only port 3000. The development override publishes 8001 and 8002 for local debugging.

## Operational trade-offs

The app intentionally does not persist repository details or assessment history. Service restarts, session expiry, or scaling to a different process clear the user's workspace and require a new sign-in and scan. Run one Integration and one Governance process/replica per deployment. Multi-replica scaling requires an encrypted, expiring distributed session/cache service; it must not move bearer tokens into browser storage.

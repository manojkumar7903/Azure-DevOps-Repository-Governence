# Security

## Credentials

The integration service is the only component that receives an Azure DevOps PAT. Never place a PAT in the frontend, database, logs, or API responses. PATs should use the narrowest practical read-only scopes, be rotated regularly, and be supplied through environment variables or a secret manager.

## V1.1 controls

- Mock mode requires no credentials.
- Azure mode uses HTTPS and verifies TLS certificates.
- HTTPX uses a bounded request timeout.
- CORS allows only configured origins.
- SQLite stores repositories and assessment data, not credentials. Database initialization failures stop startup rather than silently switching to memory outside tests.
- Docker containers run with non-root users where practical.
- The governance and integration API surfaces provide no policy or repository mutation operations.
- Internal service ports should not be published externally in production deployments.
- Governance retries bounded integration failures three times; retry failures become HTTP 502 responses.
- CI uses Gitleaks secret scanning and excludes Azure credentials from workflow configuration.
- npm/pip audit findings are advisory in CI and do not contain credentials or Azure scan results.

## Authentication evolution

The integration credential boundary is modular. Microsoft Entra ID OAuth/OIDC or workload identity federation can be introduced later without exposing identity secrets to the frontend.

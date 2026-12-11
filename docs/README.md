# Operations Guide

## Local demo

1. Copy `.env.example` to `.env`. Keep `APP_MODE=mock` for synthetic local data.
2. Start all services with `docker compose up --build` or start each service independently.
3. Open `http://localhost:3000`. The demo workspace is labeled and not connected to an organization.

## Public Entra deployment

Register a multi-tenant Entra web app for organizational directories. Configure the exact callback URI `https://PUBLIC_HOST/auth/callback`. Add delegated, read-only Azure DevOps permissions required by the API methods and grant admin consent if the tenant requires it.

Set these values in the host's secret/configuration manager, not in frontend build variables:

- `APP_MODE=entra`
- `APP_ENVIRONMENT=production`
- `ENTRA_CLIENT_ID`
- `ENTRA_CLIENT_SECRET`
- `ENTRA_TENANT=organizations`
- `ENTRA_REDIRECT_URI=https://PUBLIC_HOST/auth/callback`
- `ENTRA_AZURE_DEVOPS_SCOPE=https://app.vssps.visualstudio.com/.default`
- `PUBLIC_APP_URL=https://PUBLIC_HOST`
- `SESSION_COOKIE_SECURE=true`

Run base Compose without the development override. Only port 3000 is published; reverse-proxy HTTPS traffic to the frontend. The frontend proxies auth and API paths to the internal services.

## Storage behavior

No database is provisioned. Integration keeps access tokens and OAuth state in bounded process memory. Governance keeps repository/assessment state in a separate expiring in-memory workspace keyed by the opaque session ID. Sign-out clears both the integration credential session and Governance workspace. Service restart or free-host sleep/restart clears all active sessions and history. Use one backend replica per service. For horizontal scaling, add an encrypted, expiring shared session/cache backend with strict tenant scoping before adding replicas.

## Quality checks

```powershell
cd services/azure-devops-integration-service
python -m pytest tests -q
cd ../governance-service
python -m pytest tests -q
cd ../../frontend
npm run lint
npm test -- --run
npm run build
```

See the root README and [security.md](security.md) for deployment boundaries and trust limitations.

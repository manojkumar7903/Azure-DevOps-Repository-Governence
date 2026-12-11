# Azure DevOps Repository Governance

A public, read-only dashboard for teams to inspect Azure DevOps repository governance. Each user signs in with Microsoft Entra ID and connects one organization. The browser never receives an Azure access token or PAT.

## Product and privacy model

- Organizational Entra sign-in; per-user delegated access to Azure DevOps.
- Repository inventory, findings, and assessment history are kept only in expiring session memory.
- No database is used. Service restart or session expiry clears the current workspace and history.
- No Azure DevOps repository, branch, policy, permission, or pull-request mutation operations exist.
- Azure DevOps Services work/school accounts are supported. Consumer Microsoft accounts and Azure DevOps Server/on-premises are not supported by this auth flow.

## Architecture

React/Vite frontend → Governance FastAPI → Integration FastAPI → Azure DevOps Services. The frontend uses same-origin `/api/v1` and `/auth` paths. See [docs/architecture.md](docs/architecture.md).

## Local development

Prerequisites: Python 3.12+, Node.js 20+, and optionally Docker Desktop.

1. Copy `.env.example` to `.env`. The default `APP_MODE=mock` is explicitly synthetic local/demo data.
2. Start the integration service:

```powershell
cd services/azure-devops-integration-service
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002
```

3. Start governance in a second terminal:

```powershell
cd services/governance-service
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

4. Start the frontend in a third terminal:

```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 3000
```

5. Open `http://localhost:3000`. Local mock mode is visibly labelled as demo data.

## Entra application setup

Create a Microsoft Entra app registration for **accounts in any organizational directory** and configure it as a web application. Register the exact redirect URI `https://YOUR_PUBLIC_HOST/auth/callback` (for local OAuth testing, register `http://localhost:3000/auth/callback`). Add delegated Azure DevOps read-only permissions required by the implemented APIs, such as Code (Read) and Project and Team (Read), and obtain tenant admin consent when required. Configure the `organizations` authority. Microsoft Entra OAuth is recommended for new Azure DevOps integrations; the older Azure DevOps OAuth registration method is deprecated.

The app requests the configured Azure DevOps resource `.default` scope, so the app registration's delegated permissions determine access. Verify required permissions against each Azure DevOps REST endpoint before publishing.

## Public deployment

Set secrets only in the backend host's secret manager. Never place `ENTRA_CLIENT_SECRET` in frontend variables or source control.

```text
APP_MODE=entra
APP_ENVIRONMENT=production
ENTRA_CLIENT_ID=<application-client-id>
ENTRA_CLIENT_SECRET=<secret-from-host-secret-manager>
ENTRA_TENANT=organizations
ENTRA_REDIRECT_URI=https://YOUR_PUBLIC_HOST/auth/callback
ENTRA_AZURE_DEVOPS_SCOPE=https://app.vssps.visualstudio.com/.default
PUBLIC_APP_URL=https://YOUR_PUBLIC_HOST
SESSION_COOKIE_SECURE=true
SESSION_TTL_SECONDS=2700
AZURE_DEVOPS_API_TIMEOUT_SECONDS=10
```

Run the standard deployment Compose file without the development override (plain `docker compose` auto-loads the development override and publishes backend debug ports):

```powershell
docker compose -f docker-compose.yml up --build
```

Only frontend port `3000` is published. Configure the host to terminate HTTPS and route the public domain to the frontend service. Governance and Integration remain internal. For local API debugging, use the development override: `docker compose up --build`.

A free subdomain is commonly supplied by hosting platforms, but free plans may sleep, restart, or lack private networking. This design deliberately keeps sessions and scan data in memory, so a restart clears them and requires sign-in/scan again. Use one backend replica per service. Multi-replica scaling requires a shared, encrypted, expiring session/cache service; tokens must never be moved to browser storage.

## Security

See [docs/security.md](docs/security.md). Entra tokens stay server-side in short-lived memory. The app stores no PAT and no repository or assessment database. Do not deploy mock mode publicly.

See [docs/public-app-readiness.md](docs/public-app-readiness.md) for required app registration and production launch checks. Public OAuth has not been live-tested because it requires the operator's Entra registration, secret, domain, and tenant consent.

## Governance and scoring

Rules, severity, minimum reviewer requirements, and weights are loaded from [config/governance-rules.json](config/governance-rules.json). NEEDS_REVIEW rules are excluded from the applicable scoring denominator and mark scores provisional. Current findings are separated from in-session assessment history.

## Tests and quality checks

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

CI is defined in [.github/workflows/ci.yml](.github/workflows/ci.yml). V1.1 findings and release status are documented in [docs/v1.1-code-review.md](docs/v1.1-code-review.md), [docs/v1.1-release-notes.md](docs/v1.1-release-notes.md), and [docs/v1.1-validation-report.md](docs/v1.1-validation-report.md).

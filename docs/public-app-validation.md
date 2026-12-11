# Public App Validation

## Executed locally

- Governance tests: 20 passed, including session separation, expiry, history snapshots, and unauthenticated route rejection.
- Integration tests: 21 passed, including mock operation, Azure REST pagination/retries, bearer auth header, mocked OAuth callback, missing session rejection, token non-disclosure, logout invalidation, and production configuration validation.
- Frontend tests: 7 passed, including demo/session gating and the organization connect screen, plus existing inventory/findings/loading/empty/CSV tests.
- Frontend type-check/lint: passed (`npm run lint`).
- Frontend production build: passed (`npm run build`).
- Backend Ruff lint: passed.
- Full npm audit: 0 vulnerabilities.
- Base and development Docker Compose configuration parsing: passed.

## Not verified here

- A live Microsoft Entra sign-in and Azure DevOps tenant scan. This requires an operator-owned multi-tenant Entra registration, its server-only secret, exact HTTPS callback/domain, delegated permissions, and tenant consent.
- Docker image execution was not verified because the Docker Desktop Linux engine is unavailable in this environment.
- Provider-specific free-tier networking, custom domain, TLS, sleep/restart behavior, abuse controls, and secret management.

## Production guardrails

The Integration Service refuses production startup unless Entra mode, client credentials, HTTPS public/callback URLs, and Secure cookies are configured. Governance and Integration are not published in the base Compose deployment. Repository and assessment data are session-scoped, bounded, and volatile; they are cleared at sign-out or session expiry and do not survive restart.

**Launch status:** implementation is prepared for Entra configuration, but this repository checkout is not yet a live public deployment. Complete [public-app-readiness.md](public-app-readiness.md) before announcing availability.

# Public App Validation

## Executed locally

- Governance test suite: 20 tests expected after public session-boundary test; run result is recorded in the implementation handoff only after final verification.
- Integration tests cover mock operation, Azure REST pagination/retries, Entra bearer authorization header, missing session rejection, token non-disclosure, logout invalidation, and production configuration validation.
- Frontend tests cover auth-gated demo/dashboard and organization connect form, plus the existing inventory/findings/loading/empty/CSV behaviors.
- Frontend production build and type-check are run locally.
- Base and development Docker Compose configuration parsing is checked separately.

## Not verified here

- A live Microsoft Entra sign-in and Azure DevOps tenant scan. This requires an operator-owned multi-tenant Entra registration, its server-only secret, exact HTTPS callback/domain, delegated permissions, and tenant consent.
- Docker image execution if Docker Desktop's Linux engine is unavailable in the environment.
- Provider-specific free-tier networking, custom domain, TLS, sleep/restart behavior, abuse controls, and secret management.

## Production guardrails

The Integration Service refuses production startup unless Entra mode, client credentials, HTTPS public/callback URLs, and Secure cookies are configured. Governance and Integration are not published in the base Compose deployment. Repository and assessment data are session-scoped, bounded, and volatile; they are cleared at sign-out or session expiry and do not survive restart.

**Launch status:** implementation is prepared for Entra configuration, but this repository checkout is not yet a live public deployment. Complete [public-app-readiness.md](public-app-readiness.md) before announcing availability.

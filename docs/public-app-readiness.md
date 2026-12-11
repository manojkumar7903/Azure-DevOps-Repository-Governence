# Public App Readiness

## Current implementation

- Multi-tenant organizational Microsoft Entra sign-in is implemented using a server-side authorization-code flow.
- Azure DevOps access tokens are held only in Integration Service memory and used as bearer tokens.
- The browser receives an opaque HttpOnly session cookie, not an access token or PAT.
- Governance validates each request through Integration Service and keeps data in a separate session-keyed volatile workspace.
- Sign-out clears the Governance workspace and deletes the Integration session.
- Production configuration rejects mock mode, non-HTTPS app/callback URLs, missing Entra configuration, and non-Secure cookies.
- The base Docker Compose file exposes only the frontend; local override exposes backend ports for development.

## Required before public launch

1. Register the product's multi-tenant web app in Microsoft Entra ID.
2. Add the exact production callback URI and configure delegated Azure DevOps read-only permissions. Review the required scopes for every Azure DevOps REST endpoint in use; use `.default` to request only permissions configured on the registration.
3. Deploy the app behind HTTPS and configure `APP_ENVIRONMENT=production`, `APP_MODE=entra`, Secure cookies, exact `PUBLIC_APP_URL`, and exact callback URI.
4. Store the Entra client secret only in the hosting provider's secret manager. Rotate credentials and monitor their expiration.
5. Publish privacy notice and terms describing delegated access, in-memory processing, session lifetime, and the absence of durable history.
6. Configure provider-level abuse controls, WAF/rate limits, error monitoring that redacts cookies and authorization headers, and operational contact details.
7. Complete a live tenant-consent and permission verification using a non-production organization before announcing availability.
8. Confirm the hosting platform supports one long-running instance per backend, private service networking, HTTPS termination, required environment secrets, and the expected idle/restart behavior.

## Limitations

- Microsoft consumer accounts and Azure DevOps Server/on-premises are unsupported by the Entra Azure DevOps flow.
- Volatile sessions and assessment history disappear on service restart, host sleep, or expiry.
- The current in-memory session model supports one replica per backend. Do not scale horizontally until an encrypted, expiring shared session/cache backend is added and reviewed.
- The current in-process login and scan throttles are defense-in-depth only. Keep host-level rate limits enabled for a public deployment.
- A free hosting plan can be suitable for a preview, but uptime, private networking, secret management, traffic limits, and logging controls vary by provider. A free custom domain is not guaranteed; provider subdomains are more common.

## Go-live status

**Not deployed or production-ready until the required Entra app registration, provider secrets, HTTPS domain, tenant permission review, and live end-to-end tests are completed.** No credentials or public hosting domain were available during local implementation, so no live organization connection was claimed or tested.

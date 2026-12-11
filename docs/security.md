# Security

## Identity and authorization

The public app uses Microsoft Entra delegated OAuth for Azure DevOps Services. It does not collect PATs. Users authenticate with organizational work/school accounts and consent to the read-only Azure DevOps permissions configured on the multi-tenant app registration. Azure DevOps access remains limited by that user's organization memberships and permissions.

The `organizations` Entra authority does not support consumer Microsoft accounts (MSA) for the Azure DevOps resource. The app is for organizational Entra accounts. Azure DevOps Server/on-premises is not supported by this OAuth flow.

## Token and session handling

- Authorization code exchange is server-side in Integration Service.
- Access tokens exist only in Integration Service process memory for the session TTL.
- The browser receives an opaque `HttpOnly`, `SameSite=Lax` cookie; OAuth tokens are never returned to JavaScript or stored in local/session storage.
- Production requires Secure cookies and HTTPS for the app and redirect URI.
- Session and governance workspace data expire in memory. Restarting a service ends sessions and clears workspace history.
- Do not enable request-body/header logging for auth callbacks, cookies, or authorization headers.
- Public deployment must configure an Entra app registration and keep its client secret in the hosting provider's secret manager. It is not committed to `.env.example` or frontend build variables.

## Tenant and data privacy

- Organization input is validated as a slug and used only to construct `https://dev.azure.com/{organization}`; arbitrary URLs are rejected.
- Governance validates each request session with Integration Service and keys workspace data by the opaque session ID.
- Repositories, findings, and history are never persisted to a database. Workspace memory is bounded and expires.
- Only one instance/replica of each backend should be used with the in-memory session design. Horizontal scaling requires a shared, encrypted, expiring session/cache layer with strict tenant scoping; do not solve this by putting tokens in browser storage.
- Users should sign out on shared devices. Revoking the app's delegated grant in Entra removes the app's Azure DevOps access.

## Network and service controls

- Frontend uses same-origin `/auth` and `/api/v1` routes; it never calls Azure DevOps.
- Production Compose exposes only the frontend. Governance and Integration remain on the internal Docker network.
- Backend Azure requests use HTTPS certificate verification and bounded timeouts/retries.
- Containers run as non-root where practical.
- No repository, branch, policy, permission, or pull-request mutation operation is implemented.

## Hosting caveats

A free hosting tier is appropriate for a demo, not necessarily a trustworthy public service. Confirm the provider supports HTTPS, secure server-side secrets, private service networking, persistent process availability, and appropriate abuse/rate controls. Free-tier sleep/restarts will expire in-memory sessions and erase current workspace/history.

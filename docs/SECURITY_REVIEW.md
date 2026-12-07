# Security Review

## Scope

Local application security review for the Django backend and Next.js frontend. No real BN2 infrastructure or production services were contacted.

## Verified

- Session authentication and CSRF endpoints.
- Password reset tokens are time-limited and single-use through Django token generation.
- Password reset requests use enumeration-safe responses.
- Password reset confirmation invalidates existing sessions.
- Reset request throttling uses a per-address/per-email cache key.
- Avatar uploads validate type, dimensions and size; URL schemes are restricted.
- Cross-user uploaded-avatar access is constrained by employee scope.
- Audit records are read-only through ordinary API permissions.
- CORS and CSRF origins include local frontend/backend hosts.

## Regression evidence

Live browser QA verified public auth pages without `/auth/me` 403 console noise, valid and invalid password reset states, reset-password reuse rejection, and login using the reset password.

## External or unverified requirements

- Approved SMTP/API email provider.
- Production private object storage.
- Malware scanning.
- External identity and access revocation integration.
- Backup and restore rehearsal.
- Production reverse proxy, TLS and deployment edge controls.

These items are external deployment decisions and are not represented as implemented.

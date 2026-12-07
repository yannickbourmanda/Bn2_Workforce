# Security Verification Report

**Assessment:** partial prototype verification; not a penetration test and not production authorization.
**Environment:** isolated local PostgreSQL test databases and local application processes; no BN2 infrastructure or real employee data.

## Verified

- Default `DJANGO_DEBUG` is false; a secret is mandatory, and a 50-character minimum is enforced outside debug mode. Production `ALLOWED_HOSTS` must be explicitly configured.
- Session and CSRF cookies are HTTP-only, `SameSite=Lax`, and secure outside debug mode. SSL redirect is enabled by default outside debug mode; HSTS and forwarded-proxy behavior are configurable.
- Django `check --deploy` passed with a generated temporary secret and explicit HTTPS hosts/origins, one-year HSTS, and trusted-proxy settings.
- CSRF-protected login is covered by backend tests; invalid login returns an error, logout invalidates the session, and password-change behavior has regression tests.
- Tests cover selected account privilege limits, user-owned notifications, cross-user document denial, audit API read-only behavior, and model-level audit append-only behavior.
- Document API access is authenticated and backend downloads are mediated; a cross-user denial test passed.
- Demo seeding is blocked outside debug mode and requires an explicit password of at least 16 characters. The old shared password was removed from setup documentation.
- A repository scan found no `.env` file or production credentials. `.env` and local media/database output are ignored. Test fixture passwords are confined to tests.

## Not comprehensively verified

- The requested cross-user, cross-team, cross-department, privilege-escalation, sensitive-field, self-approval, session-expiration, and audit-integrity matrices were not all exercised across every endpoint and role.
- File upload fuzzing, malicious content scanning, storage isolation, retention/deletion, and production object storage are not implemented or validated.
- No rate limiting/brute-force defense, centralized secret manager, production mail provider, or deployment-specific CORS/reverse-proxy validation is included.
- `check --deploy` verifies Django configuration warnings only; it is not evidence of TLS termination, proxy correctness, database transport security, or production headers at the deployed edge.
- The health endpoint is liveness-only and does not check database readiness.

## Release risk and required actions

Do not deploy with real personnel records. Before any authorized deployment, obtain the applicable governance approvals; perform a scoped endpoint-by-endpoint authorization assessment; configure managed secrets, TLS/proxy, database backups, private object storage and malware controls; and complete incident, retention, privacy, and recovery reviews. The prototype's existing gate is failed; see [PROTOTYPE_IMPLEMENTATION_STATUS.md](PROTOTYPE_IMPLEMENTATION_STATUS.md).

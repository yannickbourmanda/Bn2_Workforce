# Password Recovery Implementation

## Status

- Implementation: Complete.
- Local development delivery: Verified with Django locmem email tests.
- Production email delivery: Pending approved provider and credentials.
- Real external delivery: Not verified.

## Endpoints

- `POST /api/v1/auth/password/reset`
- `POST /api/v1/auth/password/reset/validate`
- `POST /api/v1/auth/password/reset/confirm`

## Security behavior

- Django's random signed token generator is used.
- Tokens are time-limited and become invalid after a successful password change.
- Request responses do not reveal whether an account exists.
- Reset requests are throttled per remote address and normalized email using the Django cache.
- Confirmation validates password policy and invalidates existing sessions.
- The frontend does not receive or expose a reset token from the request endpoint.

## Email delivery

The provider-independent Django email backend is configured by `DJANGO_EMAIL_BACKEND`. Development defaults to Django's console backend. Tests use the locmem backend.

Production providers require explicit approval and environment configuration. No real credentials or BN2 infrastructure are included.

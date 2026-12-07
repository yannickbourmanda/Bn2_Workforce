# Deployment Preparation Guide

## Status

**Not deployment-ready.** This describes current configuration and remaining work for an authorized future deployment. It does not connect to BN2 infrastructure or constitute approval.

## Environment configuration

The Django settings read `.env` locally and environment variables in deployment. At minimum configure:

- `DJANGO_DEBUG=False`
- `DJANGO_SECRET_KEY` — secret, unique, at least 50 characters
- `DJANGO_ALLOWED_HOSTS` — explicit hostnames
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`
- `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` — explicit HTTPS origins
- `DJANGO_SECURE_SSL_REDIRECT=True`
- `DJANGO_SECURE_HSTS_SECONDS` — set to a reviewed value after HTTPS is confirmed
- `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS` / `DJANGO_SECURE_HSTS_PRELOAD` only if all covered domains qualify
- `DJANGO_TRUST_X_FORWARDED_PROTO=True` only behind a trusted proxy that overwrites the forwarded-proto header
- `DJANGO_LOG_LEVEL`
- `NEXT_PUBLIC_API_URL` at frontend build time

Use managed secret storage. Never deploy `.env.example`, local `.env`, the development database, or demo credentials. Run `python backend\manage.py check --deploy` in the exact deployment environment before release.

## Database and migrations

Use a supported managed PostgreSQL deployment with least-privilege application credentials, network restrictions, encrypted transport, monitoring, and documented retention. Review/apply migrations as a release step:

```powershell
python backend\manage.py migrate --check
python backend\manage.py migrate --noinput
```

The repository configures Django static assets with `STATIC_ROOT=backend/staticfiles` and `collectstatic` can collect them. No production web server/CDN/static deployment adapter is configured here.

## Media and private documents

The current app writes media beneath `backend/media` and serves documents through authenticated application endpoints. This local filesystem is **not** a production private-storage solution. Before use with real data, implement and validate private object storage, authorization-aware downloads, encryption/key management, malware scanning, retention/backup controls, and safe deletion. Do not expose `MEDIA_ROOT` as a public web directory.

## Health, logs, backups

- `GET /api/v1/health` is a liveness response only. Add a separate readiness check with dependency checks before using orchestration.
- Django logs to console. Production log aggregation, redaction, alerting, and retention are not configured.
- A backup/restore process has not been rehearsed. A basic PostgreSQL custom-format example is:

  ```powershell
  pg_dump --format=custom --no-owner --file=bn2-workforce.dump --host=$env:POSTGRES_HOST --port=$env:POSTGRES_PORT --username=$env:POSTGRES_USER $env:POSTGRES_DB
  ```

  Restore only into an explicitly verified, empty/disposable target:

  ```powershell
  createdb --host=$env:POSTGRES_HOST --port=$env:POSTGRES_PORT --username=$env:POSTGRES_USER bn2_restore_test
  pg_restore --no-owner --dbname=bn2_restore_test --host=$env:POSTGRES_HOST --port=$env:POSTGRES_PORT --username=$env:POSTGRES_USER bn2-workforce.dump
  ```

  This example covers PostgreSQL data only, not private media files, secrets, or key recovery. Define encrypted off-site retention and perform a timed restore test before any production claim.

## Frontend and server

Build with `npm ci` and `npm run build`; serve the generated Next.js app using the project's production start script behind approved HTTPS termination. Configure API URL at build time. There is no Docker deployment configuration, production orchestrator, approved hosting target, or production secret integration in the repository.

## Release prerequisites

Complete the [release checklist](RELEASE_CHECKLIST.md), all pending authorization/business decisions, comprehensive functional/security testing, private media storage, email-provider decision, backup/restore, monitoring, incident response, and infrastructure review before deployment.

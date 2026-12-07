# BN2 Workforce — Isolated Prototype

A fictional-data workforce-management prototype built with Django REST Framework, PostgreSQL, Next.js, React, TypeScript, and Tailwind CSS.

> **Prototype only.** This is an independent demonstration, not an approved BN2 production system. The official Phase 3 entry gate remains failed; see [prototype status](docs/PROTOTYPE_IMPLEMENTATION_STATUS.md).

## Requirements

- Python 3.12
- Node.js 20+
- PostgreSQL (the current local setup uses PostgreSQL 19 on port 5433)

## Local setup (PowerShell)

1. Prepare PostgreSQL and create the local `bn2_workforce` database. The repository's existing `.pgdata` cluster can be started with:

   ```powershell
   & 'C:\Program Files\PostgreSQL\19\bin\pg_ctl.exe' -D .pgdata -l .pgdata\server.log -o "-p 5433" start
   ```

   For a new local cluster only, initialize a new/empty `.pgdata` directory, start it, and create the database:

   ```powershell
   & 'C:\Program Files\PostgreSQL\19\bin\initdb.exe' -D .pgdata -U bn2_admin -W --auth-local=scram-sha-256 --auth-host=scram-sha-256 --encoding=UTF8 --locale=C
   & 'C:\Program Files\PostgreSQL\19\bin\pg_ctl.exe' -D .pgdata -l .pgdata\server.log -o "-p 5433" start
   & 'C:\Program Files\PostgreSQL\19\bin\createdb.exe' -h localhost -p 5433 -U bn2_admin -W bn2_workforce
   ```

   Use the database password requested by `initdb` for `POSTGRES_PASSWORD` in `.env`. Never initialize over an existing cluster.

2. Configure Django:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r backend\requirements.txt
   Copy-Item .env.example .env
   ```

   Edit the ignored `.env`: set `DJANGO_SECRET_KEY` to a newly generated value (for example, `python -c "import secrets; print(secrets.token_urlsafe(64))"`), and set PostgreSQL credentials to match the local database. Keep `.env` private.

3. Migrate and optionally seed fictional demo accounts:

   ```powershell
   python backend\manage.py migrate
   $env:BN2_DEMO_PASSWORD = Read-Host "Set a local demo password (minimum 16 characters)"
   python backend\manage.py seed_demo
   Remove-Item Env:BN2_DEMO_PASSWORD
   python backend\manage.py runserver 8000
   ```

   The seed command only runs with `DJANGO_DEBUG=True` and requires an explicit password of at least 16 characters. It creates eight fictional accounts; all use the supplied local password. Their email addresses are `admin@bn2.prototype`, `executive@bn2.prototype`, `hr@bn2.prototype`, `it@bn2.prototype`, `manager@bn2.prototype`, `leader@bn2.prototype`, `employee@bn2.prototype`, and `intern@bn2.prototype`. Do not reuse the password outside this local prototype.

4. In another terminal:

   ```powershell
   Set-Location frontend
   npm install
   npm run dev
   ```

   Open `http://localhost:3000`. The default frontend API base is `http://localhost:8000/api/v1`; override it with `NEXT_PUBLIC_API_URL` if needed.

## Checks

From the repository root:

```powershell
.\.venv\Scripts\python.exe backend\manage.py check
.\.venv\Scripts\python.exe backend\manage.py test
.\.venv\Scripts\python.exe backend\manage.py test accounts.tests -v 2
.\.venv\Scripts\python.exe backend\manage.py makemigrations --check --dry-run
Set-Location frontend
npm run typecheck
npm run lint
npm run build
```

See [setup](docs/SETUP_GUIDE.md), [testing](docs/TEST_STRATEGY.md), [deployment limitations](docs/DEPLOYMENT_GUIDE.md), and the [final implementation report](docs/FINAL_IMPLEMENTATION_REPORT.md).

## Scope notes

- All demo people and records are fictional.
- Compensation/payroll is not implemented. Leave configuration is demo data, not a statutory entitlement or BN2 policy.
- Password reset is explicitly unavailable until an email provider is approved and configured.
- Offboarding's access-revocation status is a recorded workflow state; it does not revoke access in external services.
- This repository has no production deployment configuration for private media storage, malware scanning, or an approved email service.

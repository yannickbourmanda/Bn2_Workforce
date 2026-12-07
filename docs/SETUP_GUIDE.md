# Local Setup Guide

This guide is for an isolated, fictional-data prototype. It does not configure or authorize access to BN2 systems.

## Prerequisites

- Windows PowerShell examples below; adapt paths for another operating system.
- Python 3.12, Node.js 20+, and PostgreSQL.
- PostgreSQL client/server binaries available locally.

## PostgreSQL

The checked-in `.env.example` expects database `bn2_workforce`, user `bn2_admin`, host `localhost`, and port `5433`. Configure those values to match your local server. The repository-local `.pgdata` cluster, if present, is excluded from Git and must not be overwritten when it contains data.

Start the existing local cluster:

```powershell
& 'C:\Program Files\PostgreSQL\19\bin\pg_ctl.exe' -D .pgdata -l .pgdata\server.log -o "-p 5433" start
```

For a new cluster only, initialize a new/empty directory, start it, and create the database:

```powershell
& 'C:\Program Files\PostgreSQL\19\bin\initdb.exe' -D .pgdata -U bn2_admin -W --auth-local=scram-sha-256 --auth-host=scram-sha-256 --encoding=UTF8 --locale=C
& 'C:\Program Files\PostgreSQL\19\bin\pg_ctl.exe' -D .pgdata -l .pgdata\server.log -o "-p 5433" start
& 'C:\Program Files\PostgreSQL\19\bin\createdb.exe' -h localhost -p 5433 -U bn2_admin -W bn2_workforce
```

Set `POSTGRES_PASSWORD` in the ignored `.env` to the password entered during initialization. Never initialize over an existing cluster.

## Python backend

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Copy-Item .env.example .env
```

Set `DJANGO_SECRET_KEY` in `.env` to a unique generated value:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the printed value into `.env`; do not commit or share the file. Verify database variables (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`) and origins (`CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`). Local development uses `DJANGO_DEBUG=True`.

Then:

```powershell
python backend\manage.py check
python backend\manage.py migrate
python backend\manage.py runserver 8000
```

Optional fictional seed data:

```powershell
$env:BN2_DEMO_PASSWORD = Read-Host "Local demo password (minimum 16 characters)"
python backend\manage.py seed_demo
Remove-Item Env:BN2_DEMO_PASSWORD
```

The seed command refuses to run when debug mode is off. Re-seeding resets the demo accounts' passwords to the supplied value and updates demo records; never point it at production data.

## Next.js frontend

In another terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_URL` at build time if the API is not at `http://localhost:8000/api/v1`. The frontend uses session cookies and CSRF bootstrap through the Django API.

## Tests and shutdown

Run backend and frontend commands in [TEST_STRATEGY.md](TEST_STRATEGY.md). For shutdown, stop the dev server processes you started, then stop only the intended local PostgreSQL cluster:

```powershell
& 'C:\Program Files\PostgreSQL\19\bin\pg_ctl.exe' -D .pgdata stop
```

Do not delete `.pgdata` as a cleanup step.

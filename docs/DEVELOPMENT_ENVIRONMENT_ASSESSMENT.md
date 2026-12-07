# BN2 Workforce — Development Environment Assessment

**Status:** Phase 3 entry-gate remediation deliverable  
**Date:** 2026-12-06  
**Method:** Read-only inspection using PowerShell, the Python launcher, PostgreSQL client tools, and official Django/Django REST Framework documentation.  
**Restriction honoured:** No software was installed, no dependency was added, no database was created, and no application code was written.

---

## 1. Summary

| Area | Finding | Readiness |
|---|---|---|
| Operating system | Windows 10 Pro 22H2 (10.0.19045), 64-bit | Usable |
| Hardware | HP EliteBook 840 G3; Intel i5-6300U, 2 cores / 4 logical processors; 7.9 GB RAM | Modest; adequate for local development only |
| Disk | C: 36.91 GB free of 224.51 GB (~16.4% free) | Adequate, but monitor |
| Python | 3.15.2 and 3.12.10 installed via the Python launcher | Ready |
| Django | Not installed | Expected; installation deferred |
| psycopg | Not installed | Expected; installation deferred |
| PostgreSQL server | PostgreSQL 19.0, service `postgresql-x64-19` running, listening on port 5432, `pg_isready` accepts connections | Ready |
| `psql` on PATH | Not on PATH; binary exists at `C:\Program Files\PostgreSQL\19\bin\psql.exe` | Minor usability gap |
| Docker / Podman | Not installed; no related services | Not available; not required for Phase 3 |
| WSL | `wsl --status` returned no usable status output | Not relied upon |
| `uv` | 0.13.7 installed | Available |
| Git | Directory is **not** a Git repository; global identity is configured | Gap; initialise before implementation |
| Repository content | Only `docs/`, `Design/`, `.playwright-cli/`; no backend project or dependency manifests | Expected |

**Verdict:** the machine can support Phase 3 development **after approval**, using the installed Python 3.12 interpreter and the running PostgreSQL 19 server. Version control and project-level database provisioning remain prerequisites. Docker is not required and is not available.

---

## 2. Commands executed (read-only)

```powershell
Get-CimInstance Win32_OperatingSystem
Get-CimInstance Win32_ComputerSystem
Get-CimInstance Win32_Processor
py -0p
python --version
py -3.12 --version
python -c "import django; print(django.get_version())"
python -c "import psycopg; print(psycopg.__version__)"
pip show django
Get-Command python,pip,psql,docker,podman,git,uv,poetry,pipx
Get-Service | Where-Object { $_.Name -match 'postgres|docker|podman' }
Get-ChildItem 'C:\Program Files\PostgreSQL' -Recurse -Filter psql.exe
& 'C:\Program Files\PostgreSQL\19\bin\psql.exe' --version
& 'C:\Program Files\PostgreSQL\19\bin\pg_isready.exe' -h 127.0.0.1 -p 5432
Get-NetTCPConnection -LocalPort 5432 -State Listen
Get-Volume
git rev-parse --is-inside-work-tree
git status --short
wsl --status
```

No mutating command was run.

---

## 3. Python

### 3.1 Installed interpreters

| Launcher tag | Version | Path |
|---|---|---|
| `-V:3.15` (default) | 3.15.2 | `C:\Users\yannick.detougou\AppData\Local\Python\pythoncore-3.15-64\python.exe` |
| `-V:3.12` | 3.12.10 | `C:\Users\yannick.detougou\AppData\Local\Python\pythoncore-3.12-64\python.exe` |

Both support `venv` and `ensurepip`. `pip` is available for both (26.2.2 on 3.15, 25.0.1 on 3.12). `uv` 0.13.7 is available as a faster installer, but dependency installation is out of scope for this remediation.

### 3.2 Verified Django compatibility

From the official Django installation FAQ (accessed 2026-12-06):

| Django series | Supported Python versions |
|---|---|
| 5.2 LTS | 3.10, 3.11, 3.12, 3.13, 3.14 (3.14 added in 5.2.8) |
| 6.0 | 3.12, 3.13, 3.14 |
| 6.1 | 3.12, 3.13, 3.14, **3.15** (added in 6.1.3) |
| 6.2 (future LTS) | 3.12, 3.13, 3.14, 3.15 |

**Critical finding:** Python 3.15 is **not** supported by Django 5.2 or Django 6.0. It requires Django 6.1.3 or later. Any plan that pairs the default `python` (3.15.2) with Django 5.2 LTS is unsupported.

Django support windows (official download page, accessed 2026-12-06):

| Series | Latest release | Mainstream support ends | Extended support ends |
|---|---|---|---|
| 5.2 LTS | 5.2.20 | 2025-12-03 | **2028-04** |
| 6.0 | 6.0.11 | 2026-08-04 | 2027-04 |
| 6.1 | 6.1.4 | 2027-04 | 2027-12 |
| 6.2 LTS (future) | — | 2027-12 | 2030-04 |

### 3.3 Verified Django REST Framework compatibility

From the DRF release notes (accessed 2026-12-06):

- DRF 3.18.0 (2026-08-07) adds Django 6.1 support and drops Django 4.2, 5.0, and 5.1.
- DRF 3.18.2 (2026-10-06) adds Python 3.15 support.
- DRF 3.18.3 (2026-10-06) is the current patch release in the notes.

Therefore a supported combination is Django 5.2 LTS or 6.1 with DRF 3.18.3.

### 3.4 Python recommendation

**Primary recommendation — stability and LTS:**

- **Python 3.12.10** (installed), updated to the latest 3.12 security patch at implementation time.
- **Django 5.2.20 LTS**.
- **DRF 3.18.3**.
- **psycopg 3** (Django 5.2 requires 3.1.8+; use the latest compatible release).
- Supported until April 2028 for Django; Python 3.12 remains in security support.

**Alternative — newest runtime:**

- **Python 3.15.2** (installed, default `python`).
- **Django 6.1.4** (first series supporting 3.15, from 6.1.3).
- **DRF 3.18.3** (3.18.2+ supports Python 3.15).
- **psycopg 3** latest.
- Trade-off: Django 6.1 is not LTS; mainstream support ends April 2027. Plan an upgrade to Django 6.2 LTS when released (April 2027).

**Not acceptable:**

- Python 3.15 with Django 5.2 or 6.0 (unsupported).
- Django 6.0 with Python 3.15 (unsupported).
- Any unpinned `pip install django` in a clean environment without recording the resolved version.

**Micro-version caveat:** Django officially supports the latest micro release of each Python series. 3.12.10 is compatible but may not be the newest 3.12 patch. The implementation baseline should record the exact patch and update within 3.12 before release.

---

## 4. PostgreSQL

| Check | Result |
|---|---|
| Server installed | Yes — PostgreSQL 19 |
| Service | `postgresql-x64-19`, state **Running**, start mode **Automatic** |
| Server binary path | `C:\Program Files\PostgreSQL\19\bin` |
| `psql --version` | `psql (PostgreSQL) 19.0` |
| `pg_isready` | `127.0.0.1:5432 - accepting connections` |
| Listening sockets | `0.0.0.0:5432` and `[::]:5432`, PID 5976 |
| Data directory | `C:\Program Files\PostgreSQL\19\data` (~0.04 GB) |
| `psql` on PATH | No — must be called by full path or added to PATH |
| Project database | **Not created** (intentional; no database creation in this task) |
| Application role | **Not created** (intentional) |
| Credentials tested | No — no password guessing or authentication attempt |

### 4.1 Django/PostgreSQL compatibility

- Django 6.1 requires PostgreSQL 15 or higher and psycopg 3.1.12+ (official database notes).
- Django 5.2 requires PostgreSQL 14 or higher and psycopg 3.1.8+ (official 5.2 database notes).
- PostgreSQL 19.0 is within both declared ranges.

**Residual risk:** PostgreSQL 19 is newer than the Django 5.2.20 release. "14 and higher" is an official support statement, but the combination should be smoke-tested by running migrations and the test suite against PostgreSQL 19 before relying on it. Django 6.1 is closer in release time to PostgreSQL 19. This is a decision point for DR-G07, not a proven incompatibility.

---

## 5. Containers and WSL

| Tool | Finding |
|---|---|
| Docker | Command not found; no Docker service |
| Podman | Command not found; no Podman service |
| WSL | No usable status output; do not rely on WSL for the toolchain |
| Container requirement | None for Phase 3. A local PostgreSQL server already exists. |

Containerisation may be reconsidered for CI or deployment in Phase 6. It must not be introduced merely to appear production-ready.

---

## 6. Disk, memory, and performance implications

| Resource | Value | Implication |
|---|---|---|
| Disk free | 36.91 GB | Sufficient for Python virtual environment, PostgreSQL data, and later Node modules, but not generous. Monitor before adding container images. |
| RAM | 7.9 GB | Enough for PostgreSQL + Django development server + browser; running Docker, Next.js, and a full test suite concurrently may be tight. |
| CPU | 2 cores / 4 threads, i5-6300U | Local test runs and migrations will be usable but not fast. Performance measurements must be labelled as local developer-machine results, not production capacity. |

No performance benchmark was run. No claim about production throughput is made.

---

## 7. Git and repository state

| Check | Result |
|---|---|
| Git executable | 2.56.1.windows.1 |
| Inside a Git work tree | **No** — `fatal: not a git repository` |
| Repository root | None |
| Global Git identity | Configured (values not reproduced here) |
| Working tree contents | `docs/`, `Design/`, `.playwright-cli/` |
| Backend project | None |
| Dependency manifests | None (`requirements.txt`, `pyproject.toml`, `package.json` absent) |
| CI configuration | None |
| `.gitignore` | None |

**Gap:** no version control means no reviewable history, no branch protection, and no reliable rollback. DR-G08 requires initialising Git before implementation, with a `.gitignore` covering:

```text
.env
.env.*
!.env.example
__pycache__/
*.py[cod]
.venv/
venv/
.pytest_cache/
.ruff_cache/
.mypy_cache/
htmlcov/
.coverage
media/
staticfiles/
*.sqlite3
```

No repository was initialised in this remediation, because the task was limited to inspection and documentation.

---

## 8. Repository structure inspected

```text
bn2_workforce/
├── .playwright-cli/
├── Design/
│   └── stitch_bn2_workforce_enterprise_platform/
│       ├── bn2_workforce_design_system.md
│       ├── <23 screen directories>/code.html
│       └── <design-system board image>
└── docs/
    ├── Phase 1 documents (6)
    ├── Phase 2 documents (10)
    ├── PHASE_3_ENTRY_GATE_REPORT.md
    └── Phase 3 remediation documents (this set)
```

No Django project, Python package, Node project, database schema, or test suite exists. The "inspect existing code" step of Phase 3 therefore has no application code to inspect; implementation would start from an empty backend.

---

## 9. Toolchain readiness checklist

| Requirement | Status | Action before implementation |
|---|---|---|
| Supported Python interpreter | Ready (3.12.10 and 3.15.2) | Approve DR-G07 and pin the chosen interpreter |
| Virtual environment support | Ready (`venv` + `ensurepip`) | Create a project-local virtual environment |
| Django/DRF compatibility verified | Ready | Pin exact versions in a lockfile |
| PostgreSQL server | Ready (19.0 running) | Create a least-privilege application role and database after approval |
| PostgreSQL client usability | Partial (not on PATH) | Add `C:\Program Files\PostgreSQL\19\bin` to PATH or use full paths |
| Disk space | Adequate | Monitor; avoid unnecessary container images |
| Git repository | Missing | Initialise and add `.gitignore` |
| CI pipeline | Missing | Create in Phase 3 after project scaffolding |
| Secret management | Not configured | Use environment variables and `.env.example`; never commit secrets |
| Database credentials | Not created | Provision after approval, outside version control |
| Test database strategy | Not configured | Define in `TEST_STRATEGY.md`; test against PostgreSQL |
| Character encoding / time zone | Server default not inspected | Verify UTF-8 and UTC behaviour during database provisioning |

---

## 10. Recommended implementation baseline (pending DR-G07 approval)

```text
OS:            Windows 10 Pro (development only)
Python:        3.12.x (installed 3.12.10; update to latest 3.12 patch)
Django:        5.2.20 LTS (upgrade path to 6.2 LTS in 2027)
DRF:           3.18.3
DB driver:     psycopg 3 (latest compatible; >= 3.1.8 for Django 5.2)
PostgreSQL:    19.0 (local service)
Testing:       pytest + pytest-django (or Django test runner) against PostgreSQL
Lint/format:   ruff (+ formatter)
Versioning:    Git, initialised before code
```

This baseline is a recommendation. It is **not** installed or verified beyond the version-compatibility statements above. Installing dependencies, creating the database, and initialising Git are Phase 3 implementation actions that remain blocked by the entry gate.

---

## 11. What this assessment does not claim

- No dependency installation was tested.
- No Django project was created.
- No migration was run.
- No database was created or connected to with application credentials.
- No benchmark, load test, or security scan was performed.
- No statement is made about production capacity, high availability, or operating-system hardening.
- PostgreSQL 19 + Django 5.2 was not empirically executed; the compatibility statement is based on official declared support ranges and still requires a smoke test.

---

## 12. Sources

| Source | Used for | Accessed |
|---|---|---|
| `https://docs.djangoproject.com/en/5.2/faq/install/` | Python versions supported by Django 5.2 | 2026-12-06 |
| `https://docs.djangoproject.com/en/6.1/faq/install/` | Python versions supported by Django 6.1 (including 3.15 from 6.1.3) | 2026-12-06 |
| `https://docs.djangoproject.com/en/5.2/ref/databases/` | PostgreSQL 14+ and psycopg 3.1.8+ | 2026-12-06 |
| `https://docs.djangoproject.com/en/6.1/ref/databases/` | PostgreSQL 15+ and psycopg 3.1.12+ | 2026-12-06 |
| `https://www.djangoproject.com/download/` | Release and support windows | 2026-12-06 |
| `https://www.django-rest-framework.org/community/release-notes/` | DRF 3.18.x Django/Python support | 2026-12-06 |

---

**End of environment assessment.**

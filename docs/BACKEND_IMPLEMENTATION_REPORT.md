# BN2 Workforce Backend Implementation Report

## Scope and implementation

The backend remains a Django/DRF modular monolith using the existing PostgreSQL schema, `/api/v1/` prefix, and session authentication. Changes use the existing fictional prototype roles and are not an approved BN2 policy. Existing records were not reset or deleted.

Implemented or completed using the existing domain models:

- **Accounts:** session login/logout, current-user/profile, password change, CSRF-checked login, account creation, role assignment, activation/deactivation, session invalidation, and audit events. Newly provisioned accounts are inactive and have unusable passwords until a separate credential-provisioning process is available.
- **Organisation and employees:** department-cycle and reporting-cycle checks, same-organisation and team-membership validation, scoped directory/query access, sensitive-field masking, employment-history entries, status transitions, and archive instead of delete.
- **Recruitment:** openings, candidates, applications, and interviews with role-restricted querysets, validated stage/status transitions, append-only audit history, and no hard-delete API.
- **Onboarding/offboarding:** cases, checklist task assignment/completion, document attachment for required onboarding documents, access-revocation status, asset-return checks, completion rules, and employee archival after offboarding.
- **Attendance:** timezone-aware check-in/out, breaks, schedules, timesheets, scoped attendance history, correction requests and decisions, and database uniqueness/ordering constraints for open sessions and breaks.
- **Leave:** request submission/history, overlap and date validation, approval/rejection, cancellation requests, and approval comments. No entitlement or balance policy was invented.
- **Tasks and daily reports:** assignment and scoped listings, state transitions/history, comments, report submission/review, and audit events.
- **Documents:** metadata and versions, private authenticated downloads, access grants/revocation, extension/MIME/signature checks, and a 5 MiB upload cap. Storage URLs are not returned by the API.
- **Assets:** filtered directory, assignment and return history, assignment constraints, state transitions, and notifications.
- **Platform:** generic approval requests/decisions with self-approval prevention; user-owned notifications and read actions; scoped read-only audit events; and employee-scope-aware dashboard aggregates.

## API paths

Existing and expanded routes include:

- Accounts: `/api/v1/auth/login`, `/logout`, `/me`, `/password/change`, `/users`, `/users/<id>/role`, `/users/<id>/activation`
- Organisation: `/api/v1/organisation/organisations`, `/departments`, `/teams`, `/team-memberships`
- Employees: `/api/v1/employees/`, including `/me`, `/<id>/activity`, `/<id>/archive`, and `/<id>/change-status`
- Recruitment: `/api/v1/recruitment/job-openings`, `/candidates`, `/applications`, `/interviews`, with transition and history actions
- Operations: `/api/v1/operations/onboarding`, `/offboarding`, `/attendance`, `/attendance-corrections`, `/work-schedules`, `/leave-types`, `/leave-requests`, `/tasks`, `/daily-reports`, `/assets`, `/documents`
- Platform: `/api/v1/platform/approvals`, `/notifications`, `/audit`, `/dashboard`

Self-service aliases are also mounted under `/api/v1/` for attendance, leave, tasks, documents, assets, approvals, notifications, and related routes.

## Database changes

Additive migrations were generated and applied without resetting the configured PostgreSQL database:

- `employees.0003_alter_employment_employee`
- `operations.0002_dailyreport_feedback_dailyreport_reviewed_at_and_more`
- `operations.0003_leaverequest_cancellation_reason_and_more`
- `platform_ops.0002_alter_approvaldecision_request`
- `recruitment.0002_alter_application_candidate_and_more`

The changes add attendance correction and work-schedule records, task comments and status history, daily-report review fields, cancellation details, required-document references, stronger attendance/asset constraints, and deletion protection for retained business history.

## Permission and workflow rules

Permissions are enforced by DRF permission classes and server-side queryset scoping. HR-only candidate, onboarding, and offboarding data is not exposed to executive or platform-admin roles by default. IT administrators do not receive confidential HR edit permissions. Employee data is restricted to self, department, team, or HR scope as configured by the prototype role. Sensitive employee fields are limited to HR or the employee themselves. Requesters cannot approve their own leave, attendance correction, or generic approval.

Role names, permissions, workflow states, and demo configurations remain prototype-only; they do not represent formal BN2 policy.

## Verification actually run

The following is the later release-QA verification, superseding the earlier SQLite-only/28-test snapshot above:

- `python backend/manage.py check` — passed; no system-check issues.
- `python backend/manage.py test` — **35 tests passed** using the configured PostgreSQL test database.
- `python backend/manage.py test accounts.tests -v 2` — **13 tests passed**, including auth lifecycle, privilege limits, CSRF, password-reset unavailable behavior, and demo-seed safety.
- `python backend/manage.py makemigrations --check --dry-run` — passed; no changes detected.
- Clean isolated PostgreSQL migrations and repeated demo seeding — passed; both runs preserved record counts. Disposable QA databases were removed.
- Production-like `python backend/manage.py check --deploy` — passed with explicit secure settings supplied through temporary environment variables.

The earlier SQLite-only results and PostgreSQL outage describe a prior run and are no longer the latest test status. The production-like settings check is not deployment or infrastructure certification.

## Remaining limitations

- Password-reset token delivery is intentionally unavailable while the email-provider decision (DR-11) is pending; the endpoint returns an explicit unavailable response.
- Leave types are configurable, but no leave balance, statutory entitlement, or business-specific accrual policy is calculated.
- Recorded offboarding access revocation is a workflow status only; this prototype does not connect to external identity providers or revoke accounts in external systems.
- Document storage is local/private behind authenticated API views; production-grade malware scanning, object storage, key management, and operational retention policies are not included.
- Candidate/application transition history is recorded through append-only audit events rather than adding the still-unapproved candidate-stage-event schema.
- The generic approval foundation records requests and decisions; individual business processes still use their specific workflow endpoints where implemented.
- No production deployment, external integration, browser, or frontend validation was performed for this backend task.

## Run commands

From the repository root, with the project virtual environment and PostgreSQL configured in `.env`:

```powershell
.\.venv\Scripts\python.exe backend\manage.py check
.\.venv\Scripts\python.exe backend\manage.py migrate
.\.venv\Scripts\python.exe backend\manage.py test
.\.venv\Scripts\python.exe backend\manage.py runserver
```

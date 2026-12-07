# Test Strategy

## Current test layers

1. **Django system checks:** `python backend\manage.py check`.
2. **Backend regression suite:** `python backend\manage.py test`; the custom runner discovers the installed application suites when no labels are supplied. Django creates and destroys a dedicated test database.
3. **Focused account/auth tests:** `python backend\manage.py test accounts.tests -v 2`.
4. **Migration drift:** `python backend\manage.py makemigrations --check --dry-run`.
5. **Frontend static checks/build:** from `frontend`, run `npm run typecheck`, `npm run lint`, and `npm run build`.
6. **Browser smoke checks:** use Playwright CLI against the app for observable routes, login/session, navigation, responsive behavior, branding, and browser console/network errors.

## Data safety

- Never run destructive tests against the developer database or production.
- Django tests use the framework-created test DB. Any browser fixture database must be separately named, verified before use, and dropped only after its identity is confirmed.
- Demo seed data is fictional. It is guarded by `DJANGO_DEBUG=True` and a transient `BN2_DEMO_PASSWORD`; do not seed production.
- Do not put credentials, real employee details, cookies, or document contents in test logs/reports.

## Coverage priorities before release

- Auth lifecycle, CSRF and session expiry, protected routes.
- Role/ownership boundaries for every sensitive endpoint.
- Employee and organisation write/read paths.
- Recruitment, onboarding/offboarding, attendance, leave/approval, tasks, documents, assets, notifications, and audit histories.
- Invalid inputs, concurrency/constraints, pagination, upload restrictions, and API error states.
- Browser journeys at desktop/tablet/mobile, including keyboard and screen-reader labels.
- Fresh PostgreSQL migrations, seed repeatability, backup/restore rehearsal, and production deployment configuration.

## Acceptance discipline

Report only executed tests and observed results. Distinguish model/API unit coverage from full user-journey acceptance, and distinguish Django deploy checks from infrastructure security verification. No frontend component test framework is currently configured; do not imply that one ran.

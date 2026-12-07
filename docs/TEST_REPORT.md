# Test Report

**Run date:** 2026-12-07  
**Environment:** Windows, repository `.venv` Python 3.12.10, local PostgreSQL 19 on port 5433, Node.js/npm; test data was fictional.

## Automated checks executed

| Command/check | Result |
|---|---|
| `python backend\manage.py check` | Passed; no system-check issues |
| `python backend\manage.py test` | Passed; 35 tests |
| `python backend\manage.py test accounts.tests -v 2` | Passed; 13 tests |
| `python backend\manage.py makemigrations --check --dry-run` | Passed; no changes detected |
| Clean isolated PostgreSQL migration + repeatable demo seed | Passed in a separate disposable QA database; both seed runs preserved record counts |
| Django `check --deploy` with explicit production-like HTTPS/security environment values | Passed; no issues identified by Django checks |
| `npm run typecheck` | Passed |
| `npm run lint` | Passed |
| `npm run build` | Passed; production routes generated |

The production-like Django check used temporary environment values, not an actual deployed service. A separate missing-secret configuration check failed closed as expected.

## Browser checks actually performed

- Playwright CLI confirmed the official `BN2 SMART` image loads with its accessible text and original proportions on the production-built login screen.
- Login screen contains prototype labeling and no visible Next.js/Vercel starter content. The login page was checked at 390, 768, and 1440 CSS pixels without horizontal overflow in the earlier browser run.
- Against an isolated seeded backend: valid and invalid login, dashboard API data (8 fictional employees), employee directory search (`Avery` returned one result), mobile navigation open/close at 390px, and logout were observed.
- The TodoMVC task requested for CLI validation was completed at `https://demo.playwright.dev/todomvc`; adding “BN2 release QA todo” showed one remaining item. The demo emitted an unrelated favicon 404.
- The final production login page was checked again. It rendered correctly; its session probe logged `ERR_CONNECTION_REFUSED` because Django was intentionally not running for that standalone frontend check. This was an unavailable-backend observation, not an app hydration mismatch.
- After the final profile-menu accessibility change, a targeted 390px Playwright UI check intercepted only `/auth/me` with a fictional response. The profile button exposed the accessible name `Open profile menu for Avery Admin`, the menu opened, and document scroll width equaled viewport width. This is a mocked UI/accessibility check, not an additional authentication/API test.
- Hydration investigation: clean Chrome Guest profile showed no mismatch; the normal profile reproduced an injected `__processed_<UUID>__` attribute. The injecting extension was not isolated.

## Not done / not evidence of acceptance

- No full end-to-end test of all create/edit/archive, recruitment, onboarding/offboarding, attendance, leave approval, tasks/reports, document upload/version/download, asset, or audit workflows.
- No comprehensive role-by-role authorization or malicious-upload test.
- No full tablet/desktop authenticated-shell responsive pass after the last accessibility-label edit; mobile navigation was exercised at 390px. The edit was included in the passing frontend build.
- No component test runner, production deployment, backup/restore rehearsal, performance benchmark, or external integration test exists/runs here.
- Therefore these results do **not** satisfy release acceptance; see [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md).

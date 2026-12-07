# BN2 Workforce Frontend Implementation Report

## Summary

Refactored the prototype from a single client-side page with local-only navigation into a route-based Next.js application. Screens use the Django API through a shared session/CSRF-aware API client; no records are fabricated in the frontend. Module screens and APIs exist, but their existence does not establish that every requested workflow is complete or release-verified.

Later QA used the project's `.venv` and a temporary isolated PostgreSQL database. Selected authenticated journeys (valid/invalid login, dashboard data, employee search, mobile navigation, logout) were observed. Comprehensive end-to-end validation of every module remains incomplete.

## Screens and workflows

- **Authentication:** session login/logout, current-user refresh, invalid-login/API error feedback, and a password-reset request screen that reports the backend's unconfigured state. Password change and personal preferences are available in settings.
- **Dashboard:** employee/status/department totals and recent audit activity from the dashboard API, plus attendance and approval summaries when those APIs are available to the account.
- **Employees:** searchable, filterable, sortable, paginated table and grid; employee creation; profile details, employment history, activity and visible documents; permitted record edits, status transitions and archive action.
- **Organisation:** organisations, departments, teams and team memberships, with create actions shown only to users with the relevant permission.
- **Recruitment:** openings, candidates, applications and interviews, with create and workflow-transition actions constrained by role and API permissions.
- **Onboarding/offboarding:** case creation, checklist tasks, progress, required-document attachment, task completion, access-revocation status and completion actions.
- **Attendance:** check-in/out, breaks, history, timesheets, schedule records and correction requests/review.
- **Leave:** request submission, request history, category configuration visibility, approvals/rejections, cancellation and cancellation review. No entitlement or balance is invented.
- **Tasks and reports:** task creation/assignment, valid status transitions, comments, daily report submission and review.
- **Documents:** metadata, upload/version history and API-mediated downloads. Files are not linked through public storage URLs; upload size/type checks are also enforced by the backend.
- **Assets:** inventory, search/status filter, assignment, returns, status changes and assignment history.
- **Platform:** approvals and decisions, read/unread notifications, read-only audit listing and scope-aware analytics.
- **Profile/settings:** own-profile update, language/time-zone and notification preferences, and password change.

Navigation uses actual routes and permission-aware entries. Personal profile, settings and approval-request submission remain reachable for authenticated users. Unavailable API operations surface errors instead of showing success-shaped fallbacks.

## API integration and security

- `src/lib/api.ts` centralizes the API base URL (`NEXT_PUBLIC_API_URL`, default `http://localhost:8000/api/v1`), `credentials: "include"`, JSON/file requests, CSRF-token retrieval for mutations, and normalized API errors.
- List responses use typed paginated response handling. Employee directory pagination is exposed in the UI.
- Session credentials are not copied into browser storage.
- API permissions remain authoritative; UI visibility is not treated as an authorization control.
- Document downloads go through the authenticated download endpoint. File uploads are limited in the UI and validated again by the backend.

## Branding, accessibility and responsiveness

- Reused the supplied `/brand/bn2-smart-logo.png` through `BrandMark` on login, the sidebar and the compact mobile application header. The logo keeps its proportions and original colors.
- Added BN2 palette and display/interface font tokens to Tailwind's theme. No substitute logo or Next.js/Vercel branding was introduced.
- Used labelled forms, semantic tables, visible focus styles, accessible status/loading/error feedback, keyboard-operable controls and confirmation before employee archival.
- Browser checks at 390px, 768px and 1440px found no horizontal overflow on the login screen. The authenticated shell and module layouts could not be fully checked in a signed-in browser because the API was unavailable.

## Verification performed

| Command/check | Result |
|---|---|
| `npm run typecheck` (from `frontend`) | Passed in final QA |
| `npm run lint` (from `frontend`) | Passed in final QA |
| `npm run build` (from `frontend`) | Passed in final QA; application routes generated |
| Production frontend server/login page | Started; `/login` returned HTTP 200 and rendered BN2 SMART with alt text; current production browser check had no backend server, so its session probe logged connection refused |
| Earlier isolated signed-in browser smoke check | Valid and invalid login, dashboard API data, employee directory search, mobile navigation and logout observed |
| Responsive checks | Login checked at 390/768/1440px earlier; mobile navigation exercised at 390px. Full authenticated tablet/desktop responsive verification remains incomplete |
| Final profile-menu UI accessibility check | At 390px, mocked only the `/auth/me` response; confirmed the button name, menu opening and no horizontal overflow |
| Component/browser test suite | No frontend component-test runner or script is configured; no new test framework was added |

Earlier API-unavailable and missing-Django-environment observations were superseded when QA activated the project `.venv` and started an isolated backend. The browser evidence is limited to the specific flows listed above; it is not a full workflow acceptance run.

## Remaining limitations

1. Restore/activate the backend Python environment with Django installed, start the API and database, then verify real login, permissions and module workflows in a signed-in browser.
2. The backend password-reset endpoint is intentionally unconfigured and returns an unavailable response; the frontend reports that state rather than claiming a reset succeeded.
3. Employee-directory pagination is implemented. Other module lists currently render the first API result page; add per-module pagination controls if those lists exceed the configured page size.
4. The document screen supports metadata, versions, upload and restricted download, but does not yet expose document access-grant administration.
5. Onboarding checklist tasks can be created without an assignee; task assignment itself is available in the general Tasks screen. Account-user selection for onboarding tasks is not exposed by the current API contract.
6. Inter and Playfair Display are declared as font-family stacks with system fallbacks; no font files or external font dependency were added.

## Run commands

```powershell
Set-Location frontend
npm run dev
```

Set `NEXT_PUBLIC_API_URL` to the reachable Django API base URL if it differs from `http://localhost:8000/api/v1`. Start Django and its configured database in the backend's prepared Python environment before signing in.

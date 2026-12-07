# Live Playwright QA Report

## Environment

- Frontend: http://127.0.0.1:3000
- Backend: http://127.0.0.1:8000
- Database: local PostgreSQL 19 on port 5433
- Browser: headed Chrome through Playwright CLI
- Recording: `docs/live-qa/bn2-live-qa.webm`

## Automated verification

- Django system check passed.
- Django migration-drift check passed.
- Full Django suite passed: 42 tests.
- Frontend typecheck passed.
- Frontend lint passed.
- Frontend production build passed.

## Live browser checks

### Authentication

- Live login page loaded with the BN2 SMART brand mark.
- Invalid credentials displayed `Invalid credentials.`.
- Valid temporary fictional account login navigated to `/dashboard`.
- Logout control and protected dashboard behavior were available.

### Modules

Live HTTP route and screenshot checks completed for:

- Dashboard
- Employees
- Organisation
- Recruitment
- Onboarding
- Offboarding
- Attendance
- Leave
- Tasks
- Documents
- Assets
- Notifications
- Analytics
- Audit
- Settings

### Employee directory

- Table and grid views switched successfully.
- Eight API-backed employee records were visible to the temporary HR account.
- Profile links and avatar initials rendered.

### Avatar

- URL preview and save flow reached the backend successfully.
- Remove-avatar confirmation worked.
- Fallback initials were restored after removal.
- Invalid upload and invalid URL cases passed Django tests.

### Internationalisation

- Arabic, English, French, Spanish, Portuguese, German, Simplified Chinese, and Hausa options were visible.
- Selecting Arabic translated navigation and dashboard headings and Arabic-localized dates.
- Document direction and RTL shell behavior were exercised.

### Responsive

- 390 by 844 mobile dashboard rendered without the desktop sidebar.
- Open-navigation control exposed the mobile drawer.
- Desktop dashboard, employee directory, and module screenshots were captured.

## Final console audit

The final live browser console audit returned zero warnings and zero errors after successful login. The earlier unauthenticated and invalid-login network states were expected authentication/error responses.

## Limitations

- Not every destructive workflow was browser-tested; Django workflow tests cover backend behavior.
- Password recovery is locally verified, but real email delivery remains pending provider approval.
- Multi-language catalogue coverage remains partial.
- Private document storage and external email delivery require future infrastructure decisions.

## Remediation regression update

The remediation recording is `docs/live-qa/bn2-remediation-regression.webm`.

Verified:

- Password-reset request displays an enumeration-safe response.
- Invalid reset tokens display a clear invalid/expired state.
- Valid reset confirmation changed the temporary account password.
- Reusing the reset link produced invalid-link behavior.
- Login succeeded with the reset password.
- Public auth routes no longer generate avoidable `/auth/me` 403 console errors.

Final live console audit for the regression session returned zero errors and zero warnings.

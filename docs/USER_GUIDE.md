# Prototype User Guide

The application is a fictional-data prototype. Its role names, permissions, workflow statuses, and demo leave types are not approved BN2 policy.

## Sign in

Run the API and frontend using [SETUP_GUIDE.md](SETUP_GUIDE.md), seed demo data if needed, and sign in with one of the fictional account emails listed in the repository [README](../README.md). The password is the value supplied through `BN2_DEMO_PASSWORD`; there is no shared default password.

Use the profile menu to access personal settings or sign out. Invalid credentials and unavailable API responses are presented as errors. Password change is available for authenticated users. Forgot-password requests return an explicit unavailable response because no email delivery provider is configured.

## Available screens

Authenticated navigation currently exposes:

- Dashboard summaries and recent activity.
- Employee directory and profile pages.
- Organisation, departments, teams, and memberships.
- Recruitment openings, candidates, applications, and interviews.
- Onboarding and offboarding cases/checklists.
- Attendance, schedules, and correction workflows.
- Leave requests and approval actions.
- Tasks and daily reports.
- Documents and assets.
- Approvals, notifications, audit events, analytics, profile, and settings.

Screens and APIs exist for these areas, but not every end-to-end business journey has been verified for release. See [TEST_REPORT.md](TEST_REPORT.md) for what was actually exercised. Missing or unsupported operations should show an unavailable/error state rather than be treated as completed.

## Important limitations

- The dashboard displays API-provided data, not company statistics.
- Directory lists support search and page navigation; not every module list has pagination controls.
- Password reset is not configured.
- Offboarding does not revoke external identity, application, or device access.
- Documents use local media storage in this prototype; access depends on authenticated backend endpoints. Do not store real personal information or deploy this storage setup publicly.
- There is no payroll/compensation feature. Leave configuration does not calculate entitlements.
- User roles and all demo records are fictional; no feature should be interpreted as an official company rule.

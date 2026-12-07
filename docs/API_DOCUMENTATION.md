# API Overview

The API is a Django REST Framework session-authenticated service under `/api/v1/`. The routes below are derived from the current URL configuration; authorization, available actions, and writable fields depend on the server-side viewset permissions and serializers. This is an overview, not a complete OpenAPI schema.

## Authentication and request conventions

- Session authentication uses cookies (`credentials: include` from the web client).
- Obtain a CSRF token from `GET /api/v1/auth/csrf` before mutating requests; send the returned token in `X-CSRFToken`.
- Login is `POST /api/v1/auth/login`; logout is `POST /api/v1/auth/logout`; current user is `GET /api/v1/auth/me`.
- `POST /api/v1/auth/password/change` changes the authenticated user's password.
- `POST /api/v1/auth/password/reset` currently responds as unavailable; no email reset is configured.
- Standard collection/detail routes use DRF router conventions (`GET` list/detail, `POST` create, and supported `PUT`/`PATCH`/`DELETE` actions). Individual viewsets may restrict methods or add actions; a route existing does not imply access is allowed.
- The default page size is 20. Clients should follow pagination links/metadata returned by the API rather than assume all rows fit on one page.
- Errors use the central DRF exception handler and are not success responses.

## Health

`GET /api/v1/health` returns a basic service status JSON response without authentication. It is a liveness response only; it does not prove that the database, media storage, or all dependencies are ready.

## Route groups

| Prefix | Resources |
|---|---|
| `/api/v1/auth/` | `csrf`, `login`, `logout`, `me`, `password/change`, `password/reset`, `preferences`, `users`, `users/{id}/role`, `users/{id}/activation`, `roles` |
| `/api/v1/organisation/` | `organisations`, `departments`, `teams`, `team-memberships` |
| `/api/v1/` | `employees` (including self/profile, activity, archive, and status actions) |
| `/api/v1/recruitment/` | `job-openings`, `candidates`, `applications`, `interviews` |
| `/api/v1/operations/` | `onboarding`, `offboarding`, `attendance`, `attendance-corrections`, `work-schedules`, `leave-types`, `leave-requests`, `tasks`, `daily-reports`, `assets`, `documents` |
| `/api/v1/platform/` | `approvals`, `notifications`, `audit`, `dashboard` |

Self-service aliases for several operations/platform resources are mounted at `/api/v1/` as well. Use the frontend API client or Django URL configuration for exact registered paths and custom action names.

## Security and data handling

- Default API permission is authenticated-only; individual endpoints further scope data by role, team, department, ownership, or workflow.
- Login and mutations are subject to CSRF checks. CORS credentials are enabled only for explicitly configured origins in non-development deployments.
- Audit events are exposed read-only through the API. Document downloads use authenticated endpoints; raw storage URLs are not returned.
- Do not log session cookies, CSRF tokens, passwords, private document contents, or personal data.

## Schema and versioning

The route prefix is versioned as `v1`. No generated OpenAPI/Swagger contract is configured in this repository. Contract changes should be documented alongside serializers, permission tests, and consumer updates.

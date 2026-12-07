# BN2 Workforce — Frontend Architecture

**Status:** Phase 1 deliverable / proposed architecture  
**Scope:** React + TypeScript + Next.js frontend for the Django REST API  
**Constraint:** Preserve the Stitch design system. Do not introduce a second visual language.

---

## 1. Objectives

The frontend must:

- Implement all 23 designed screens with the existing BN2 Workforce visual system.
- Provide real, permission-aware workflows against the Django API.
- Handle loading, empty, error, validation, permission-denied, and session-expired states.
- Be keyboard accessible and responsive.
- Avoid fake success, dead navigation, and hardcoded production data.
- Remain maintainable by a small engineering team supporting approximately 100 users.
- Behave predictably across office, remote, and international working arrangements.

Non-objectives for the initial release:

- Micro-frontends.
- Offline-first operation.
- A native mobile app.
- A design-system rewrite.
- Dark mode (not designed in the export).
- Real-time collaboration/websockets unless a confirmed requirement emerges.

---

## 2. Architecture decisions

| ID | Decision | Rationale | Status |
|---|---|---|---|
| ADR-FE-001 | Use Next.js App Router. | Server rendering for the authenticated shell, route-level code splitting, good fit for a CRUD-heavy enterprise app. | Proposed |
| ADR-FE-002 | TypeScript `strict` with no undocumented `any`. | The domain has many statuses and permissions; type safety prevents whole classes of UI bugs. | Proposed |
| ADR-FE-003 | Retain Tailwind CSS as a build-time styling system, driven by the extracted tokens. | The entire export is utility-first Tailwind; introducing CSS-in-JS or a component kit would fight the source of truth. | Proposed |
| ADR-FE-004 | Use Radix UI primitives for dialog, dropdown, tabs, and similar accessible behaviour; style them with BN2 tokens. | Accessibility behaviour is hard to get right; Radix supplies behaviour without imposing visual design. No Radix theme is used. | Proposed |
| ADR-FE-005 | Use React Hook Form + Zod for forms. | Typed validation, field-level errors, good fit with server error mapping. | Proposed |
| ADR-FE-006 | Use TanStack Query for client-side server-state (interactive lists and mutations) while using Server Components for initial reads. | Gives cache invalidation and mutation state without inventing a bespoke data layer. Keep client boundaries small. | Proposed |
| ADR-FE-007 | Authenticate with Django session cookies (HttpOnly, Secure, SameSite) + CSRF, not browser-stored JWT. | Safer default; avoids token theft via XSS/localStorage. SSO can be added through the backend IdP integration. | Proposed |
| ADR-FE-008 | Generate API types from the Django OpenAPI schema; do not hand-maintain duplicate request/response types. | Prevents drift between Django serializers and the frontend. | Proposed |
| ADR-FE-009 | Store list state (page, search, filters, sort, tab) in the URL. | Shareable/bookmarkable views, browser back/forward support, easier testing. | Proposed |
| ADR-FE-010 | No global client state library (Redux/Zustand) initially. | Server state is handled by the query layer; local UI state is local. Avoid unnecessary complexity. | Proposed |
| ADR-FE-011 | Self-host fonts, icons, and image assets. | Removes CDN availability/privacy risk and supports a strict CSP. | Proposed |
| ADR-FE-012 | Permission checks are server-authoritative; the UI uses a `Can` helper only for presentation. | Hiding UI is not security. Every endpoint enforces permissions. | Mandatory |
| ADR-FE-013 | Every visible navigation item resolves to a real route; no `href="#"` or dead links. | The audit found all 221 anchors dead. This cannot be repeated. | Mandatory |
| ADR-FE-014 | Test with Vitest + Testing Library, Playwright, and axe; no test claims without execution. | Required quality gate. | Mandatory |

### 2.1 Rejected alternatives

| Alternative | Why rejected |
|---|---|
| Plain React SPA with client-side routing only | Worse initial load, weaker auth/session boundaries, more custom plumbing. |
| CSS Modules as the primary styling system | The source is Tailwind-first; a parallel system would cause drift and slow migration. CSS Modules may be used only for isolated cases such as print styles. |
| A third-party themed component library (MUI, Ant, Bootstrap) | Would override the BN2 visual identity and require extensive overrides. |
| Tailwind CDN in production | Not production-safe; no build-time purge, CSP friction, third-party risk. |
| JWT in `localStorage` | Exposes tokens to XSS; session cookies are the safer default for this application. |
| Redux for all state | Unnecessary for the scale and data model. |
| Micro-frontends | Unjustified for ~100 users and a modular monolith backend. |
| Client-side loading of the full employee/document corpus | Privacy and performance risk; use server-side pagination and scoped endpoints. |
| Building custom accessible primitives from scratch for every overlay | High defect risk; use a vetted unstyled primitive. |

---

## 3. Stack

| Layer | Choice | Notes |
|---|---|---|
| Framework | Next.js App Router, current stable at implementation time | Pin exact versions in `package.json` and lockfile. |
| Language | TypeScript, `strict: true` | `noUncheckedIndexedAccess` recommended. |
| UI styling | Tailwind CSS, build-time, token-driven | Preserve BN2 class names and values. |
| Accessible primitives | Radix UI (dialog, dropdown, tabs, tooltip, etc.) | Style with tokens; no default Radix theme. |
| Icons | Material Symbols Outlined, self-hosted/subset | Preserve the existing icon language. |
| Forms | React Hook Form + Zod | Server errors mapped into field errors. |
| Server state | TanStack Query for client interactions; Server Components for initial reads | Invalidate on mutation. |
| API types | OpenAPI-generated TypeScript types | Generated from Django schema. |
| Unit/component tests | Vitest + Testing Library + jest-axe | Fast feedback. |
| E2E tests | Playwright + axe | Critical workflows and accessibility smoke tests. |
| Linting | ESLint + TypeScript ESLint | CI gate. |
| Formatting | Prettier | CI check. |
| Package manager | pnpm or npm, one choice committed | Lockfile required. |

### 3.1 Dependency discipline

Add a dependency only when it removes meaningful risk or complexity. Initial justified dependencies:

- `next`, `react`, `react-dom`
- `typescript`
- `tailwindcss`, `postcss`, `autoprefixer`
- `@radix-ui/react-dialog`, `@radix-ui/react-dropdown-menu`, `@radix-ui/react-tabs` (and only the primitives actually used)
- `react-hook-form`, `zod`, `@hookform/resolvers`
- `@tanstack/react-query`
- `clsx`, `tailwind-merge`
- `vitest`, `@testing-library/react`, `@testing-library/user-event`, `jest-axe`
- `@playwright/test`
- `openapi-typescript` (development)

Do **not** add a charting library until a real accessible chart requirement is confirmed. The current analytics screen uses CSS bars; a simple accessible bar component is sufficient initially.

---

## 4. Routing architecture

### 4.1 Route groups

```text
src/app/
  (auth)/
    layout.tsx
    login/page.tsx
    forgot-password/page.tsx
    reset-password/[token]/page.tsx
  (app)/
    layout.tsx                # authenticated AppShell
    page.tsx                  # /
    employees/...
    onboarding/...
    offboarding/...
    workspace/page.tsx
    tasks/page.tsx
    attendance/page.tsx
    leave/page.tsx
    documents/...
    identity/page.tsx
    assets/page.tsx
    recruitment/page.tsx
    analytics/page.tsx
    audit/page.tsx
    organisation/page.tsx
    settings/profile/page.tsx
  layout.tsx
  error.tsx
  not-found.tsx
  loading.tsx
```

### 4.2 Route map

| Screen | Route | Notes |
|---|---|---|
| Executive Dashboard | `/` | Permission-scoped aggregate data. |
| Employee Directory | `/employees` | `?page=&search=&department=&country=&status=&type=&view=table|grid` |
| Employee Profile | `/employees/[employeeId]` | `?tab=overview|personal|employment|documents|tasks|attendance|performance|equipment|access|history` |
| Add / Edit Employee | `/employees/new`, `/employees/[employeeId]/edit` | Same form component, different mode. |
| Onboarding Management | `/onboarding` | Queue. |
| Onboarding Details | `/onboarding/[processId]` | Checklist and provisioning. |
| Employee Workspace | `/workspace` | Personal self-service. |
| Task & Daily Reports | `/tasks` | `?view=tasks|reports&status=&assignee=&page=` |
| Attendance Management | `/attendance` | `?date=&timezone=&employee=&page=` |
| Offboarding Management | `/offboarding` | Queue. |
| Offboarding Details | `/offboarding/[processId]` | Clearance and archive. |
| Document Management | `/documents` | `?category=&search=&page=` |
| Document Details | `/documents/[documentId]` | Preview, versions, access. |
| Identity & Access | `/identity` | Accounts, roles, revocations. |
| Leave & Admin Requests | `/leave` | `?status=&type=&page=`; admin approval scope. |
| Asset Management | `/assets` | `?category=&status=&assignee=&page=` |
| Recruitment Management | `/recruitment` | `?stage=&role=&country=&page=` |
| Workforce Analytics | `/analytics` | Permission-scoped reports. |
| Audit Logs | `/audit` | `?actor=&category=&outcome=&from=&to=&page=` |
| Department & Organisation | `/organisation` | Department cards/hierarchy. |
| Personal Settings | `/settings/profile` | Contact, locale, notifications, sessions. |
| Login | `/login` | `?next=` validated against allowlist. |
| Forgot Password | `/forgot-password` | Enumeration-safe. |
| Reset Password | `/reset-password/[token]` | Time-limited token; no token in logs. |

### 4.3 No dead destinations

Navigation items without an implemented route must not be rendered as links. Options:

1. Omit until implemented.
2. Render as a disabled item with an explanation and no navigation.
3. Add a real route with an explicit "not available in this release" page.

Never use `href="#"` or link to an unrelated screen to simulate functionality.

### 4.4 Deep links and return paths

- Validate `next` against a same-origin allowlist; never redirect to arbitrary external URLs.
- Preserve list filters when navigating to detail and back.
- Employee/document/process IDs are opaque to the UI; do not infer permissions from them.

---

## 5. Rendering strategy

### 5.1 Server Components by default

- `(app)/layout.tsx` fetches the authenticated principal and permission set.
- Page-level server components fetch initial data.
- Static chrome (sidebar, top bar, page headers) renders on the server.
- Client components are used only for interactivity: filters, tables, tabs, forms, dialogs, menus, charts with interaction.

### 5.2 Client boundaries

- Keep `'use client'` at the smallest practical boundary.
- Do not mark a whole page client because one filter is interactive.
- Pass serializable data from server components to client components.
- Do not pass secrets, raw session tokens, or unrestricted API clients to the client.

### 5.3 Loading, error, and not-found

- `loading.tsx` uses layout-matching skeletons.
- `error.tsx` provides a safe message and retry.
- `not-found.tsx` handles unknown records/routes without leaking existence.
- Global error boundary must not render stack traces or internal IDs.
- Session expiry is handled as a first-class state, not a generic error.

---

## 6. Design-system implementation

### 6.1 Token source

- `src/styles/tokens.ts` contains the exact extracted values.
- `tailwind.config.ts` imports those values.
- `src/styles/tokens.css` exposes CSS custom properties for non-Tailwind needs.
- Components consume Tailwind token classes and semantic CSS variables; no raw hex values.

### 6.2 Styling rules

- Use build-time Tailwind; remove the CDN.
- Preserve BN2 token names during migration.
- Use `clsx` + `tailwind-merge` through a single `cn()` utility.
- Do not construct Tailwind class names dynamically from fragments; use static variant maps so the compiler can see them.
- No arbitrary values for colours, spacing, radii, or type.
- CSS Modules only for isolated cases that cannot be expressed cleanly with tokens (for example, print styles). Do not create a second styling system.

### 6.3 Icons and fonts

- Self-host Inter and Playfair Display through `next/font/local` or an approved local font pipeline.
- Self-host/subset Material Symbols.
- Provide an `Icon` component that maps a controlled icon name to the font ligature or an SVG sprite.
- Decorative icons are `aria-hidden`; icon-only controls require an accessible name.
- Do not switch to another icon library.

### 6.4 Images

- Replace remote AIDA images with local, licensed/generated fictional avatars.
- Use `next/image` with explicit dimensions and appropriate sizes.
- Do not reuse one photo for multiple employees.
- Do not expose real employee photos in a demo environment without consent.

---

## 7. Data layer

### 7.1 API client

Create one typed client in `src/lib/api`:

```ts
interface ApiError {
  status: number;
  code: string;
  message: string;
  fieldErrors?: Record<string, string[]>;
  requestId?: string;
}

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE';
  body?: unknown;
  query?: Record<string, string | number | boolean | undefined>;
  signal?: AbortSignal;
}
```

Requirements:

- Base path `/api/v1` through a same-origin reverse proxy in production and a Next rewrite in development.
- `credentials: 'include'` for session cookies.
- Automatic CSRF header for unsafe methods.
- JSON parsing and typed error normalization.
- Request ID propagation for support/audit correlation.
- No secrets or internal URLs exposed to the browser.
- Server-side calls forward the incoming cookie header; never construct an authenticated session from a client-supplied role.

### 7.2 OpenAPI contracts

- Django publishes the OpenAPI schema.
- CI generates TypeScript types.
- A contract check fails if the committed generated types are stale.
- Frontend types for API payloads are generated, not hand-written.
- Form schemas may be hand-written Zod for UX validation, but final authority is the server.

### 7.3 Pagination, filtering, ordering

Use a consistent query contract:

```text
?page=1&page_size=25&search=...&ordering=-created_at&department=...&status=...
```

- Server-side pagination for all large lists.
- Page size bounded (e.g. 10–100).
- Ordering allowlist on the backend.
- Filter values validated.
- URL params are the source of truth for list state.
- Counts and ranges are rendered from the response, not inferred from the current page.

### 7.4 Caching

- Server Components may use Next.js caching only for genuinely public/static data.
- Employee, document, leave, audit, and identity data are private and must not be cached in shared caches unless explicitly scoped by user/permission.
- TanStack Query client cache is invalidated after mutations.
- Do not cache sensitive data in service workers or `localStorage`.

### 7.5 File access

- Documents are fetched through short-lived signed URLs issued by the backend after an authorization check.
- Never expose object-storage bucket URLs or credentials.
- Downloads are permission-checked and audited.
- Preview iframes/objects are sandboxed; HTML/SVG previews require sanitization or a safe renderer.
- Do not embed private document content in HTML pages or client logs.

---

## 8. Authentication and session architecture

### 8.1 Preferred model

- Django session authentication with an HttpOnly, Secure, SameSite cookie.
- CSRF token cookie + `X-CSRFToken` header for unsafe methods.
- Same-origin deployment (or reverse proxy) so cookies and CSRF behave predictably.
- No access/refresh tokens in `localStorage` or `sessionStorage`.
- No role or permission values trusted from the client.

### 8.2 Login flow

1. User submits credentials over HTTPS to the backend auth endpoint.
2. Backend validates, applies throttling/lockout/MFA policy, creates a session, sets the cookie.
3. Frontend fetches `/api/v1/auth/me` for the principal and permissions.
4. User is redirected to a validated `next` URL or the dashboard.

### 8.3 Session expiry and revocation

- A 401 from any request triggers a session-expired flow.
- Preserve the current path for post-login return.
- Do not show a generic error for an expired session.
- Revoked sessions are rejected server-side immediately.
- The UI must not keep stale permission state after a 401/403; refetch the principal or clear the cache.

### 8.4 SSO and MFA

- SSO is a backend/IdP concern. The frontend may render a "Continue with SSO" action that redirects to the backend's OIDC/SAML endpoint.
- Do not claim SSO or MFA is active until the integration is configured and verified.
- If no IdP is configured, the SSO control must be absent, disabled, or explicitly labelled as unavailable.
- MFA challenge screens are backend-driven; do not fake an MFA state.

### 8.5 Route protection

- Next.js middleware may redirect unauthenticated users for UX.
- Middleware is **not** the authorization boundary.
- Every Django endpoint enforces authentication and permissions.
- Server components should handle 401/403 from the API and render the appropriate state.

---

## 9. Authorization and permissions in the UI

### 9.1 Principal shape

The backend should expose the authenticated principal with:

- User ID
- Employee ID (if linked)
- Display name
- Role(s)
- Permission set or permission version
- Allowed scope (self/team/department/organisation)
- Session metadata (without secrets)

### 9.2 UI rules

- Navigation is filtered by permission.
- Actions are hidden or disabled based on permission.
- A disabled action explains why.
- A 403 from the API always wins over optimistic UI.
- Do not infer permission from a role label in the client.
- Do not use the presence of an employee ID or document ID as authorization.

### 9.3 Sensitive fields

- HR-only fields render only when the API includes them for the current principal.
- The UI must not receive restricted fields and then hide them with CSS.
- Field-level access is enforced in serializers/selectors.
- Access to restricted records is audited.

---

## 10. Forms and validation

### 10.1 Standard

- React Hook Form for state and submission.
- Zod for client-side shape/UX validation.
- Server validation remains authoritative.
- Field errors from the API map to the correct form field.
- Form-level errors appear in an alert/live region.
- Submit is disabled while pending; double submission is prevented.
- Unsaved-changes warning when navigating away from a dirty form.
- Success is shown only after the server confirms.

### 10.2 Form patterns

- `FormField` wrapper for label, description, error, required.
- `FormSection` for grouped fields.
- `FormActions` for cancel/save.
- `SearchableSelect`/`Combobox` for manager, department, employee selection at scale.
- Date inputs submit ISO values.
- File inputs use the shared upload component.

### 10.3 Destructive actions

- Require an explicit confirmation dialog naming the record and consequence.
- Use a danger button, not a primary yellow button.
- Revoke/suspend/archive actions must show the resulting state and audit implication.

---

## 11. State management

| State | Location |
|---|---|
| Authenticated principal | Server component/query cache; refetched on auth events. |
| List filters/page/sort/tab | URL search params. |
| Server data | Server Components + TanStack Query cache. |
| Form state | React Hook Form. |
| Dialog/menu open state | Local component state. |
| Toasts | Local provider. |
| Sidebar mobile open state | Local shell state. |
| Theme | Not implemented; no dark mode in design. |

Rules:

- Do not duplicate server data into a global store.
- Do not store permissions in a mutable client-only store that can outlive a session change.
- Clear sensitive query caches on logout/session expiry.

---

## 12. Security architecture (frontend responsibilities)

- HTTPS only in production.
- Strict Content-Security-Policy with nonces; no inline scripts.
- No `dangerouslySetInnerHTML` except a reviewed, sanitized renderer for trusted rich content.
- No secrets in `NEXT_PUBLIC_*` variables.
- Server-only environment variables for API credentials.
- CSRF protection on all unsafe requests.
- Same-origin API proxy; locked-down CORS.
- File type/size validation on the client for UX; server validation is authoritative.
- Signed, time-limited document URLs.
- No PII in client logs, analytics, URLs, or error messages.
- No tokens in `localStorage`/`sessionStorage`.
- Dependency audit and lockfile review in CI.
- Session revocation reflected promptly.
- Rate-limit and lockout feedback handled without account enumeration.
- Password reset responses are generic.

See `docs/SECURITY.md` in a later phase for the full security model.

---

## 13. Accessibility architecture

Target: **WCAG 2.2 AA**.

- Semantic HTML first.
- Accessible primitives for overlays/tabs/menus.
- Visible focus for every interactive element.
- Skip-to-content link in `AppShell`.
- Keyboard support for tables, tabs, menus, dialogs, and mobile navigation.
- Labels for all form controls; placeholders are not labels.
- Error messages programmatically associated and announced.
- Loading/empty/error states announced where appropriate.
- `prefers-reduced-motion` respected.
- Colour contrast verified against the token palette.
- No colour-only status.
- Minimum 44×44px touch targets for primary mobile actions.
- Automated axe checks in component and E2E tests.
- Manual keyboard and screen-reader passes for critical workflows.

---

## 14. Performance architecture

The target is approximately 100 users, with potential growth. Do not add distributed infrastructure to the frontend.

- Build-time Tailwind and route-level code splitting.
- Server Components for initial reads.
- Server-side pagination for all large lists.
- Avoid N+1 API requests; batch or use scoped endpoints.
- Self-hosted fonts with `next/font`.
- Optimized local images with explicit dimensions.
- Lazy-load heavy previews/editors.
- Use skeletons instead of blocking spinners for page-level data.
- Avoid client-side filtering of large datasets.
- Add virtualization only if a measured list requires it.
- Measure Core Web Vitals in a real environment before optimizing further.
- Do not add Redis/Celery or other backend infrastructure for frontend convenience.

### 14.1 Budgets (initial targets, to be validated)

| Metric | Target |
|---|---:|
| Initial JS for the authenticated shell | Keep small; audit with bundle analyzer. |
| Route-level JS | Split per feature; no single mega-bundle. |
| LCP on representative pages | Evaluate after implementation; target good Core Web Vitals. |
| Table page size | 25–50 rows by default. |
| API round trips for a list view | One list request plus necessary lookups, no per-row fetches. |

These are targets, not measured results. No performance claim is made in Phase 1.

---

## 15. Internationalisation, time zones, and formatting

- The screens are English; the design board is French. English is the initial UI language unless product confirms otherwise.
- Externalize user-facing strings in feature modules or a message catalogue so a future locale can be added without rewriting components.
- Do not add an i18n framework until multilingual UI is a confirmed requirement.
- Use `Intl.DateTimeFormat`, `Intl.NumberFormat`, and a shared currency formatter.
- Store timestamps in UTC; render in the user's configured time zone.
- Show the time zone when a time could be ambiguous.
- Do not assume one holiday calendar or one work schedule.
- Use `DD MMM YYYY` for human-readable dates and ISO for audit/machine contexts, consistently within a module.

---

## 16. Error and empty-state architecture

Every route must define:

| State | Behaviour |
|---|---|
| Loading | Layout-matched skeleton; `aria-busy`. |
| Empty (no records) | Explanation + primary action if permitted. |
| Empty (no matches) | Clear filters action. |
| Error | Human message + retry + support reference. |
| 401 | Session-expired flow; return path preserved. |
| 403 | Permission-denied page; no record leakage. |
| 404 | Not-found page. |
| 409 | Conflict explanation (e.g. stale edit). |
| 422 | Field-level validation errors. |
| 429 | Rate-limit message with retry guidance. |
| Offline/network | Retry and connection guidance. |

No route may render a blank screen or a raw stack trace.

---

## 17. Testing architecture

### 17.1 Unit and component

- Vitest + Testing Library.
- Test primitives, variants, keyboard behaviour, labels, error states, disabled/loading.
- jest-axe in component tests.

### 17.2 Integration

- Render feature modules with a mocked API layer (MSW or equivalent) for success/empty/error/403/422.
- Test form validation and server-error mapping.
- Test permission-aware rendering with different principals.
- Test URL-state behaviour.

### 17.3 End-to-end

Playwright covers the critical workflows:

1. Login and logout.
2. Employee creation and update.
3. Onboarding.
4. Attendance check-in/out.
5. Task creation/completion.
6. Daily report submission.
7. Leave request and approval.
8. Document upload/access.
9. Offboarding.
10. Account suspension/access revocation.
11. Audit history.
12. Permission-denied and session-expired paths.

### 17.4 Quality gates

- Type check.
- Lint.
- Unit/component tests.
- E2E critical path.
- axe checks.
- Link checker (no dead internal links).
- No unexplained console errors.
- No unexplained test skips.
- No committed secrets.
- Contract check against OpenAPI.

No test result will be claimed unless the test was actually executed.

---

## 18. Observability and operations

- Route error boundaries.
- Structured client error reporting with a request ID, without PII.
- Backend remains the source of audit/security events.
- Do not log passwords, tokens, document contents, salaries, IBANs, or health data.
- Correlate frontend errors with backend request IDs where available.
- Health/status page for deployment verification.
- Feature flags for unavailable integrations (SSO, SCIM, external provisioning) default to off.

---

## 19. Migration strategy from the Stitch export

### 19.1 Preconditions

Before screen migration starts:

- Phase 2 SRS accepted.
- API contract and permission model defined.
- Token module and component primitives implemented.
- App shell/navigation config implemented.
- Real auth flow available.
- Demo data policy agreed.

### 19.2 Sequence

1. **Design foundation** — tokens, typography, icons, fonts, base styles.
2. **Primitives** — buttons, fields, cards, badges, tables, tabs, dialogs, states.
3. **Shell** — AppShell, Sidebar, TopBar, MobileNav, AuthLayout.
4. **Auth** — login, reset, session-expired, permission-denied.
5. **Dashboard** — read-only aggregates; establishes data fetching and KPI patterns.
6. **Employees** — directory, profile, add/edit; establishes tables, filters, forms, tabs.
7. **Onboarding / offboarding** — checklists and workflows.
8. **Attendance / tasks / reports** — time zones, forms, tables.
9. **Leave / documents / assets** — approvals, uploads, signed access.
10. **Identity / recruitment / analytics / audit** — sensitive data, permissions, exports.
11. **Settings** — self-service and session revocation.
12. **Hardening** — accessibility, performance, error states, visual regression.

At every step:

- Replace every inert control with a real action or an explicit unavailable state.
- Remove all `href="#"`.
- Add loading/empty/error/permission states.
- Add tests.
- Compare against the source screen for visual parity.

### 19.3 Definition of done for a migrated screen

- Route exists and is linked from navigation.
- Data comes from the API, not hardcoded records.
- Every control performs its action or is explicitly unavailable.
- Permissions are enforced by the API and reflected in the UI.
- Loading, empty, error, 403, and validation states exist.
- Keyboard and screen-reader paths work.
- Responsive behaviour is verified at 360/768/1024/1440.
- No console errors.
- Tests pass; results reported.
- Visual parity reviewed against the Stitch screen.

---

## 20. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Visual drift during component extraction | Token module, visual regression, design review per screen. |
| Tailwind class purging breaks dynamic variants | Static variant maps, no string concatenation. |
| Client components creep across the app | Server Components by default; review `'use client'` boundaries. |
| Session/CSRF misconfiguration | Same-origin proxy, documented auth flow, integration tests. |
| Permission bugs | Backend enforcement, permission matrix tests, 403 E2E. |
| Over-fetching sensitive data | Scoped selectors/serializers, server pagination, no client-side filtering of full datasets. |
| Dead links reappear | Typed route map + automated link checker. |
| Fake integration states survive | Feature flags default off, explicit unavailable labels. |
| Mobile tables unusable | Per-module responsive table strategy. |
| Missing design states | Design them with existing tokens before feature completion. |
| Dependency bloat | Document each dependency; remove unused ones. |

---

## 21. Open decisions required before implementation

1. **Identity provider:** Is there a real Google Workspace, Microsoft 365, Okta, or other IdP to integrate, or is the first release local-auth only?
2. **Auth transport:** Confirm Django session-cookie auth vs an approved OIDC flow. If a separate frontend/backend origin is required, define the proxy and cookie domain.
3. **Jurisdictions and retention:** Confirm countries, legal retention, and holiday calendars before modelling leave/attendance/offboarding.
4. **Demo mode:** Confirm whether the product needs a visible demo environment/banner and seeded fixtures.
5. **Unavailable navigation:** Confirm whether unfinished destinations should be omitted or shown as disabled.
6. **Component sheets:** Supply the missing `components/*.html` files if available; otherwise approve reconstruction from screen evidence.
7. **Brand assets:** Confirm licensing/replacement strategy for the remote headshots.
8. **Localisation:** Confirm whether English-only is acceptable for the first release.

These decisions materially affect routing, security, data handling, and scope. They should be resolved during Phase 2 or early Phase 3, before implementation hardens.

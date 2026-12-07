# BN2 Workforce — Phase 1 Frontend Audit

**Status:** Phase 1 deliverable  
**Audit date:** 2026-12-05  
**Source inspected:** `Design/stitch_bn2_workforce_enterprise_platform/`  
**Audit type:** Static source inspection of the Google Stitch export  
**Implementation status:** No React, backend, or database code has been started.

---

## 1. Executive summary

The export contains a complete set of **23 designed screens**, one design-system document, and one design-system board image. The visual language is consistent and well-defined: BN2 Navy, BN2 Yellow, Bleu BN2, Inter, Playfair Display, a 4/8px spacing scale, restrained radii, and flat enterprise surfaces.

However, the export is a **presentation prototype**, not an application:

- All 23 screens are standalone HTML files named `code.html` in snake_case folders.
- There are **no local CSS files, JavaScript modules, component files, image assets, fonts, or package manifests**.
- The design-system document references six component specification files in `components/`; those files were not supplied.
- All data is hardcoded sample content.
- There are **no network calls** (`fetch`, XHR, Axios, form actions, or storage access).
- **0 of 221 anchors resolve to an existing file** when the export is served statically. **79** anchors are `href="#"`.
- Only **four tiny JavaScript behaviours** exist: password visibility, a fake reset-success panel, directory table/grid switching, and profile tab switching.
- The mobile navigation button exists on every app screen but has no handler. Below the `lg` breakpoint, the sidebar is hidden and there is no drawer.
- Authentication screens are visual only. The sign-in and SSO controls navigate to the dashboard; the reset form displays a success panel without sending anything.
- The screens claim integrations and controls that do not exist: SAML, MFA enforcement, Google Workspace SSO, Okta, SCIM, AWS IAM revocation, GitHub Enterprise provisioning, and hardware-key authentication.

The correct next step is **not** to copy this HTML into React. The correct next step is to preserve the verified design system, extract a canonical component architecture, define the real routes and states, and then build the application against the Django API.

---

## 2. Audit method and limitations

### 2.1 Method

The audit was performed by:

1. Enumerating the repository and export tree.
2. Reading the design-system Markdown in full.
3. Reading and parsing every one of the 23 `code.html` files.
4. Comparing the repeated Tailwind configuration blocks.
5. Extracting navigation targets, forms, controls, tables, ARIA attributes, images, and inline scripts.
6. Resolving every local `href` against the actual file tree.
7. Inspecting the design-system board image as supplemental visual evidence.
8. Calculating token and contrast values where the source provided exact colours.

### 2.2 Limitations

The following were **not** performed in Phase 1 and are therefore **unknown**:

- Browser rendering, cross-browser layout verification, and visual-regression comparison.
- Lighthouse, axe, screen-reader, keyboard-only, or WCAG conformance testing.
- Mobile-device testing.
- Runtime performance measurement.
- Verification that remote Google image URLs will remain available.
- Verification of the missing `components/*.html` sticker sheets.
- Verification of any real BN2 SMART GROUP identity provider, SSO tenant, or company policy.

Accessibility findings in this document are **source-level observations**, not a formal accessibility conformance report.

### 2.3 Severity scale

| Severity | Meaning |
|---|---|
| Critical | Blocks a realistic application; must be resolved before implementation proceeds. |
| High | Materially affects security, usability, maintainability, or migration correctness. |
| Medium | Creates inconsistency, rework, or degraded experience; should be resolved before public launch. |
| Low | Cosmetic, documentation, or hygiene issue. |

---

## 3. Repository inventory

### 3.1 Actual export contents

| Path | Type | Size | Notes |
|---|---:|---:|---|
| `bn2_workforce_design_system.md` | Markdown | 8,581 B | Design-system specification. References missing component files. |
| `bn2_workforce_design_system_board_b19a71.png/screen.png` | PNG | 1,348,190 B | Visual design-system board. |
| `add_edit_employee/code.html` | HTML | 19,054 B | Screen 16 |
| `asset_management/code.html` | HTML | 20,637 B | Screen 12 |
| `attendance_management/code.html` | HTML | 26,578 B | Screen 7 |
| `audit_logs/code.html` | HTML | 22,920 B | Screen 22 |
| `department_organisation_structure/code.html` | HTML | 17,886 B | Screen 17 |
| `document_details_version_history/code.html` | HTML | 22,555 B | Screen 21 |
| `document_management/code.html` | HTML | 21,345 B | Screen 9 |
| `employee_directory/code.html` | HTML | 60,626 B | Screen 2 |
| `employee_profile/code.html` | HTML | 36,785 B | Screen 3 |
| `employee_profile_personal_settings/code.html` | HTML | 22,028 B | Screen 23 |
| `employee_workspace/code.html` | HTML | 23,620 B | Screen 5 |
| `executive_dashboard/code.html` | HTML | 55,808 B | Screen 1 |
| `forgot_reset_password/code.html` | HTML | 9,398 B | Screen 15 |
| `identity_access_management/code.html` | HTML | 22,466 B | Screen 10 |
| `leave_administrative_requests/code.html` | HTML | 22,381 B | Screen 11 |
| `login_authentication/code.html` | HTML | 11,060 B | Screen 14 |
| `offboarding_details/code.html` | HTML | 25,451 B | Screen 20 |
| `offboarding_management/code.html` | HTML | 22,736 B | Screen 8 |
| `onboarding_details/code.html` | HTML | 30,668 B | Screen 19 |
| `onboarding_management/code.html` | HTML | 28,448 B | Screen 4 |
| `recruitment_management/code.html` | HTML | 17,463 B | Screen 18 |
| `task_daily_reports/code.html` | HTML | 34,345 B | Screen 6 |
| `workforce_analytics/code.html` | HTML | 20,610 B | Screen 13 |

**Total HTML:** 594,868 bytes across 23 files.

### 3.2 Not present

The following are absent and must not be assumed to exist:

- `components/badge.html`
- `components/button.html`
- `components/card.html`
- `components/input-field.html`
- `components/table.html`
- `components/tabs.html`
- Local CSS files
- Local JavaScript files or modules
- Local font files
- Local image/icon/SVG assets other than the design-board PNG
- `package.json`, lockfile, bundler configuration, or build scripts
- API specifications, fixtures, or mock-server configuration
- Routing/server configuration that could make the relative links resolve

The six missing component files are explicitly named in `bn2_workforce_design_system.md` lines 218–227. Their absence means the audit can infer component patterns from the screens, but cannot verify the authoritative component variant/state markup. This is recorded as an open source gap, not a blocker to Phase 1.

---

## 4. Screen map

All 23 requested screens are present. None are missing.

| # | Screen | Source file | Shell | Primary screen purpose | Actual behaviour in export |
|---:|---|---|---|---|---|
| 1 | Executive Dashboard | `executive_dashboard/code.html` | App shell | Executive KPIs, department/country distribution, attendance, recent activities | Static content; 26 `href="#"`; no data fetching. |
| 2 | Employee Directory | `employee_directory/code.html` | App shell | Employee list, filters, table/grid views, pagination | Table/grid toggle works. Search, filters, export, pagination, and row actions are inert. |
| 3 | Employee Profile | `employee_profile/code.html` | App shell | Employee summary, tabs, restricted HR data | Ten profile tabs switch via inline JS. All other actions are inert. |
| 4 | Onboarding Management | `onboarding_management/code.html` | App shell | New-hire onboarding queue and checklist | Static; "Start new onboarding" and workflow controls are inert. |
| 5 | Employee Workspace | `employee_workspace/code.html` | App shell | Personal workspace, tasks, daily report, announcements | Check-in/break/out/report controls are inert. Report form has no handler. |
| 6 | Task & Daily Reports | `task_daily_reports/code.html` | App shell | Task table, daily report form, team feedback | Static; "Assign task" and "Submit daily report" are inert. Form has no handler. |
| 7 | Attendance Management | `attendance_management/code.html` | App shell | Attendance/timesheet log and filters | Static; timezone filter and export are inert. |
| 8 | Offboarding Management | `offboarding_management/code.html` | App shell | Departure queue, clearance checklist, archive | Static; "Initiate offboarding" is inert. |
| 9 | Document Management | `document_management/code.html` | App shell | Document repository, preview, download | Static; upload, download, search, and filter are inert. |
| 10 | Identity & Access Management | `identity_access_management/code.html` | App shell | Accounts, roles, authentication state, revocation | Static; provision/manage/revoke controls are inert. |
| 11 | Leave & Administrative Requests | `leave_administrative_requests/code.html` | App shell | Leave/admin approval queue and absence calendar | Static; "New request" and approve/decline controls are inert. |
| 12 | Asset Management | `asset_management/code.html` | App shell | Device/software inventory and assignments | Static; "Allocate asset" is inert. |
| 13 | Workforce Analytics | `workforce_analytics/code.html` | App shell | Retention, hiring, tasks, attendance, department metrics | Static CSS bars and figures; export is inert. |
| 14 | Login & Authentication | `login_authentication/code.html` | Auth layout | Sign-in and SSO entry | Password visibility toggle works. Sign-in and SSO are anchors to the dashboard; no authentication. |
| 15 | Forgot / Reset Password | `forgot_reset_password/code.html` | Auth layout | Account recovery request | Button reveals a success panel locally; no request is sent. |
| 16 | Add / Edit Employee | `add_edit_employee/code.html` | App shell | Employee creation/editing form | Form fields render; "Save employee record" is an anchor to onboarding details. No validation or submission. |
| 17 | Department & Organisation Structure | `department_organisation_structure/code.html` | App shell | Department hierarchy and leadership | Static org cards; "Add department" is a broken link. |
| 18 | Recruitment Management | `recruitment_management/code.html` | App shell | Requisitions and candidate pipeline | Static; "Open requisition" and candidate actions are inert. |
| 19 | Onboarding Details | `onboarding_details/code.html` | App shell | Individual onboarding checklist and IT provisioning | Static; "Complete onboarding", "Mark done", "Send reminder", "Schedule" are inert. |
| 20 | Offboarding Details | `offboarding_details/code.html` | App shell | Equipment return, handover, revocation, archive | Static; "Seal & archive dossier" is inert. |
| 21 | Document Details & Version History | `document_details_version_history/code.html` | App shell | Document preview, versions, acknowledgements, access matrix | Static; upload and signature request are inert. |
| 22 | Audit Logs | `audit_logs/code.html` | App shell | Chronological audit event table and filters | Static; filters, search, and export are inert. |
| 23 | Employee Profile & Personal Settings | `employee_profile_personal_settings/code.html` | App shell | Contact, localisation, notifications, sessions | Static; save and revoke controls are inert. |

### 4.1 Shell coverage

- **21 of 23** screens use the authenticated app shell: sidebar + top utility bar + main workspace.
- **2 of 23** screens use the standalone auth layout: login and forgot/reset password.
- Every app shell uses a `260px` fixed sidebar at `lg` and above.
- Every app shell has a mobile menu button, but none has a mobile drawer or a menu handler.
- The sidebar content is **not identical** across the 21 screens. Different screens show different navigation groups, active states, and role contexts.

### 4.2 Role-context inconsistencies

Observed role indicators include:

| Screen | Observed context |
|---|---|
| Executive Dashboard | `Super Admin` |
| Employee Directory | `Super Admin` |
| Identity & Access | `SSO & MFA Enforced` |
| Onboarding Management | `HR Manager` |
| Task & Daily Reports | `Dept. Manager` |
| Employee Profile | Admin-style navigation while viewing an employee |
| Personal Settings | Employee-style navigation |

This is acceptable for design exploration, but not for a real session. The application must resolve **one authenticated principal, one role set, and one permission-filtered navigation model** per session.

---

## 5. Design-system audit

The detailed token inventory is in `docs/DESIGN_TOKENS.md`. The key findings are:

- The Tailwind configuration block is **identical across all 23 files**. Its hash is consistent, which is strong evidence that the palette, typography, spacing, radii, and motion values are intentional and stable.
- The design-system board and Markdown agree on the core identity: BN2 Yellow `#FACC15`, Bleu BN2 `#4A7BA0`, BN2 Navy `#0F172A`, white surfaces, cool `#F8FAFC` canvas.
- Typography is consistently dual-font: Playfair Display for page titles, Inter for interface/body copy.
- Spacing is disciplined: no off-scale `p-5`, `gap-7`, etc. were found. The custom `space-*` scale is used consistently.
- Radii are disciplined around `4px`, `8px`, `12px`, `16px`, `24px`, and full pills.
- Motion tokens are declared but barely used; only hover transitions and a rotating disclosure icon are present.
- `darkMode: 'class'` is configured but no dark-mode classes are used.
- The Tailwind `container-queries` plugin is loaded but no container-query classes are used.
- `font-mono` is used for audit timestamps, IPs, document versions, asset serials, and employee IDs, but the export does not define a mono font in the token config. This needs a deliberate decision when centralizing tokens.

### 5.1 Visual strengths to preserve

- Clear hierarchy through surface contrast rather than heavy shadows.
- Restrained use of BN2 Yellow for primary actions and active navigation.
- Strong table readability with tabular numerals.
- Consistent status-pill semantics: success, warning, error, neutral, and informational.
- Disciplined card composition: white surface, 1px outline, 12px radius, small shadow.
- The sidebar and top bar establish a credible enterprise shell.
- The design board explicitly commits to accessibility, clarity, coherence, and focus.

### 5.2 Visual inconsistencies to resolve

- Button styling is not governed by a component API. Primary actions appear as yellow pills, dark pills, and blue pills depending on the screen.
- Some action controls are `<button>` elements; equivalent actions elsewhere are `<a>` elements.
- Some icon-only actions have labels; repeated row actions such as "Manage", "Download", "Review", and "View profile" do not identify their row to a screen reader.
- The login page uses a Playfair heading at `headline-sm` (24px), not the documented display scale. This is acceptable for an auth layout but should be intentional.
- Page titles are mostly Playfair, but not every page follows the same title treatment.
- The design-system board is in French; the implemented screens are in English. Content language and locale strategy must be explicit.
- The board demonstrates component states (normal, hover, disabled) that are not fully represented in the HTML screens.

---

## 6. Existing component patterns

The export has **no extracted components**. It has repeated class patterns and **24 `data-component-id` annotations across 7 screens**. The other 16 screens contain no component annotations.

### 6.1 Annotation coverage

| Screen | `data-component-id` count |
|---|---:|
| Executive Dashboard | 9 |
| Employee Directory | 9 |
| Employee Profile | 2 |
| Employee Workspace | 1 |
| Login | 1 |
| Onboarding Management | 1 |
| Task & Daily Reports | 1 |
| All other screens | 0 |

Observed component IDs:

`badge-numeric`, `button-blue`, `button-icon`, `button-with-icon`, `button-outline`, `button-primary`, `button-secondary`, `card-action`, `card-elevated`, `table-interactive`, `table-standard`, `tabs-horizontal`, `tabs-with-icon`.

This is not a reliable component inventory: the same visual pattern is often duplicated without an annotation, and some annotated variants (`button-blue`) do not match the naming used elsewhere (`button-secondary`). The React implementation must introduce a canonical component API rather than reproducing these ad-hoc IDs.

### 6.2 Repeated structural patterns

| Pattern | Evidence | Target component |
|---|---|---|
| App shell | 21 screens; sidebar markup totals ~155 KB and header markup ~36 KB | `AppShell`, `Sidebar`, `TopBar`, `MobileNav` |
| Page header | Title + description + action group on most screens | `PageHeader` |
| KPI card | 4-up dashboard strip; metric + icon + supporting text | `KpiCard` |
| Status pill | Success/warning/error/info/neutral pills throughout | `StatusBadge` |
| Numeric badge | Notification/sidebar counts | `CountBadge` |
| Data table | 15 screens contain a table | `DataTable` + `Table` primitives |
| Filter/search bar | Directory, audit, documents, attendance | `FilterBar`, `SearchField` |
| Tabs | Employee profile (10 tabs); directory table/grid toggle | `Tabs` |
| Progress bar | Dashboard department bars, onboarding progress | `Progress` |
| Checklist | Onboarding and offboarding | `Checklist`, `ChecklistItem` |
| Approval action group | Leave, identity, documents | `ApproveActions`, `ConfirmDialog` |
| Empty/error/loading states | Not designed | New shared components required |

### 6.3 Missing state designs

The export does not contain visual or behavioural definitions for:

- Loading/skeleton states.
- Empty states.
- Validation errors.
- API/network errors.
- Permission-denied states.
- Session-expired states.
- Save-success states.
- Destructive confirmation dialogs.
- Unsaved-changes warnings.
- Pagination edge cases.
- File-upload progress/failure.
- Long-content overflow in tables and cards.

These are required for a real application and must be designed using the existing tokens rather than invented ad hoc.

---

## 7. Interaction audit

### 7.1 Quantitative findings

| Metric | Count | Evidence |
|---|---:|---|
| HTML screens | 23 | One `code.html` per screen folder |
| App-shell screens | 21 | Sidebar present |
| Auth-layout screens | 2 | Login and reset |
| Anchors | 221 | `<a>` elements |
| Local anchors | 142 | Relative paths |
| `href="#"` anchors | 79 | Dead in-page links |
| Unique local href strings | 36 | None resolve |
| Local hrefs resolving to an existing file | **0** | Static file resolution |
| Buttons | 74 | `<button>` elements |
| Click handlers | 14 | Inline `onclick` |
| Forms | 5 | Add/edit, workspace report, reset, login, task report |
| Forms with `action` | 0 | No submission target |
| Form controls with `name` | 0 | No serializable form data |
| Controls with `required` | 0 | No native validation |
| Tables | 15 | One per listed screen |
| Table captions | 0 | No `<caption>` |
| Row headers (`scope="row"`) | 0 | Header cells are column-only |
| Network calls (`fetch`/XHR/Axios) | 0 | No data layer |
| Inline scripts | 4 behaviours | Login, reset, directory view, profile tabs |
| Remote images | 73 image tags / 6 unique URLs | All `lh3.googleusercontent.com` |
| `href="#"` occurrences | 79 | Includes 21 in directory and 26 in dashboard |

### 7.2 What actually works

Only these behaviours are functional:

1. **Login password visibility toggle** — toggles `type` between `password` and `text` (`login_authentication/code.html:172`).
2. **Forgot-password local success panel** — reveals `#reset-sent` without sending a request (`forgot_reset_password/code.html:156-164`).
3. **Employee Directory table/grid switch** — toggles `hidden` and `aria-selected` (`employee_directory/code.html:619-646`).
4. **Employee Profile tab switch** — toggles `hidden` and `aria-selected` for ten panels (`employee_profile/code.html:421-443`).

No other button, form, filter, search field, pagination control, upload, download, approval, revocation, or settings action performs an application action.

### 7.3 Forms

All five forms are presentation-only:

- `add_edit_employee`: employee data form; save is an anchor to onboarding details.
- `employee_workspace`: daily activity report; submit is a button with no handler.
- `forgot_reset_password`: recovery request; no action, no validation.
- `login_authentication`: sign-in; sign-in and SSO are anchors to the dashboard.
- `task_daily_reports`: daily report; submit is a button with no handler.

None of the forms has `action`, `method`, field `name` attributes, `required` attributes, validation messages, or success/error handling.

### 7.4 Inert controls by module

| Module | Inert controls observed |
|---|---|
| Executive Dashboard | Sidebar links, review/open/inspect/timesheets/audit links, notifications, search |
| Employee Directory | Search, four filters, export, add-employee broken link, pagination, row actions |
| Employee Profile | All non-tab actions, including restricted-data actions and document links |
| Onboarding | Start new onboarding, checklist actions, reminders, scheduling, complete onboarding |
| Workspace | Start break, check out, submit report, document links |
| Tasks & Reports | Assign task, submit report, all filters/actions |
| Attendance | Timezone filter, export, sidebar links |
| Offboarding | Initiate offboarding, seal/archive, document links |
| Documents | Upload, download, search, category filter, preview actions |
| Identity & Access | Provision access, manage, revoke now |
| Leave & Admin | New request, approve, decline |
| Assets | Allocate asset |
| Analytics | Export report |
| Audit Logs | Search, category/outcome/timeframe filters, export |
| Add/Edit Employee | Save, cancel (cancel link is broken) |
| Org Structure | Add department (broken link) |
| Recruitment | Open requisition, schedule debrief, review notes |
| Onboarding Details | Complete onboarding, mark done, send reminder, schedule |
| Offboarding Details | Revoke SSO now, seal & archive dossier |
| Document Details | Upload new version, request signatures |
| Personal Settings | Save preferences, revoke session |

---

## 8. Navigation audit

### 8.1 Broken local links

The export uses CamelCase paths such as:

- `../employee-directory/EmployeeDirectory.html`
- `../executive-dashboard/ExecutiveDashboard.html`
- `../identity-access/IdentityAccessManagement.html`
- `../org-structure/DepartmentOrgStructure.html`

But the actual directories are snake_case and every file is named `code.html`:

- `employee_directory/code.html`
- `executive_dashboard/code.html`
- `identity_access_management/code.html`
- `department_organisation_structure/code.html`

**Result:** all 142 non-hash local links are broken under static serving. This includes every sidebar link, breadcrumb, profile link, document link, auth link, and "Back to sign in" link.

Representative mismatches:

| Screen link expects | Actual file |
|---|---|
| `../executive-dashboard/ExecutiveDashboard.html` | `executive_dashboard/code.html` |
| `../employee-directory/EmployeeDirectory.html` | `employee_directory/code.html` |
| `../employee-profile/EmployeeProfile.html` | `employee_profile/code.html` |
| `../employee-workspace/EmployeeWorkspace.html` | `employee_workspace/code.html` |
| `../identity-access/IdentityAccessManagement.html` | `identity_access_management/code.html` |
| `../org-structure/DepartmentOrgStructure.html` | `department_organisation_structure/code.html` |
| `../leave-requests/LeaveRequests.html` | `leave_administrative_requests/code.html` |
| `../auth-login/Login.html` | `login_authentication/code.html` |
| `../auth-reset-password/ForgotResetPassword.html` | `forgot_reset_password/code.html` |
| `../document-details/DocumentDetails.html` | `document_details_version_history/code.html` |
| `../employee-form/AddEditEmployee.html` | `add_edit_employee/code.html` |
| `../recruitment/RecruitmentManagement.html` | `recruitment_management/code.html` |
| `../task-daily-reports/TaskDailyReports.html` | `task_daily_reports/code.html` |

### 8.2 Dead navigation destinations

The sidebars expose destinations that have no designed screen, including:

- Notifications
- Departments (as a separate destination from Org Structure)
- Employee Documents (as distinct from Document Library)
- Performance Reviews
- User Permissions
- System Settings
- Attendance Analytics
- Performance Analytics
- Company Assets / Equipment Allocation duplicates
- Leave Management / Leave Requests variants

In the React application these must either map to a real route or be absent/disabled with a clear "not available yet" state. They must not remain clickable dead links.

### 8.3 Navigation inconsistency

The app shell is duplicated, not shared. Sidebar markup differs across screens:

- Some sidebars contain the full eight-group navigation.
- Some contain only a subset (e.g. identity, assets, audit, documents).
- Some omit active-state highlighting on the current screen.
- Some use `aria-current="page"` correctly; all 21 app screens do have one `aria-current`, but the active item sometimes represents the section rather than the current leaf.
- The "Interns" link often points to the same directory as "Employees".
- The "Notifications" link is always `#` while showing a count badge.

This is a migration risk: a single `Sidebar` cannot be built by copying one screen’s markup. It requires a canonical navigation configuration with permission-aware visibility and route mapping.

---

## 9. Content and data-quality audit

All content is fictional sample data. This is appropriate for a proposed product, but the UI does not label it as demo data and several records contradict each other.

### 9.1 Identity inconsistencies

| Person | Inconsistency |
|---|---|
| Amira Benali | Employee ID `BN2-0018` in directory/profile, `BN2-0048` in personal settings. Profile says France/Paris/CET; settings says Morocco Hub, Casablanca, UTC+1. |
| Tariq Alami | Directory: "Full-Stack Developer Intern", intern, joined 01 Dec 2026. Onboarding management: "Full-Stack Intern · MA", target 12 Dec 2026. Onboarding details: "Full-stack Engineer", start 12 Jan 2026, target 26 Jan 2026. |
| Lucas Moreau | Directory/offboarding management: `BN2-0031`, Enterprise Account Exec, departing 15 Dec 2026, France. Offboarding details: Senior Cloud Architect, Engineering, last working day 31 Dec 2025. |
| Email domain | `@bn2smart.com`, `@bn2group.com`, and `@bn2smart.com` placeholders are mixed. |

### 9.2 Date inconsistencies

- Dashboard and workspace use Saturday, 05 Dec 2026.
- Audit log rows use 2026-01-15/16.
- Onboarding details uses January 2026 dates that are already in the past relative to the dashboard.
- Offboarding details uses a 31 Dec 2025 last working day while offboarding management uses 15 Dec 2026.
- Document version history uses 01 Nov 2026 in one screen and 02 Jan 2026 in another for the same `v3.2` policy.

### 9.3 Unverified operational and legal claims

The prototype presents as fact:

- `MFA Enforced · SAML 2.0`
- `100% MFA enrolled`
- Google Workspace SSO provisioning
- Okta SSO + MFA
- SCIM provisioning
- AWS IAM and GitHub Enterprise revocation
- YubiKey hardware-key enforcement
- French labour-law five-year retention
- GDPR/ISO 27001 compliance implications
- `4 countries`, `104 employees`, `94.6% on time`, `4.2% turnover`, and similar figures

None of these is verified, implemented, or backed by a real integration. They must be treated as **design copy only** until confirmed by BN2 SMART GROUP and implemented. Legal retention statements require jurisdictional review.

### 9.4 Data minimisation concerns in the design

The screens display or imply:

- Personal address
- Date of birth
- Emergency contact
- Masked IBAN
- IP addresses and login locations
- Performance ratings
- Compensation
- Exit reasons
- Equipment serial numbers

These are plausible enterprise data, but the implementation must enforce least privilege, field-level visibility, audit logging, retention rules, and encryption. The prototype has no access-control model behind the "Restricted HR Data" panel.

---

## 10. Responsive-design audit

### 10.1 Observed strengths

- KPI grids stack from four columns to two to one.
- Dashboard chart row stacks below `lg`.
- Directory grid uses `md:grid-cols-2`.
- Profile tabs use horizontal overflow.
- Tables are generally wrapped in `overflow-x-auto`.
- Auth screens use a single centred card.
- Forms collapse to one column on small screens.
- Page padding reduces appropriately on some pages.

### 10.2 Observed problems

| ID | Problem | Evidence | Impact |
|---|---|---|---|
| RESP-01 | The mobile menu button has no handler and no drawer exists. | 21 app screens contain `aria-label="Open navigation menu"`; sidebar is `hidden lg:flex`. | No navigation below 1024px. Critical usability failure. |
| RESP-02 | Hardcoded `min-h-[1024px]` is used throughout. | 44 occurrences across the export, plus `data-stitch-vh` annotations. | Vertical overflow and blank space on shorter screens; not responsive to viewport height. |
| RESP-03 | Tables rely on horizontal scrolling. | 15 tables; 0 responsive column-hiding rules. | Poor mobile usability for audit, attendance, directory, leave, etc. |
| RESP-04 | The directory is the only screen with a card/grid alternative. | Table/grid toggle only in directory. | Other data-heavy modules have no mobile-friendly representation. |
| RESP-05 | No sticky/fixed mobile action bar for long forms. | Add/edit, task report, settings forms. | Save actions may be far off-screen. |
| RESP-06 | Some multi-column layouts use `lg` or `xl` only, with no intermediate strategy. | Dashboard charts, detail sidebars, analytics. | Possible cramped layouts at 768–1023px. |
| RESP-07 | No table scroll affordance or shadow hint. | `overflow-x-auto` wrappers. | Users may not realise columns are off-screen. |
| RESP-08 | `min-h-[1024px]` on the sidebar can force the page taller than the viewport. | Sidebar class. | Scroll behaviour differs from a normal app shell. |

### 10.3 Recommended responsive strategy

- Replace `min-h-[1024px]` with `min-h-screen`/`min-h-dvh`.
- Implement a real mobile drawer with focus trap, Escape handling, overlay, and `aria-expanded`.
- Define a table strategy per module: horizontal scroll with sticky first column, hidden low-priority columns, or a card list. Do not rely on overflow alone.
- Keep the 260px sidebar at `lg+`; use an off-canvas drawer below `lg`.
- Add mobile form action bars where forms exceed one viewport.
- Test at 360, 390, 768, 1024, 1280, and 1440 CSS pixels.

---

## 11. Accessibility audit

Source-level observations only. No automated or manual accessibility conformance test has been run.

### 11.1 Positive findings

- Every page has `<html lang="en">`.
- Every page has a landmark `<main>`.
- Navigation has `aria-label="Main navigation"`.
- Breadcrumbs have `aria-label="Breadcrumb"`.
- Most decorative Material Symbols have `aria-hidden="true"`.
- Icon-only buttons generally have `aria-label` (mobile menu, notifications, pagination).
- Form labels wrap their inputs on login, reset, add/edit, settings, and report forms.
- Tables use `<th scope="col">`.
- Status badges include text labels, not colour alone.
- Tabs use `role="tablist"`, `role="tab"`, `role="tabpanel"`, `aria-selected`, and `aria-controls`.
- Toolbar filters use `aria-label` where no visible label exists.

### 11.2 Issues

| ID | Issue | Evidence | Impact |
|---|---|---|---|
| A11Y-01 | Mobile menu button is inert and lacks `aria-expanded`/`aria-controls`. | 21 app screens. | Keyboard/screen-reader users cannot navigate on mobile; control lies. |
| A11Y-02 | Search fields rely on placeholder text, not labels. | Top-bar search, directory `dir-search`, document search, audit search. | Placeholder disappears on input and is not a robust accessible name. |
| A11Y-03 | Repeated row actions lack unique accessible names. | "Manage", "Download", "Review notes", "View profile" repeated per row. | Screen-reader users cannot tell which row an action affects. |
| A11Y-04 | Tabs do not implement roving `tabindex` or arrow-key navigation. | Profile tabs and directory view tabs. | Tab pattern is incomplete for keyboard users. |
| A11Y-05 | Tables have no `<caption>` and no `scope="row"`. | 15 tables, 0 captions, 0 row scopes. | Tables are harder to understand out of context. |
| A11Y-06 | Focus styles are inconsistent. | `focus-visible:ring` counts vary from 0 to 32 per screen. | Keyboard focus may be invisible on some controls. |
| A11Y-07 | No skip-to-content link. | All app-shell screens. | Keyboard users must tab through long navigation on every page. |
| A11Y-08 | `details`/`summary` navigation has hover styling but no explicit focus styling. | Sidebar groups. | Focus indication may be weak. |
| A11Y-09 | No validation/error semantics. | Forms have no `aria-invalid`, `aria-describedby`, error text, or live regions. | Errors cannot be announced or associated with fields. |
| A11Y-10 | No loading/empty/error announcements. | No `aria-live`, no loading/empty components. | Async state changes will be silent. |
| A11Y-11 | Repeated avatars use the same remote image for different people. | 6 unique image URLs for 73 image tags. | Visual identity confusion; alt text may not match the visual. |
| A11Y-12 | Some icon ligatures are not hidden. | Directory pagination chevrons; onboarding check icons. | Screen readers may read ligature names. |
| A11Y-13 | Password visibility button does not update `aria-pressed` or its accessible name. | Login screen. | State change is not communicated. |
| A11Y-14 | No reduced-motion handling. | Motion tokens declared; no `prefers-reduced-motion` rule in source. | Users requesting reduced motion are not explicitly respected. |

### 11.3 Accessibility target

The React implementation should target **WCAG 2.2 AA** for the authenticated application and auth flows, with automated axe checks in component and E2E tests, plus manual keyboard and screen-reader passes for critical workflows.

---

## 12. Dependency, asset, and performance audit

### 12.1 External dependencies

Every screen loads:

1. `https://cdn.tailwindcss.com?plugins=forms,container-queries`
2. Google Fonts CSS for Inter and Playfair Display
3. Google Fonts CSS for Material Symbols Outlined
4. Google-hosted AIDA images (`lh3.googleusercontent.com`)

### 12.2 Findings

| ID | Finding | Impact |
|---|---|---|
| DEP-01 | Tailwind is loaded from an unversioned CDN at runtime. | Not production-safe: runtime compilation, FOUC, no build-time purge, CSP friction, third-party availability risk, no lockfile. |
| DEP-02 | No Subresource Integrity (SRI) on external resources. | CDN compromise or change can alter the application. |
| DEP-03 | Google Fonts and Material Symbols are external. | Privacy, availability, latency, and GDPR considerations. Fonts should be self-hosted with `next/font` or local assets. |
| DEP-04 | 73 image tags reference only 6 remote URLs. | Repeated network requests/cache reuse; same faces used for different people; remote URLs may expire or be unsuitable for production. |
| DEP-05 | No `width`/`height` on most images. | Cumulative layout shift risk. |
| DEP-06 | Container-query plugin is loaded but unused. | Unnecessary dependency surface. |
| DEP-07 | `darkMode: 'class'` is configured but unused. | Dead configuration; unclear product intent. |
| DEP-08 | No icon subsetting. | Material Symbols variable font is large for the number of icons used; self-host and subset if performance requires. |
| DEP-09 | No build pipeline, minification, bundling, or asset optimization. | The HTML is a design artifact, not deployable production frontend code. |
| DEP-10 | Inline scripts and styles preclude a strict CSP without nonces/hashes. | Security hardening required in React. |

### 12.3 Performance observations

Not measured. Source-level risks:

- Runtime Tailwind compilation is unsuitable for production.
- 594 KB of HTML is duplicated across screens, including ~155 KB of sidebar markup and ~36 KB of header markup.
- Remote images and fonts add third-party latency.
- Several large tables render all rows at once in the prototype; production needs server-side pagination.
- No loading skeletons or Suspense boundaries exist, so perceived performance cannot be evaluated.

The application target is approximately 100 users. This does **not** justify a complex distributed frontend; it does justify build-time CSS, route-level code splitting, server-side pagination, and disciplined component reuse.

---

## 13. Security and privacy observations relevant to the frontend

These are frontend observations. The backend must enforce all authorization.

| ID | Observation | Required correction |
|---|---|---|
| SEC-01 | Login is a visual form that links to the dashboard. | Implement real server-side authentication; never ship a bypass. |
| SEC-02 | SSO button links directly to the dashboard. | Integrate an actual OIDC/SAML provider or label the button unavailable. |
| SEC-03 | Reset form shows success without sending a request. | Implement enumeration-safe reset flow with real email delivery. |
| SEC-04 | Role context is hardcoded per screen. | Derive roles/permissions from the authenticated session; never trust client-side role labels. |
| SEC-05 | "Restricted HR Data" is hidden only by visual layout. | Enforce field-level permissions server-side and audit access. |
| SEC-06 | Documents are presented with download/preview controls and no access model. | Use private storage, signed short-lived URLs, permission checks, and audit logging. |
| SEC-07 | Audit logs expose IP addresses and locations in a static table. | Treat as sensitive; restrict access and avoid unnecessary collection. |
| SEC-08 | Claims of MFA/SAML/SCIM/Okta/AWS/GitHub are unverified. | Do not present them as active until implemented and verified. |
| SEC-09 | Placeholder corporate emails use real-looking domains. | Use reserved example domains for demos; avoid accidental real-world contact. |
| SEC-10 | No CSP, SRI, or trusted-types strategy exists. | Define production CSP, self-host assets, avoid inline scripts, sanitise any HTML preview. |
| SEC-11 | Session persistence checkbox says "Keep session active for 8 hours" with no implementation. | Make session lifetime a server-side policy, not a visual toggle. |
| SEC-12 | Password visibility toggle is the only auth JavaScript. | Implement accessible state handling and do not log credentials. |

The frontend must consume permission decisions from the API. Hiding a button is a UX convenience, never a security control.

---

## 14. Technical findings register

| ID | Severity | Area | Finding | Evidence | Required action |
|---|---|---|---|---|---|
| FA-01 | Critical | Navigation | 0 of 221 anchors resolve to an existing file; 79 are `#`. | Static link resolution across all 23 files. | Define a typed route map. Replace every link with a real route or explicit unavailable state. |
| FA-02 | Critical | Authentication | Login/reset are presentational; sign-in/SSO link to dashboard; reset shows fake success. | `login_authentication/code.html:148,185`; `forgot_reset_password/code.html:156-164` | Build real auth against Django; no fake success paths. |
| FA-03 | Critical | Data layer | No API calls, form actions, storage, or data fetching. | 0 `fetch`/XHR/Axios/form actions. | Build typed API client and server-driven data flows. |
| FA-04 | High | Forms | 5 forms; 0 `action`, 0 `name` attributes, 0 `required`, no validation. | Source inspection. | Use React Hook Form + Zod; server validation; accessible errors. |
| FA-05 | High | Interactions | All module actions are inert except four small scripts. | 74 buttons; 14 click handlers; manual inventory. | Implement each control or mark unavailable. No fake success. |
| FA-06 | High | Responsive | Mobile menu button inert; no drawer below `lg`. | 21 app screens; `hidden lg:flex` sidebar. | Build accessible mobile drawer and test. |
| FA-07 | High | Security claims | MFA/SAML/SCIM/Okta/AWS/GitHub provision claims are unimplemented. | Multiple screens. | Remove unverified claims; integrate only through authorised provider. |
| FA-08 | High | Design system | Six component sticker-sheet files referenced but absent. | `bn2_workforce_design_system.md:218-227`. | Request source files or reconstruct variants from screens with design review. |
| FA-09 | High | Build | Runtime Tailwind CDN, external fonts/icons/images, no SRI. | Every screen head. | Build-time Tailwind, self-hosted fonts/icons, local optimized images, CSP. |
| FA-10 | Medium | Shell | Sidebar/header duplicated and inconsistent across 21 screens. | ~155 KB sidebar + ~36 KB header. | Canonical `AppShell`, `Sidebar`, `TopBar`, route config. |
| FA-11 | Medium | Roles | Different role contexts and nav sets across screens. | Super Admin/HR Manager/Dept Manager/Employee views. | One session model; permission-filtered nav. |
| FA-12 | Medium | Data quality | Names, IDs, titles, locations, dates, domains contradict across screens. | Amira/Tariq/Lucas examples. | Canonical demo fixtures; single source of truth. |
| FA-13 | Medium | Accessibility | Unlabelled search fields, repeated row actions, incomplete tabs, no captions, inconsistent focus. | See A11Y table. | Component-level a11y contracts and tests. |
| FA-14 | Medium | Responsive tables | 15 tables rely on horizontal scroll; no low-priority column strategy. | Source inspection. | Per-module responsive table strategy. |
| FA-15 | Medium | Layout | 44 hardcoded `min-h-[1024px]` + `data-stitch-vh` artifacts. | Source inspection. | Replace with viewport-based layout. |
| FA-16 | Low | Tokens | `font-mono` used without a defined mono token. | 18 occurrences. | Define a mono stack or remove mono usage. |
| FA-17 | Low | Config | `darkMode` and container queries configured but unused. | Config block. | Remove or implement deliberately. |
| FA-18 | Low | Content | Auth layout title scale differs from display token. | Login screen. | Confirm intentional auth-heading variant. |

---

## 15. Migration risk assessment

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Copying HTML into React without a component API creates a second unmaintainable UI layer. | High | High | Build primitives first; convert by composition, not line-by-line translation. |
| Tailwind purge removes classes constructed dynamically in JavaScript. | Medium | High | Use static variant maps/`clsx`; never build class strings from fragments. |
| Broken links are reproduced in the new app. | High | High | Central route config, typed `Link` wrapper, E2E link checker. |
| Fake auth or fake integration states survive into production. | Medium | Critical | Explicitly separate demo mode; no production mock auth; integration flags default off. |
| Different role contexts cause permission bugs. | High | High | One session model; server-enforced permissions; role-based nav config. |
| Missing component sticker sheets cause visual drift. | High | Medium | Reconstruct with design review; add visual regression tests against the export. |
| Remote images/fonts disappear or create privacy issues. | Medium | Medium | Replace with local fictional assets; self-host fonts/icons. |
| Table layouts fail on mobile. | High | Medium | Define responsive table/card patterns before feature build. |
| Duplicated shell makes global changes expensive. | High | Medium | Single AppShell and nav config. |
| Inconsistent demo data misleads stakeholders. | High | Medium | Canonical fixtures; demo-data badge in non-production environments. |
| Legal/retention claims are treated as requirements. | Medium | High | Legal review; mark assumptions; configurable retention policy. |
| Accessibility debt hardens into components. | High | High | Accessible primitives and automated axe checks from the start. |

---

## 16. Recommended migration approach

1. **Freeze the design tokens** from the extracted values and create one build-time theme. Do not introduce a new palette or typography.
2. **Build accessible primitives** for buttons, fields, badges, cards, tables, tabs, dialogs, pagination, and states.
3. **Build the app shell** from a canonical navigation configuration, not from one screen’s sidebar.
4. **Create the route map** for all 23 screens and decide which navigation destinations are unavailable.
5. **Migrate screen-by-screen** in dependency order: auth shell → dashboard → directory/profile → onboarding/offboarding → attendance/tasks → leave/documents/assets → recruitment/analytics/audit.
6. **Replace all sample data with API-driven data** and keep a clearly labelled demo fixture path only for development.
7. **Implement real states**: loading, empty, error, permission-denied, validation, success, confirmation.
8. **Run accessibility, visual-regression, and E2E checks** before considering a screen complete.
9. **Do not start backend or frontend implementation until Phase 2 and the key architectural decisions are accepted.**

---

## 17. Phase 1 acceptance criteria

| Criterion | Status | Notes |
|---|---|---|
| Complete available export inspected | Complete | 23 HTML + design-system MD + board PNG. |
| All 23 screens mapped or missing identified | Complete | 23/23 mapped; none missing. |
| Design tokens documented from source evidence | Complete | `docs/DESIGN_TOKENS.md`. |
| Reusable components identified | Complete | `docs/COMPONENT_ARCHITECTURE.md`. |
| Navigation and interactions evaluated | Complete | This document, sections 7–8. |
| Technical debt documented | Complete | `docs/TECHNICAL_DEBT.md`. |
| Proposed React architecture justified by audit | Complete | `docs/FRONTEND_ARCHITECTURE.md`. |
| Migration risks documented | Complete | Section 15. |
| All required Phase 1 documents created | Complete | Six documents in `docs/`. |
| No unnecessary application rewrite started | Complete | Documentation only. |

---

## 18. Open questions and source requests

These do not block Phase 1, but they affect later phases:

1. **Component sticker sheets:** Can the six `components/*.html` files referenced by the design system be supplied? If not, the component architecture will be reconstructed from screen evidence and reviewed visually.
2. **Identity provider:** Is there a real Google Workspace, Microsoft 365, Okta, or other IdP tenant to integrate with, or must the first release use local accounts only?
3. **Jurisdictions and retention:** Which countries are in scope for employment, leave, and retention? The screens imply France, Morocco, Spain, and the UK, but the brief also mentions Nigeria. Legal rules must not be invented.
4. **Demo data policy:** Should the application expose an explicit demo mode and demo-data banner, or will all demonstrations run against seeded development data?
5. **Unavailable navigation:** Should destinations without screens (Notifications, User Permissions, System Settings, Performance Analytics, etc.) be omitted, shown disabled, or deferred to a later release?
6. **Brand assets:** Are the six remote AIDA headshots licensed for use, or should they be replaced with generated/local fictional avatars?

---

## Appendix A — Screen-specific notes

### 1. Executive Dashboard

- Strong reference for KPI cards, department bars, country rows, attendance summary, and activity table.
- Uses 26 `#` links; review/open/inspect/timesheets/audit actions are not implemented.
- Data is static and internally inconsistent (e.g. checked-in totals vs leave vs unscheduled).
- Good candidate for a server-rendered dashboard with permission-scoped aggregate endpoints.

### 2. Employee Directory

- Most interactive screen: table/grid toggle works.
- Search input `#dir-search` has no listener.
- Four filters and export button have no handlers.
- Pagination buttons are inert.
- Table has 9 column headers and no row scope; grid duplicates the same five employees.
- Existing responsive grid view is useful evidence for a mobile directory pattern.

### 3. Employee Profile

- Ten tabs switch correctly.
- "Restricted HR Data" is visually separated but not authorization-controlled.
- Documents, tasks, attendance, performance, equipment, access, and history panels are one-line summaries, not real records.
- Good reference for tabbed detail layout, but sensitive fields require field-level permissions.

### 4. Onboarding Management

- Queue + checklist + workflow stages.
- Actions are inert.
- "Locked" completion step is a good state concept but needs real workflow rules.
- Template should support interns, full-time, part-time, contractors, remote employees.

### 5. Employee Workspace

- Personal dashboard with attendance state, tasks, report form, announcements, meetings, documents.
- Check-in/break/check-out buttons are inert.
- Daily report form has no handler.
- Good reference for employee self-service, but needs timezone-aware attendance and real task/report APIs.

### 6. Task & Daily Reports

- Task table + daily report form + team feedback.
- All actions inert.
- Form fields are unstructured strings; production needs task IDs, dates, blockers, attachments, and validation.

### 7. Attendance Management

- Summary metrics + timezone filter + timesheet table.
- No check-in/out, break, correction, or approval workflow.
- Table mixes countries/timezones; production must store UTC and render local time.
- Good reference for multi-timezone display, but not for attendance capture.

### 8. Offboarding Management

- Departure summary + six-step clearance checklist + archive.
- "Initiate offboarding" is inert.
- Legal retention statement is unverified.
- Good reference for clearance workflow and read-only archive.

### 9. Document Management

- Repository + preview + version history summary.
- Upload/download/search/filter are inert.
- No permission model is visible beyond an "Access" column.
- Production needs private object storage, signed URLs, MIME validation, and audit logs.

### 10. Identity & Access Management

- Account table + role + authentication method + status + audit feed.
- Provision/manage/revoke are inert.
- Claims of 100% MFA and SAML/hardware keys are unverified.
- Must distinguish application accounts from external company accounts.

### 11. Leave & Administrative Requests

- Approval queue + absence calendar.
- Approve/decline/new request inert.
- No balance calculation, policy configuration, or accrual rules.
- Good reference for approval queue and calendar layout.

### 12. Asset Management

- Inventory metrics + asset table.
- Allocate action inert.
- No assignment history, maintenance records, or return workflow in this screen (some appear in offboarding details).
- Good reference for inventory table and status pills.

### 13. Workforce Analytics

- KPI strip + CSS bar chart + department performance/attendance rows.
- Export inert.
- No chart library; bars are div widths.
- Production should use accessible chart semantics and avoid misleading productivity scores.

### 14. Login

- Auth card + SSO + email/password + session checkbox.
- Password visibility toggle works.
- Sign-in and SSO are links to the dashboard; no authentication.
- MFA/SAML copy is unverified.

### 15. Forgot / Reset Password

- Auth card + email field + info callout + fake success panel.
- Button only reveals a local success message.
- Needs enumeration-safe request flow, rate limiting, token expiry, and MFA challenge.

### 16. Add / Edit Employee

- Three-section form: personal/contact, employment/placement, role/provisioning.
- Save/cancel are anchors; no validation.
- Fields are a useful starting inventory but insufficient for the full employee domain (contract, emergency contact, address, documents, etc.).
- "Automatically trigger onboarding and Google Workspace SSO" must be an integration capability flag, not a checked box by default.

### 17. Department & Organisation Structure

- Six department cards with leads and headcount; executive leadership card.
- "Add department" is a broken link.
- No tree/team hierarchy despite the screen name.
- Good reference for department summary cards; production needs a real hierarchy model.

### 18. Recruitment Management

- Requisition metrics + candidate pipeline table.
- Actions inert.
- Candidate data is sensitive; restrict access.
- Good reference for pipeline columns; production needs stages, interviews, evaluations, and decisions.

### 19. Onboarding Details

- Individual onboarding detail: completion, 10-step checklist, IT provisioning, hardware.
- Actions inert.
- Checklist ownership spans HR, IT, Engineering, and employee.
- Good reference for cross-functional task ownership.

### 20. Offboarding Details

- Equipment return, handover notes, revocation matrix, legal archive.
- Revoke/seal actions inert.
- Access revocation claims must not be presented as real without an identity integration.
- Good reference for clearance detail layout.

### 21. Document Details & Version History

- Document preview, version table, acknowledgement rate, access matrix.
- Upload/request signatures inert.
- Preview is static text, not a real PDF viewer.
- Good reference for versioning and access-matrix concepts.

### 22. Audit Logs

- Metric strip + filters + audit table.
- Search/filter/export inert.
- Timestamps use `font-mono`; IP/location data is sensitive.
- Production must make audit logs append-only/protected and enforce access.

### 23. Personal Settings

- Contact/emergency, regional/localization, notifications, sessions.
- Save/revoke inert.
- Employee ID and hub contradict the profile screen.
- Good reference for self-service settings; production needs server-side preferences and session revocation.

---

## Appendix B — Verified static-analysis commands and counts

These counts were derived from the source export, not from runtime tools:

- HTML files: 23
- Tailwind config blocks: 23, all byte-identical in content
- `data-design-text-token` attributes: 642
- `data-component-id` attributes: 24 across 7 screens
- `href` anchors: 221
- `href="#"`: 79
- Unique local href strings: 36
- Local hrefs that resolve: 0
- `<button>` elements: 74
- `onclick` attributes: 14
- `<form>` elements: 5
- Form controls with `name`: 0
- `<table>` elements: 15
- `<caption>` elements: 0
- `scope="row"` cells: 0
- `<img>` elements: 73
- Unique image URLs: 6
- `min-h-[1024px]` occurrences: 44
- Remote JavaScript/CSS/font/image hosts: `cdn.tailwindcss.com`, `fonts.googleapis.com`, `lh3.googleusercontent.com`

---

## Appendix C — Unknowns

The following are explicitly **unknown** and must not be presented as verified:

- Actual rendered appearance on target browsers.
- Actual WCAG 2.2 AA conformance.
- Actual Lighthouse/performance scores.
- Availability and licensing of the remote headshots.
- The content of the missing component sticker sheets.
- Whether any real BN2 SMART GROUP IdP, SSO, SCIM, or device-management integration exists.
- Whether the stated retention periods are legally correct.
- The authoritative list of roles, permissions, departments, locations, and employment types.
- The final product scope for navigation destinations without screens.

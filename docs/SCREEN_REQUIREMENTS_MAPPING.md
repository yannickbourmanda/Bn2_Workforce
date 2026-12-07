# BN2 Workforce — Screen Requirements Mapping

**Status:** Phase 2 deliverable  
**Scope:** All 23 designed screens from the Phase 1 export, plus navigation destinations that have no designed screen.  
**Rule:** This document maps requirements; it does not invent new visual designs. Where a state or screen is missing, it is identified as a design gap or a deferred item.

---

## 1. Purpose and method

Phase 1 established that all 23 screens exist but are static prototypes. This document defines, for each screen:

- Intended users.
- Primary purpose.
- Required data.
- Available actions.
- Permission requirements.
- Validation rules.
- Loading, empty, error, and success states.
- Dependencies.
- Requirement IDs.

The mapping is based on the Phase 1 screen inventory and the Phase 2 SRS. It does not assume that any prototype interaction works.

---

## 2. Common shell and routing rules

| Concern | Requirement |
|---|---|
| Shell | One `AppShell` for 21 authenticated screens; one `AuthLayout` for login/reset. |
| Sidebar | 260px at `lg+`; permission-filtered navigation from one config. |
| Mobile | Accessible drawer below 1024px; no inert menu button. |
| Top bar | Breadcrumbs, notifications, account menu; search only if a real global search exists. |
| Page title | Exactly one H1; Playfair display token; consistent page header. |
| Route state | List filters/page/tab stored in URL. |
| Links | Every link resolves to a real route or is explicitly unavailable. No `href="#"`. |
| Permissions | Server-enforced; UI hides or disables with explanation. |
| States | Loading, empty, error, permission-denied, validation, success defined per screen. |
| Demo | Labelled demo data banner in non-production. |

---

## 3. Screen inventory

| # | Screen | Canonical route | Primary roles | Primary requirements |
|---:|---|---|---|---|
| 1 | Executive Dashboard | `/` | EX, HRM, DM, TL | ANA-001, ORG-008, ATT-007, EMP-010 |
| 2 | Employee Directory | `/employees` | HRM, DM, TL, EX, SA (basic) | EMP-010, EMP-011, EMP-001 |
| 3 | Employee Profile | `/employees/[employeeId]` | HRM, DM, TL, EMP, INT, EX (summary) | EMP-011, EMP-013, DOC-015, IAM-001 |
| 4 | Onboarding Management | `/onboarding` | HRM, DM (request), ITA | ONB-001, ONB-008, ONB-009 |
| 5 | Employee Workspace | `/workspace` | EMP, INT | ATT-001, ATT-002, TASK-006, NOTIF-001 |
| 6 | Task & Daily Reports | `/tasks` | DM, TL, EMP, INT, HRM (read) | TASK-001, TASK-006, TASK-008 |
| 7 | Attendance Management | `/attendance` | HRM, DM, TL, EMP (self) | ATT-007, ATT-009, ATT-015 |
| 8 | Offboarding Management | `/offboarding` | HRM, ITA, DM (request) | OFF-001, OFF-005, OFF-007 |
| 9 | Document Management | `/documents` | HRM, ITA, DM, EMP, INT | DOC-001, DOC-004, DOC-010 |
| 10 | Identity & Access Management | `/identity` | SA, ITA, HRM (read) | IAM-002, IAM-007, IAM-009 |
| 11 | Leave & Administrative Requests | `/leave` | EMP, INT, DM, TL, HRM | LEAVE-002, LEAVE-005, LEAVE-006 |
| 12 | Asset Management | `/assets` | ITA, HRM (read), DM (read), EMP (self) | AST-001, AST-002, AST-003 |
| 13 | Workforce Analytics | `/analytics` | EX, HRM, DM, TL | ANA-001–ANA-008 |
| 14 | Login & Authentication | `/login` | All unauthenticated | AUTH-001, AUTH-006, AUTH-014 |
| 15 | Forgot / Reset Password | `/forgot-password`, `/reset-password/[token]` | All unauthenticated | AUTH-004, AUTH-005 |
| 16 | Add / Edit Employee | `/employees/new`, `/employees/[employeeId]/edit` | HRM | EMP-001–EMP-009, EMP-012 |
| 17 | Department & Organisation Structure | `/organisation` | HRM, SA, EX, DM, TL | ORG-001–ORG-008 |
| 18 | Recruitment Management | `/recruitment` | HRM, DM (hiring) | REC-001–REC-009 |
| 19 | Onboarding Details | `/onboarding/[processId]` | HRM, ITA, DM, TL, EMP, INT | ONB-003–ONB-010 |
| 20 | Offboarding Details | `/offboarding/[processId]` | HRM, ITA, DM | OFF-002–OFF-008 |
| 21 | Document Details & Version History | `/documents/[documentId]` | HRM, owner, authorized viewers | DOC-003–DOC-013 |
| 22 | Audit Logs | `/audit` | SA, ITA, HRM (HR), EX (summary) | AUD-001–AUD-008 |
| 23 | Employee Profile & Personal Settings | `/settings/profile` | EMP, INT | EMP-016, NOTIF-003, AUTH-010 |

---

## 4. Screen specifications

### 4.1 Screen 1 — Executive Dashboard

| Field | Detail |
|---|---|
| Intended users | Executive, HR Manager, Department Manager, Team Leader (scoped); SA for system metrics only. |
| Primary purpose | Provide a permission-scoped operational and strategic overview. |
| Required data | Headcount by department/location/type; onboarding/offboarding counts; attendance summary; leave today; open requisitions; task completion; recent activity; data freshness timestamp. |
| Available actions | Navigate to modules; change date range/scope where permitted; export only if a real report exists; no fabricated "review" links. |
| Permissions | `analytics.view@scope`; widgets filtered by scope; no individual compensation or identity data. |
| Validation | Valid date range; scope cannot be expanded via URL; unsupported widget configuration is hidden. |
| Loading state | Skeleton tiles matching final layout; `aria-busy`; no layout shift. |
| Empty state | "No workforce data available for this period" with a link to the relevant module; never zeros presented as real. |
| Error state | Retryable error with request ID; partial widget failure does not blank the page. |
| Success state | Data rendered with definitions/freshness; export confirmation only if a real export completes. |
| Dependencies | ORG-002/003, EMP-010/013, ATT-007, ONB-008, OFF-002, REC-003, TASK-013, ANA-001/002. |
| Requirements | ANA-001, ANA-002, ANA-003, ANA-004, ANA-005, ANA-007, ANA-008, ORG-008, GEN-003, GEN-005. |

### 4.2 Screen 2 — Employee Directory

| Field | Detail |
|---|---|
| Intended users | HRM (full), DM/TL (team), EX (summary), SA (basic/account only). |
| Primary purpose | Find and browse employees within scope; open profiles; create employees where permitted. |
| Required data | Name, work email, job title, department, location, employment type, status, manager, start date, avatar; total count; filter options. |
| Available actions | Search, filter, sort, paginate, switch table/grid, open profile, add employee (HRM), export (if permitted). |
| Permissions | `employee.view@scope`; field-level filtering; `employee.create@organisation` for add; export permission. |
| Validation | Search length/characters; allowed filter values; page bounds; sort allowlist; no cross-scope IDs. |
| Loading state | Table/grid skeleton preserving columns/cards; filters remain usable. |
| Empty state | No records: explanation + add action if permitted. No matches: clear-filters action. |
| Error state | Retry; preserve filters; no silent empty table on failure. |
| Success state | Results and count rendered; view preference persisted; row action navigates correctly. |
| Dependencies | EMP-001, EMP-010, EMP-011, ORG-002/003, GEN-005, GEN-011. |
| Requirements | EMP-010, EMP-011, EMP-015, GEN-005, GEN-011, ORG-002, ORG-003. |

### 4.3 Screen 3 — Employee Profile

| Field | Detail |
|---|---|
| Intended users | HRM (full), DM/TL (team, non-sensitive), EMP/INT (self), EX (summary), SA (basic/account). |
| Primary purpose | View an employee's record across tabs; perform permitted actions. |
| Required data | Overview, personal/contact, employment, documents, tasks, attendance, performance (if in scope), equipment, access, history; field-level sensitivity. |
| Available actions | Switch tabs (deep-linkable); edit (HRM); upload document (permitted); view own documents; request correction; no inert "review" actions. |
| Permissions | `employee.view@scope` plus field groups; `employee.edit@organisation`; `document.view@classification`; `asset.view`; `iam.account.view`. |
| Validation | Employee ID opaque; unknown ID → 404; tab param allowlist; sensitive reveal requires re-auth/audit. |
| Loading state | Profile header skeleton + tab skeleton; tabs remain navigable. |
| Empty state | Missing tab data shows "No records" with context; performance tab shows "Not available in this release" if deferred. |
| Error state | 403 permission panel per tab; 404 not found; retry for transient errors. |
| Success state | Profile renders only permitted fields; tab state in URL; actions complete with confirmation. |
| Dependencies | EMP-011/013, DOC-015, TASK-010, ATT-007, AST-008, IAM-001, AUD-001. |
| Requirements | EMP-011, EMP-013, EMP-014, EMP-016, DOC-015, TASK-010, ATT-007, AST-008, IAM-001, GEN-003. |

### 4.4 Screen 4 — Onboarding Management

| Field | Detail |
|---|---|
| Intended users | HRM (owner), DM (request/view team), ITA (IT tasks), TL (team view). |
| Primary purpose | Monitor and manage new-hire onboarding processes. |
| Required data | New hires, start dates, template, progress, owners, overdue tasks, status, completion. |
| Available actions | Start onboarding (HRM), open details, filter, send reminder, view checklist, cancel/withdraw with reason. |
| Permissions | `onboarding.initiate@organisation`; `onboarding.view@scope`; task completion by owner. |
| Validation | Start date, employment type, template existence; duplicate active process; mandatory fields. |
| Loading state | Queue skeleton; metrics placeholders. |
| Empty state | "No onboarding in progress" + start action if permitted. |
| Error state | Retry; preserve filters; no fake success on reminder. |
| Success state | Process created/updated; progress recalculated; reminder confirmation only after delivery is queued. |
| Dependencies | EMP-001, ONB-001/002/003/008/009, NOTIF-001. |
| Requirements | ONB-001, ONB-002, ONB-003, ONB-008, ONB-009, ONB-010, ONB-011, GEN-003. |

### 4.5 Screen 5 — Employee Workspace

| Field | Detail |
|---|---|
| Intended users | Employee, Intern (self only). |
| Primary purpose | Personal daily workspace: attendance, tasks, reports, announcements, documents, meetings. |
| Required data | Today's attendance state, schedule, tasks, report draft, announcements, meetings, assigned documents, notifications. |
| Available actions | Check in/out, start/end break, submit daily report, open tasks, view documents, read announcements. |
| Permissions | Self-service only; `attendance.self`, `task.self`, `report.self`, `document.view.self`. |
| Validation | One open attendance record; no future report date; required report fields; no duplicate report; break state valid. |
| Loading state | Widget skeletons; attendance action disabled while loading. |
| Empty state | No tasks/reports/announcements with helpful next step; no fake data. |
| Error state | Retry; attendance action errors explained; report draft preserved. |
| Success state | Attendance state updates immediately after server confirmation; report submission acknowledged; no fake success. |
| Dependencies | ATT-001/002/003/004, TASK-001/006, DOC-015, NOTIF-001, ORG-006. |
| Requirements | ATT-001–ATT-006, ATT-013, TASK-006, TASK-010, DOC-015, NOTIF-001, GEN-003. |

### 4.6 Screen 6 — Task & Daily Reports

| Field | Detail |
|---|---|
| Intended users | DM/TL (assign/review), EMP/INT (own), HRM (read/aggregate). |
| Primary purpose | Coordinate tasks and review daily reports. |
| Required data | Task list, assignee, status, priority, due date, evidence; daily reports; feedback; filters. |
| Available actions | Create/assign task (DM/TL), update status (assignee), submit report (employee), review/feedback (manager), reassign with reason. |
| Permissions | `task.assign@scope`, `task.update.self`, `report.submit.self`, `report.review@scope`. |
| Validation | Assignee active/in scope; due date valid; status transition allowed; one report per day; completion evidence if required. |
| Loading state | Table/form skeleton; submit disabled while pending. |
| Empty state | No tasks: explanation + assign action; no reports: guidance. |
| Error state | Field errors; retry; conflict on stale task. |
| Success state | Task/report saved; list refreshed; feedback visible; audit event written. |
| Dependencies | TASK-001–013, EMP-005, DOC-001, NOTIF-001. |
| Requirements | TASK-001–TASK-013, GEN-003, GEN-008. |

### 4.7 Screen 7 — Attendance Management

| Field | Detail |
|---|---|
| Intended users | HRM (organisation), DM/TL (team), EMP/INT (self), EX (aggregate). |
| Primary purpose | Review attendance/timesheets, resolve corrections, export within scope. |
| Required data | Attendance records, employee, date, check-in/out, breaks, duration, work mode, time zone, status/flags, correction state. |
| Available actions | Filter by date/timezone/employee/status; view detail; approve/reject corrections (DM/TL/HRM); manual entry (HRM); export (permitted). |
| Permissions | `attendance.view@scope`, `attendance.correct.approve@scope`, `attendance.export@scope`. |
| Validation | Date range bounded; timezone allowlist; employee in scope; correction reason; no self-approval. |
| Loading state | Summary + table skeleton; filters remain usable. |
| Empty state | No records for period; distinguish no data from no matches. |
| Error state | Retry; invalid filter message; export failure explained. |
| Success state | Correction applied; totals refresh; export download only after generation. |
| Dependencies | ATT-007–ATT-015, ORG-006, GEN-011. |
| Requirements | ATT-007, ATT-008, ATT-009, ATT-010, ATT-011, ATT-012, ATT-013, ATT-014, ATT-015, ATT-016. |

### 4.8 Screen 8 — Offboarding Management

| Field | Detail |
|---|---|
| Intended users | HRM (owner), ITA (clearance), DM (request/team view). |
| Primary purpose | Manage departures, clearance, access revocation, and archive. |
| Required data | Departures, last working day, reason category, clearance progress, asset returns, revocation status, archive status. |
| Available actions | Initiate offboarding (HRM), open details, filter, cancel/postpone with reason, archive when eligible. |
| Permissions | `offboarding.initiate@organisation`, `offboarding.view@scope`, `offboarding.archive@organisation`. |
| Validation | Last working day valid; reason category; duplicate active process; archive blocked until revocation/clearance. |
| Loading state | Queue skeleton; progress placeholders. |
| Empty state | "No offboarding in progress" + initiate action if permitted. |
| Error state | Retry; archive blocked message with missing steps. |
| Success state | Process created; progress updated; archive confirmed only after HR + IT confirmations. |
| Dependencies | OFF-001–OFF-009, IAM-009/011, AST-003. |
| Requirements | OFF-001, OFF-002, OFF-005, OFF-006, OFF-007, OFF-008, OFF-009, IAM-009, IAM-011. |

### 4.9 Screen 9 — Document Management

| Field | Detail |
|---|---|
| Intended users | HRM, ITA (IT/asset docs), DM (shared dept docs), EMP/INT (own permitted docs). |
| Primary purpose | Browse, search, upload, and access documents within classification and scope. |
| Required data | Title, category, classification, owner, related record, version, size, updated date, access level, expiry. |
| Available actions | Search/filter, upload (permitted), open details, download (permitted), request access, no fake preview. |
| Permissions | `document.view@classification`, `document.upload@scope`, `document.download@classification`; grants. |
| Validation | Required metadata; allowed file types/size; classification; related record valid; no unauthorized title leakage. |
| Loading state | Table skeleton; upload progress per file. |
| Empty state | No documents: upload action if permitted; no matches: clear filters. |
| Error state | Upload failure with reason; scan quarantine; retry; download denial explained. |
| Success state | Document available after scan; version visible; download audited. |
| Dependencies | DOC-001–DOC-015, EMP-009, GEN-011. |
| Requirements | DOC-001, DOC-002, DOC-004, DOC-005, DOC-010, DOC-011, DOC-012, DOC-014, DOC-015. |

### 4.10 Screen 10 — Identity & Access Management

| Field | Detail |
|---|---|
| Intended users | SA (role catalogue/security), ITA (accounts/revocation), HRM (read relevant status). |
| Primary purpose | Manage application accounts, role assignments, access status, and revocations. |
| Required data | Account, linked employee, role/scope, authentication method, status, last login, sessions, recent security events. |
| Available actions | Create/suspend/deactivate account, assign/remove role within policy, revoke sessions, view audit, request provisioning. |
| Permissions | `iam.account.manage@organisation`, `role.assign@organisation` (bounded), `iam.revoke@organisation`, `audit.view`. |
| Validation | Cannot revoke own last admin; role scope valid; privileged roles need approval; reason required; no self-escalation. |
| Loading state | Account table skeleton; action pending state. |
| Empty state | No accounts match; no security events. |
| Error state | Denial explanation; conflict if role changed; retry. |
| Success state | Account/role updated; sessions revoked; audit event; no fake external provisioning. |
| Dependencies | IAM-001–IAM-015, AUTH-010/012, AUD-001. |
| Requirements | IAM-001, IAM-002, IAM-004, IAM-005, IAM-006, IAM-007, IAM-009, IAM-010, IAM-011, IAM-012, IAM-014, IAM-015. |

### 4.11 Screen 11 — Leave & Administrative Requests

| Field | Detail |
|---|---|
| Intended users | EMP/INT (request), DM/TL (approve), HRM (policy/escalation), EX (aggregate). |
| Primary purpose | Submit, review, approve, and track leave and administrative requests. |
| Required data | Request type, dates, duration, status, requester, approver, balance (where tracked), attachments, calendar. |
| Available actions | New request, cancel, approve/reject with reason, view calendar, filter. |
| Permissions | `leave.request.self`, `leave.approve@scope`, `leave.manage@organisation` for policy; no self-approval. |
| Validation | Date order; overlap; balance; notice period; required documents; half-day eligibility. |
| Loading state | Queue/calendar skeleton; submit pending state. |
| Empty state | No requests; no leave configured; no absences in period. |
| Error state | Validation errors; insufficient balance; approver unavailable; retry. |
| Success state | Request created; approver notified; decision recorded; balance ledger updated on approval. |
| Dependencies | LEAVE-001–LEAVE-014, ORG-006, NOTIF-001/002. |
| Requirements | LEAVE-002, LEAVE-003, LEAVE-004, LEAVE-005, LEAVE-006, LEAVE-007, LEAVE-009, LEAVE-010, LEAVE-011, LEAVE-012, LEAVE-014. |

### 4.12 Screen 12 — Asset Management

| Field | Detail |
|---|---|
| Intended users | ITA (manage), HRM (read), DM/TL (read team), EMP/INT (own). |
| Primary purpose | Track assets and allocations. |
| Required data | Asset tag, type, model, serial (restricted), status, assignee, allocation/return dates, condition, warranty. |
| Available actions | Allocate, return, change status, maintenance, filter, view history. |
| Permissions | `asset.manage@organisation` (ITA), `asset.view@scope`; serial restricted. |
| Validation | Asset available; assignee active; one active assignment; condition required; reason for lost/disposed. |
| Loading state | Summary/table skeleton; action pending. |
| Empty state | No assets; no assignments; clear filters. |
| Error state | Conflict if already allocated; retry; permission denial. |
| Success state | Allocation/return recorded; history updated; audit event. |
| Dependencies | AST-001–AST-009, EMP-001, ONB-006, OFF-003. |
| Requirements | AST-001, AST-002, AST-003, AST-004, AST-005, AST-006, AST-007, AST-008, AST-009. |

### 4.13 Screen 13 — Workforce Analytics

| Field | Detail |
|---|---|
| Intended users | Executive, HRM (organisation), DM/TL (scoped), SA (system metrics only). |
| Primary purpose | Provide consistent workforce metrics and trends. |
| Required data | Headcount, hires, departures, turnover, attendance, leave usage, open roles, task completion; definitions; date range; data freshness. |
| Available actions | Change period/scope (within permission), view chart/table, export (permitted), drill down where a real route exists. |
| Permissions | `analytics.view@scope`; no individual compensation/identity; export permission. |
| Validation | Date range bounded; scope cannot be expanded; small-group suppression; unsupported metric hidden. |
| Loading state | Chart/table skeletons; partial failures isolated. |
| Empty state | "No data for this period"; definition unavailable; not zero. |
| Error state | Retry; per-widget error; export failure explained. |
| Success state | Metrics match definitions; freshness shown; export audited. |
| Dependencies | ANA-001–ANA-008, EMP-013, ATT-010, REC-003, OFF-002, TASK-013. |
| Requirements | ANA-001, ANA-002, ANA-003, ANA-004, ANA-005, ANA-006, ANA-007, ANA-008, GEN-011. |

### 4.14 Screen 14 — Login & Authentication

| Field | Detail |
|---|---|
| Intended users | All unauthenticated users; active accounts. |
| Primary purpose | Authenticate securely and route to the correct post-login destination. |
| Required data | Login identifier/password; optional SSO control only if configured; session policy; generic error; MFA challenge if enforced. |
| Available actions | Sign in, show/hide password (accessible), SSO only when configured, forgot password, no fake "continue" link. |
| Permissions | Unauthenticated; rate-limited; no account enumeration. |
| Validation | Required fields; email/identifier format; generic invalid-credential message; lockout/throttle message; `next` allowlist. |
| Loading state | Submit pending; button disabled; no double submit. |
| Empty state | Not applicable; form guidance instead. |
| Error state | Generic credentials error; network error with retry; lockout guidance; no account existence leak. |
| Success state | Session created; redirect to validated `next` or dashboard; audit event; no fake SSO/MFA claims. |
| Dependencies | AUTH-001–AUTH-014, IAM-001, NOTIF-002 (reset email). |
| Requirements | AUTH-001, AUTH-003, AUTH-005, AUTH-006, AUTH-007, AUTH-008, AUTH-009, AUTH-013, AUTH-014, IAM-001, SET-006. |

### 4.15 Screen 15 — Forgot / Reset Password

| Field | Detail |
|---|---|
| Intended users | Unauthenticated users who need account recovery. |
| Primary purpose | Request a reset link and set a new password with a valid token. |
| Required data | Email/identifier; generic request response; reset token; new password; policy guidance. |
| Available actions | Request reset; open tokenised reset page; set new password; return to sign in. |
| Permissions | Unauthenticated; rate-limited; token single-use. |
| Validation | Email format; generic response for unknown accounts; token validity/expiry; password policy; matching confirmation. |
| Loading state | Submit pending; no information leak via timing/message. |
| Empty state | Not applicable. |
| Error state | Invalid/expired token; weak password; network error; generic request response. |
| Success state | Password changed; sessions revoked per policy; user can sign in; audit event; no fake "dispatched" without a real email provider. |
| Dependencies | AUTH-004, AUTH-005, AUTH-006, AUTH-013, NOTIF-002. |
| Requirements | AUTH-004, AUTH-005, AUTH-006, AUTH-013, AUTH-014, NOTIF-002. |

### 4.16 Screen 16 — Add / Edit Employee

| Field | Detail |
|---|---|
| Intended users | HRM; read-only for others where permitted. |
| Primary purpose | Create or update an employee record with validated data. |
| Required data | Legal name, work email, personal contact, employment type, department, location, job title, manager, start date, contract metadata, role/provisioning intent, emergency contact (optional), documents. |
| Available actions | Save, cancel, add another, upload documents, request provisioning; no anchor pretending to save. |
| Permissions | `employee.create@organisation`, `employee.edit@organisation`; field-level restrictions. |
| Validation | Required fields; unique work email/employee number; valid department/location/title/manager; date logic; duplicate warning; contract dates; role constraints. |
| Loading state | Form skeleton; save pending; disable duplicate submit. |
| Empty state | Not applicable; guidance for missing reference data (e.g., no departments). |
| Error state | Field errors; server conflict; summary alert; unsaved-changes warning; no data loss. |
| Success state | Employee created/updated; onboarding started if configured; audit event; redirect to profile/onboarding; no fake provisioning. |
| Dependencies | EMP-001–EMP-016, ORG-002/003/004/005, DOC-001, ONB-001, IAM-010. |
| Requirements | EMP-001, EMP-002, EMP-003, EMP-004, EMP-005, EMP-006, EMP-007, EMP-008, EMP-009, EMP-012, EMP-015, EMP-016, GEN-008. |

### 4.17 Screen 17 — Department & Organisation Structure

| Field | Detail |
|---|---|
| Intended users | HRM, SA (structural config), EX (read), DM/TL (scoped read). |
| Primary purpose | View and manage departments, leadership, and reporting structure. |
| Required data | Departments, parent, manager/lead, headcount, locations, leadership, effective dates. |
| Available actions | Add department (HRM/SA, approval), edit/archive, view chart; no broken external link. |
| Permissions | `department.manage@organisation`; `department.view@scope`; structural changes audited. |
| Validation | Unique code/name; valid parent; no cycles; cannot archive with active employees; legal entity required. |
| Loading state | Card/tree skeleton. |
| Empty state | No departments: create action if permitted; no direct reports: explanation. |
| Error state | Cycle/conflict error; retry; partial chart failure isolated. |
| Success state | Department created/updated; hierarchy refreshed; audit event; approval recorded if required. |
| Dependencies | ORG-001–ORG-008, EMP-005, IAM-006. |
| Requirements | ORG-001, ORG-002, ORG-003, ORG-004, ORG-005, ORG-006, ORG-007, ORG-008, ORG-010. |

### 4.18 Screen 18 — Recruitment Management

| Field | Detail |
|---|---|
| Intended users | HRM; hiring DM (own requisitions); interviewers (assigned candidates). |
| Primary purpose | Manage requisitions and candidate pipelines. |
| Required data | Requisition, department, location, headcount, status; candidates, stage, source, CV, consent, interviews, offers. |
| Available actions | Create/open/close requisition, add candidate, move stage, schedule interview, record feedback, issue offer, convert hire. |
| Permissions | `recruitment.manage@scope`; candidate data highly confidential; interviewer limited. |
| Validation | Requisition valid; consent required; stage transition allowed; interview date valid; offer approval; no automated decision. |
| Loading state | Pipeline/table skeleton; action pending. |
| Empty state | No requisitions; no candidates in stage; clear filters. |
| Error state | Stage conflict; duplicate candidate; retry; permission denial. |
| Success state | Stage updated; history preserved; offer approval recorded; conversion creates employee/onboarding. |
| Dependencies | REC-001–REC-009, EMP-001, ONB-001, DOC-001. |
| Requirements | REC-001, REC-002, REC-003, REC-004, REC-005, REC-006, REC-007, REC-008, REC-009. |

### 4.19 Screen 19 — Onboarding Details

| Field | Detail |
|---|---|
| Intended users | HRM, ITA, DM/TL, EMP/INT (own tasks). |
| Primary purpose | Complete an individual onboarding checklist and provisioning. |
| Required data | Employee, start date, template, tasks/owners/due dates, documents, equipment, access requests, progress. |
| Available actions | Complete/waive task, upload document, request equipment, request access, send reminder, activate/complete with permission. |
| Permissions | Task completion by owner; `onboarding.complete@organisation` for activation; document permissions. |
| Validation | Dependencies complete; evidence where required; mandatory tasks; documents valid; no completion with open mandatory tasks unless audited override. |
| Loading state | Checklist skeleton; action pending. |
| Empty state | No tasks: template issue message; no documents: request action. |
| Error state | Dependency blocks completion; upload failure; retry; permission denial. |
| Success state | Task complete; progress updated; activation confirmed; audit event; no fake external provisioning. |
| Dependencies | ONB-003–ONB-011, DOC-001, AST-002, IAM-010, NOTIF-001. |
| Requirements | ONB-003, ONB-004, ONB-005, ONB-006, ONB-007, ONB-008, ONB-009, ONB-010, ONB-011. |

### 4.20 Screen 20 — Offboarding Details

| Field | Detail |
|---|---|
| Intended users | HRM (owner), ITA (assets/access), DM/TL (handover). |
| Primary purpose | Complete clearance, equipment return, access revocation, and archive. |
| Required data | Employee, last working day, reason category, checklist, equipment, handover, revocation matrix, archive state. |
| Available actions | Mark clearance complete, record equipment return, confirm revocation, view handover, seal/archive with approval. |
| Permissions | `offboarding.manage@organisation`; `iam.revoke@organisation`; `asset.manage`; archive requires HR+IT. |
| Validation | Mandatory clearance; asset return where required; revocation confirmed; last working day; archive approval; no self-approval. |
| Loading state | Checklist/matrix skeleton; action pending. |
| Empty state | No assets assigned; no revocation required (explicit, not blank). |
| Error state | Archive blocked with missing steps; revocation failure; retry. |
| Success state | Clearance complete; access revoked; archive confirmed; audit event; record remains readable. |
| Dependencies | OFF-002–OFF-010, IAM-009/011, AST-003, DOC-009. |
| Requirements | OFF-002, OFF-003, OFF-004, OFF-005, OFF-006, OFF-007, OFF-008, OFF-009, OFF-010, IAM-009, IAM-011. |

### 4.21 Screen 21 — Document Details & Version History

| Field | Detail |
|---|---|
| Intended users | HRM/owner (manage), authorized viewers (read), EMP/INT (own where permitted). |
| Primary purpose | Inspect a document, versions, access, acknowledgements, and signatures. |
| Required data | Metadata, classification, current version, version history, access matrix, acknowledgement rate, audit events, expiry. |
| Available actions | Preview/download (permitted), upload new version, grant/revoke access (permitted), request acknowledgement, request signature only if provider configured. |
| Permissions | `document.view@classification`, `document.manage`, `document.grant`; highly confidential grant needs second approver. |
| Validation | File validation; version number; grant expiry/reason; classification; signature provider availability. |
| Loading state | Preview/version skeleton; upload progress. |
| Empty state | No prior versions; no acknowledgements; no signature provider (explicit). |
| Error state | Preview failure; unsupported type; download denial; retry. |
| Success state | New version available; access matrix updated; acknowledgement tracked; audit event. |
| Dependencies | DOC-002–DOC-015, AUD-001. |
| Requirements | DOC-002, DOC-003, DOC-004, DOC-005, DOC-006, DOC-007, DOC-008, DOC-009, DOC-013, DOC-014, DOC-015. |

### 4.22 Screen 22 — Audit Logs

| Field | Detail |
|---|---|
| Intended users | SA (all), ITA (security/account), HRM (HR events), EX (summary only). |
| Primary purpose | Review append-only evidence of security and business actions. |
| Required data | Event time UTC, actor, action, resource, outcome, request ID, redacted summary; filters; retention notice. |
| Available actions | Filter by actor/action/resource/outcome/date; paginate; export (permitted); no edit/delete. |
| Permissions | `audit.view@category`; export permission; no raw sensitive payloads. |
| Validation | Date range bounded; filter allowlist; export limit; no cross-category leakage. |
| Loading state | Table skeleton; count placeholders. |
| Empty state | No events for filters; clear filters; no false "no activity" if query failed. |
| Error state | Retry; invalid range; export failure. |
| Success state | Results ordered; counts accurate; export audited; tamper-evidence status visible if implemented. |
| Dependencies | AUD-001–AUD-008, GEN-003. |
| Requirements | AUD-001, AUD-002, AUD-003, AUD-004, AUD-005, AUD-006, AUD-007, AUD-008. |

### 4.23 Screen 23 — Employee Profile & Personal Settings

| Field | Detail |
|---|---|
| Intended users | EMP, INT (self only). |
| Primary purpose | Maintain personal contact, localization, notifications, and sessions. |
| Required data | Contact details, emergency contact, address, language/time zone, notification preferences, active sessions, password/reset entry point. |
| Available actions | Save permitted fields, request sensitive change, update preferences, revoke session, start password reset. |
| Permissions | Self-service; sensitive fields require HR approval; no access to other users. |
| Validation | Email/phone format; emergency contact completeness; time zone valid; current password/re-auth for sensitive changes; session ownership. |
| Loading state | Form skeleton; save pending; session list loading. |
| Empty state | No active sessions beyond current; no emergency contact. |
| Error state | Field errors; conflict; session revocation failure; retry. |
| Success state | Preferences saved; session revoked; confirmation; audit event where required. |
| Dependencies | EMP-008, EMP-016, AUTH-010, NOTIF-003, SET-005. |
| Requirements | EMP-008, EMP-016, AUTH-010, AUTH-011, NOTIF-003, SET-005. |

---

## 5. Navigation destinations without designed screens

The Phase 1 audit found sidebar destinations that have no corresponding designed screen. They must be addressed explicitly. **No new screen is silently invented.**

| Destination in export | Appears in | Recommendation | Rationale | Canonical route/requirement |
|---|---|---|---|---|
| Notifications | Multiple sidebars/top bars | **Add a minimal top-bar notification panel now; defer a full notification centre screen.** | Notifications are needed for workflows; a full screen is not designed. | Top-bar panel; `NOTIF-001`; full screen deferred. |
| Departments | Several sidebars | **Merge into Organisation Structure.** | Duplicate of the org structure concept. | `/organisation`; `ORG-002`. |
| Employee Documents | Sidebars/profile | **Merge into Document Management filtered by employee, and the profile Documents tab.** | Avoid a parallel document module. | `/documents?employee=...`; `DOC-010`, `DOC-015`. |
| Performance Reviews | Sidebar/profile | **Remove from navigation until a performance module is designed.** | No designed module, rules, or data source. | Deferred; `OUT-004`. |
| User Permissions | Sidebar | **Merge into Identity & Access Management (assignment) and an admin settings area (role catalogue).** | Role assignment and role design are related but need clear authority. | `/identity`; `IAM-002`, `IAM-007`. |
| System Settings | Sidebar | **Add a minimal administrator settings screen in a later design phase; remove the dead link until then.** | Configuration is required, but no screen is designed. | Deferred; `SET-001`–`SET-006`. |
| Attendance Analytics | Sidebar | **Merge into Attendance Management summary and Workforce Analytics.** | Duplicate analytics surface. | `/attendance`, `/analytics`; `ANA-003`. |
| Performance Analytics | Sidebar | **Defer/remove until performance data exists.** | No performance module. | Deferred; `OUT-004`. |
| Company Assets / Equipment Allocation | Sidebar | **Merge into one Assets module.** | Duplicate labels for the same domain. | `/assets`; `AST-001`. |
| Leave Management / Leave Requests | Sidebar | **Merge into Leave & Administrative Requests.** | Duplicate routes for the same workflow. | `/leave`; `LEAVE-002`. |
| Interns | Sidebar | **Merge into Employee Directory with an employment-type filter.** | Interns are employees with a type, not a separate directory. | `/employees?type=intern`; `EMP-010`. |
| Daily Reports | Sidebar | **Merge into Task & Daily Reports.** | Same module. | `/tasks?view=reports`; `TASK-006`. |
| My Workspace | Sidebar | **Canonical `/workspace`.** | One self-service route. | `/workspace`; `ATT-001`. |
| Overview | Sidebar | **Canonical dashboard `/`.** | One dashboard route. | `/`; `ANA-001`. |
| Identity & Access | Sidebar | **Canonical `/identity`.** | One identity route. | `/identity`; `IAM-001`. |
| Document Library | Sidebar | **Canonical `/documents`.** | One document route. | `/documents`; `DOC-001`. |
| Employee Directory | Sidebar | **Canonical `/employees`.** | One directory route. | `/employees`; `EMP-010`. |

### 5.1 Required design gaps (not additional designed screens)

These are states or variants needed for implementation, not new product screens. They should reuse the existing visual system.

| Gap | Required for | Recommendation |
|---|---|---|
| Reset-password token page | `AUTH-004` | Auth-layout variant; not a new product screen. |
| MFA challenge | `AUTH-008` if enabled | Auth-layout variant; only if MFA is configured. |
| Notification panel | `NOTIF-001` | Top-bar popover; full screen deferred. |
| Permission-denied state | All scoped screens | Shared component, not a screen. |
| 404 / 500 states | All routes | Shared route states. |
| Empty/loading/error states | All data screens | Shared state components. |
| Confirmation dialogs | Destructive actions | Shared dialog, not a screen. |
| Admin settings | `SET-001`–`SET-006` | Defer or design later; do not ship a dead nav link. |
| Audit/summary export view | `GEN-011` | Could be a modal or generated file; no new screen required. |

---

## 6. Cross-screen state requirements

Every data-driven screen must implement the following. A screen is not complete if any state is missing.

| State | Required behaviour | Accessibility |
|---|---|---|
| Initial loading | Layout-matched skeleton; no full-page spinner for content | `aria-busy="true"`; announce politely where appropriate |
| Refreshing | Preserve content; subtle busy indicator | Do not steal focus |
| Empty (no records) | Explain why; offer a permitted action | Headings and descriptive text |
| Empty (no matches) | Explain filters; offer clear filters | Focus moves to results summary |
| Validation error | Field-level messages; summary | `aria-invalid`, `aria-describedby`, focus first error |
| API error | Human message; retry; request ID | `role="alert"` or live region |
| Permission denied | Explain restriction without leaking existence | Clear heading; safe next step |
| Not found | 404 content | Correct status code |
| Conflict | Explain stale data; offer reload | Focus on conflict message |
| Rate limited | Retry-after guidance | Accessible message |
| Success | Inline confirmation or toast; no fake success | Announced politely |
| Session expired | Preserve return path; re-authenticate | Clear message |

---

## 7. Requirement coverage matrix

| Requirement module | Screens |
|---|---|
| GEN (cross-cutting) | All screens |
| ORG | 1, 2, 3, 7, 16, 17, 19, 20 |
| AUTH | 14, 15, 23 |
| IAM | 3, 10, 16, 20, 23 |
| EMP | 1, 2, 3, 5, 16, 17, 23 |
| ONB | 4, 16, 19 |
| OFF | 1, 8, 20 |
| ATT | 1, 5, 7, 13 |
| TASK | 1, 5, 6, 13 |
| LEAVE | 1, 11, 13 |
| DOC | 2, 3, 9, 16, 19, 21, 23 |
| AST | 3, 8, 12, 19, 20 |
| REC | 1, 13, 18 |
| ANA | 1, 7, 13 |
| AUD | 3, 10, 20, 21, 22 |
| NOTIF | 4, 5, 6, 11, 19, 23 |
| SET | 10, 14, 17, 22, 23 |

---

## 8. Per-screen acceptance checklist

A screen is implementation-ready only when:

- [ ] Route exists and is reachable from navigation.
- [ ] Intended users and permissions are implemented server-side.
- [ ] Required data comes from the API, not hardcoded records.
- [ ] Every action works or is explicitly unavailable with a reason.
- [ ] Validation is implemented client- and server-side.
- [ ] Loading, empty, no-match, error, 403, 404, conflict, and success states exist.
- [ ] Keyboard and screen-reader paths are verified.
- [ ] Responsive behaviour is verified at 360/768/1024/1440.
- [ ] No console errors, dead links, or fake success.
- [ ] Tests exist for the critical path and permission denial.
- [ ] Visual parity is reviewed against the Stitch screen.

---

## 9. Screen mapping summary

- 23 of 23 designed screens are mapped to requirements.
- 0 designed screens are missing.
- 17 navigation destinations without designs are addressed: merged, deferred, or recommended for a later design.
- 9 design gaps are identified as states/variants, not new product screens.
- 8 screens are primarily read-only or analytics; 15 involve data entry or workflow actions.
- The mapping does not claim that any prototype interaction works. It defines what must be built.

**End of screen requirements mapping.**


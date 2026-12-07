# BN2 Workforce — Software Requirements Specification

**Document ID:** BN2W-SRS  
**Version:** 1.0 (Phase 2)  
**Status:** Proposed for review and approval  
**Date:** 2026-12-05  
**Basis:** Phase 1 audit and architecture (`docs/FRONTEND_AUDIT.md`, `docs/DESIGN_TOKENS.md`, `docs/COMPONENT_ARCHITECTURE.md`, `docs/FRONTEND_ARCHITECTURE.md`, `docs/TECHNICAL_DEBT.md`, `docs/IMPLEMENTATION_ROADMAP.md`) and the Phase 2 product brief.  
**Implementation status:** No frontend, backend, Django models, migrations, or API integrations have been built.

---

## 1. Document control

### 1.1 Purpose

This SRS defines the product scope, roles, functional requirements, business rules, and acceptance criteria for BN2 Workforce. It is the contract between product, design, engineering, security, and operations for Phases 3–12.

### 1.2 Scope of this document

In scope:

- Workforce administration and employee lifecycle.
- Organisation structure.
- Authentication, authorization, roles, and access management.
- Employee records, onboarding, offboarding.
- Attendance and work management.
- Tasks, daily reports, and manager feedback.
- Leave and administrative requests.
- Documents and data classification.
- Assets.
- Recruitment.
- Analytics and audit.
- Notifications and settings needed to support the above.

Out of scope for the initial release is listed in section 10.

### 1.3 Relationship to Phase 1

Phase 1 established that the Stitch export is a visual prototype with no working navigation, authentication, data layer, or business logic. This SRS therefore specifies the **product**, not the HTML. It does not contradict Phase 1 findings. Where it introduces a decision, the decision is marked and linked to `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md`.

### 1.4 Approval

This document requires sign-off from the product owner, HR lead, IT/security lead, and engineering lead before Phase 3 begins. Items marked **Assumption** require explicit confirmation or an approved safe default.

---

## 2. Product context

### 2.1 Product vision

BN2 Workforce is a centralised workforce management and administration platform covering the employee lifecycle, attendance, work coordination, leave, documents, assets, recruitment, identity, analytics, and audit.

### 2.2 Organisational context

- Independent product initiative, not a confirmed commissioned BN2 SMART GROUP system.
- Initial scale: approximately 100 people.
- May include employees, interns, managers, HR personnel, IT administrators, executives, remote workers, and international workers.
- No access to real company data, identity providers, infrastructure, or policies is assumed.
- All demonstrations use fictional data.

### 2.3 Architectural context

The planned stack is a modular monolith:

- Next.js + React + TypeScript frontend.
- Django + Django REST Framework backend.
- PostgreSQL database.
- `/api/v1` REST API.
- Session-cookie authentication with CSRF protection (proposed).

This SRS is technology-agnostic where possible but respects these boundaries.

### 2.4 Scale assumptions

| Dimension | Initial assumption | Status |
|---|---:|---|
| Active users | ~100 | Confirmed in brief |
| Employees + interns | ~100–150 records | Proposed |
| Departments | 6–15 | Proposed |
| Legal entities | 1–3 | Assumption |
| Countries | 1–5 | Assumption |
| Concurrent users | 10–30 | Proposed |
| Documents | 10,000–100,000 | Proposed |
| Audit events/year | 1–5 million | Proposed |

These are planning assumptions, not measured facts.

---

## 3. Definitions

| Term | Meaning |
|---|---|
| Organisation | The single BN2 Workforce tenant. |
| Legal entity | A employing legal company within the organisation. |
| Department | An organisational unit with a manager and employees. |
| Team | A subset of a department led by a team leader. |
| Person | A human identity, which may have one or more employment records over time. |
| Employee | An employment relationship record for a person. Used broadly to include interns and contractors where the context allows. |
| Employment type | Permanent, fixed-term, part-time, intern, contractor, or other configured type. |
| Employment status | Draft, onboarding, active, on leave, offboarding, archived, cancelled. |
| Application account | A login identity in BN2 Workforce. Separate from the employment record. |
| Role | A named bundle of permissions assigned with a scope. |
| Permission | A single allowed action on a resource, e.g. `employee.edit`. |
| Scope | The boundary of a permission: self, team, department, legal entity, organisation. |
| Field group | A set of related sensitive fields with its own access permission. |
| Workflow record | A record representing a process (onboarding, leave request, approval). |
| Audit event | An append-only record of a security- or business-relevant action. |
| PII | Personally identifiable information. |
| Highly confidential | The most restricted data classification; access is exceptional and audited. |
| Demo data | Clearly labelled fictional data used for development and demonstration. |

---

## 4. Actors

| Code | Actor | Summary |
|---|---|---|
| SA | Super Administrator | Application/platform administration; no automatic HR data access. |
| EX | Executive | Organisation-wide strategic visibility; limited editing. |
| HRM | HR Manager | Employee lifecycle and HR records. |
| ITA | IT Administrator | Accounts, access execution, assets, security events. |
| DM | Department Manager | Department work, reports, team approvals. |
| TL | Team Leader | Team coordination; conditional approvals. |
| EMP | Employee | Self-service. |
| INT | Intern | Restricted self-service. |
| SYS | System | Scheduled jobs, notifications, retention, integrations. |

Detailed role definitions are in `docs/STAKEHOLDER_AND_USER_ROLES.md`. The permission model is in `docs/ROLE_PERMISSION_MATRIX.md`.

---

## 5. Requirement conventions

### 5.1 Identifiers

Requirement IDs use the module prefix and a three-digit number:

```text
GEN, ORG, AUTH, IAM, EMP, ONB, OFF, ATT, TASK, LEAVE, DOC, AST, REC, ANA, AUD, NOTIF, SET, OUT
```

Examples: `AUTH-001`, `EMP-014`, `LEAVE-006`.

### 5.2 Priority (MoSCoW)

| Priority | Meaning |
|---|---|
| Must | Required for the initial production release. |
| Should | Important; include unless a documented constraint prevents it. |
| Could | Desirable; may be deferred without breaking the core product. |
| Won't | Explicitly out of scope for the initial release. |

### 5.3 Status

| Status | Meaning |
|---|---|
| C | Confirmed by the Phase 2 brief or accepted Phase 1 scope. |
| P | Proposed product requirement; requires approval. |
| A | Assumption-dependent; requires a decision before implementation. |

### 5.4 Requirement table fields

Every functional requirement includes:

- **ID** and requirement statement.
- **Priority** and **status**.
- **Primary roles**.
- **Preconditions**.
- **Acceptance criteria**.
- **Dependencies**.

Business rules and edge cases are detailed in `docs/BUSINESS_WORKFLOWS.md`.

---

## 6. Functional requirements

### 6.1 General and cross-cutting (GEN)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| GEN-001 | Every API request is authenticated and authorized server-side using role, scope, field-group, ownership, and workflow-state checks. | Must | P | SYS | Identity and permission model implemented | Unauthenticated requests return 401; unauthorized actions return 403/404; no endpoint relies on UI hiding alone. | AUTH-001, IAM-002 |
| GEN-002 | Access is denied by default when no permission or scope matches. | Must | P | SYS | Permission catalogue exists | A user with no matching permission receives a denial; no implicit allow path exists. | IAM-003 |
| GEN-003 | Security- and business-relevant actions write an append-only audit event with actor, action, resource, outcome, timestamp, and request ID. | Must | P | SYS | Audit service available | Creating, editing, approving, exporting, viewing sensitive data, and revoking access each produce an audit event. | AUD-001 |
| GEN-004 | All timestamps are stored in UTC and rendered in the configured local time zone. | Must | P | SYS | Time-zone configuration exists | A record created in one zone displays the same instant in another zone; stored value is UTC. | ORG-003 |
| GEN-005 | All large lists use server-side pagination, filtering, ordering, and search with validated parameters. | Must | P | SYS | Data APIs exist | Lists return a bounded page; invalid page/filter values are rejected; counts are accurate for the filter. | EMP-010, DOC-010 |
| GEN-006 | Employment, financial, approval, and audit history is never destructively deleted through the application. | Must | P | SYS | Domain model supports archival | Deleting/archiving an employee preserves history; audit records cannot be edited or deleted via the app. | EMP-014, AUD-001 |
| GEN-007 | Demo data is clearly labelled, environment-gated, and never presented as real company data in production. | Must | C | SYS | Environment configuration | Non-production data shows a demo banner; production rejects demo seed mode; no fictional integration is shown as active. | SET-001 |
| GEN-008 | API errors use a consistent envelope with a stable code, human-readable message, field errors where applicable, and request ID; internal details are never exposed. | Must | P | SYS | API foundation | A validation error returns 422 with field errors; an unexpected error returns 500 without stack trace; request ID is present. | — |
| GEN-009 | The user interface meets WCAG 2.2 AA for the supported workflows. | Must | P | SYS | Design system and components | Automated axe checks pass on critical pages; keyboard and screen-reader paths are verified; no colour-only status. | — |
| GEN-010 | Retry-prone mutations (submissions, approvals, provisioning requests) support idempotency keys. | Should | P | SYS | API foundation | Repeating the same request with the same key does not create a duplicate record. | — |
| GEN-011 | Every data export is permission-checked, scope-limited, audited, and rate-limited. | Must | P | HRM, ITA, EX | Export feature exists | Unauthorized export is denied; export records actor, filter, row count, and time; bulk confidential export requires approval. | AUD-001 |
| GEN-012 | Organisation settings that affect business behaviour are configurable without a code deployment. | Should | P | SA, HRM | Settings model exists | An authorized administrator can change a supported setting; the change is validated and audited; no redeploy is required. | SET-001 |

### 6.2 Organisation and structure (ORG)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| ORG-001 | The system supports one organisation containing one or more legal entities. | Must | P | SA, HRM | Organisation initialized | At least one legal entity exists; employees and departments reference a valid entity. | — |
| ORG-002 | Departments form a hierarchy with a code, name, parent, manager, effective dates, and status. | Must | P | HRM, SA | Legal entity exists | A department can be created under a parent; cycles are rejected; headcount is derived, not manually inconsistent. | ORG-001 |
| ORG-003 | Locations store country, city, address, time zone, and work-calendar reference. | Must | P | HRM, SA | Organisation exists | Each location has a valid IANA time zone; employees assigned to a location inherit its calendar and display zone. | ORG-001 |
| ORG-004 | Job titles/positions are a managed catalogue reusable across departments. | Must | P | HRM | Organisation exists | A job title can be created and referenced by employees; renaming does not break historical records. | ORG-001 |
| ORG-005 | Reporting relationships are explicit, effective-dated, and acyclic. | Must | P | HRM | Employees exist | A manager can be assigned; self-reporting and cycles are rejected; history preserves prior managers. | EMP-005 |
| ORG-006 | Work calendars define working days and public holidays per country/location and are versioned. | Must | P | HRM | Locations exist | Attendance and leave calculations use the applicable calendar; changing a calendar does not silently rewrite history. | ORG-003 |
| ORG-007 | Departments and locations with historical records are archived, not deleted. | Must | P | HRM, SA | Records exist | Archive hides the unit from new assignments but preserves history; deletion is blocked when referenced. | GEN-006 |
| ORG-008 | An organisation chart view shows reporting lines and department structure within the viewer's scope. | Should | P | EX, HRM, DM, TL | Reporting data exists | The chart renders from current effective relationships; restricted fields are not shown; large structures remain usable. | ORG-005 |
| ORG-009 | Multi-tenancy is not implemented in the initial release, but core entities carry an organisation reference to avoid a future rewrite. | Could | P | SA | Domain model | All top-level entities are associated with one organisation; no cross-organisation access path exists. | — |
| ORG-010 | Organisation structure changes that affect reporting, legal entity, or cost ownership require an approval and are audited. | Should | P | HRM, SA, EX | Approval workflow exists | A structural change is proposed, approved by the configured approver, and recorded with before/after values. | IAM-006 |

### 6.3 Authentication (AUTH)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| AUTH-001 | Users authenticate with credentials over HTTPS and receive a server-side session using an HttpOnly, Secure, SameSite cookie. | Must | P | All | Account exists and is active | Valid credentials create a session; invalid credentials do not; the cookie is not readable by JavaScript. | IAM-001 |
| AUTH-002 | Users can log out, which invalidates the current session server-side. | Must | P | All | Authenticated session | After logout, the session cookie cannot access protected endpoints; the login page is shown. | AUTH-001 |
| AUTH-003 | Sessions expire after a configurable idle timeout and a configurable absolute lifetime. | Must | P | SA, All | Session policy configured | An idle session expires; an absolute expiry applies even with activity; the user sees a clear session-expired message. | AUTH-001 |
| AUTH-004 | Password reset is enumeration-safe, time-limited, single-use, and delivered through a configured email channel. | Must | P | All | Email delivery configured | The request response is identical for existing and non-existing accounts; the token expires and cannot be reused; the reset is audited. | AUTH-005, NOTIF-002 |
| AUTH-005 | Passwords meet a configurable policy covering length, breached-password checks where available, and no forced composition rules that reduce usability. | Must | P | All | Auth service | Weak or breached passwords are rejected with guidance; password hashes use a modern adaptive algorithm; plaintext is never stored or logged. | — |
| AUTH-006 | Login and reset endpoints are rate-limited and apply progressive lockout. | Must | P | SYS | Auth service | Repeated failures are throttled; lockout is temporary and communicated generically; successful login resets the counter. | AUTH-001 |
| AUTH-007 | Unsafe requests require a valid CSRF token tied to the session. | Must | P | SYS | Session auth | A request without a valid CSRF token is rejected; a valid token succeeds; token rotation follows login. | AUTH-001 |
| AUTH-008 | MFA can be enabled per role or organisation when a supported authenticator is configured; it is never advertised as active otherwise. | Should | A | SA, All | MFA provider/configuration decided | Enrolled users complete a second factor; unenrolled users in an enforced group are blocked; the UI reflects actual state. | AUTH-001 |
| AUTH-009 | SSO through OIDC or SAML can be enabled behind a feature flag when an authorised identity provider is configured. | Could | A | SA, All | IdP decision and credentials | The SSO button appears only when configured; login redirects to the provider; a failed assertion is rejected and audited. | AUTH-001, IAM-010 |
| AUTH-010 | Users can view and revoke their own active sessions. | Must | P | All | Session store | Active sessions show device/time metadata without secrets; revoking one invalidates it immediately; other sessions remain until revoked. | AUTH-001 |
| AUTH-011 | Sensitive actions (role change, compensation reveal, bulk export, break-glass) require recent re-authentication. | Should | P | SA, HRM, ITA, EX | Session auth | A stale session is challenged before the action; a successful challenge allows one action and is audited. | AUTH-003 |
| AUTH-012 | Role changes and access revocations invalidate affected sessions or permission caches immediately. | Must | P | SYS | Permission cache/session store | A revoked user receives 401/403 on the next request; the UI clears stale permissions. | IAM-014 |
| AUTH-013 | Successful and failed login, logout, reset, and lockout events are audited without storing passwords or tokens. | Must | P | SYS | Audit service | Each event records actor (if known), outcome, time, request ID, and minimal source metadata; no secret is recorded. | AUD-001 |
| AUTH-014 | Authentication errors do not disclose whether an account exists, is disabled, or has a specific role. | Must | P | SYS | Auth service | Login and reset return generic messages; timing does not materially differ; lockout messaging is generic. | AUTH-004, AUTH-006 |

### 6.4 Identity and access management (IAM)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| IAM-001 | Application accounts are separate from employment records and are linked explicitly. | Must | P | SA, ITA, HRM | Employee and account models exist | An employee can exist without an account; an account can be disabled without deleting employment; the link is auditable. | EMP-001 |
| IAM-002 | Roles are assigned with an explicit scope and optional expiry. | Must | P | SA, ITA | Role catalogue exists | A role assignment without scope is rejected; scoped access is enforced; expiry removes access automatically. | PERM-002 (matrix) |
| IAM-003 | The permission catalogue is versioned, documented, and shared by API and UI. | Must | P | SA | Permission model | Adding/removing a permission is migration-safe; the UI consumes the same names; stale permissions are rejected. | — |
| IAM-004 | Roles receive the minimum permissions required for their purpose; no role implies all permissions. | Must | P | SA | Role catalogue | A new role starts with no permissions; each grant is explicit; tests prove no role has unrestricted access. | IAM-003 |
| IAM-005 | Super Administrator does not automatically receive HR field access, compensation, identity documents, or leave approval. | Must | P | SA | Field permissions | SA can administer the platform but receives 403 for compensation unless separately granted. | IAM-004 |
| IAM-006 | Separation-of-duties rules are enforced for self-approval, role escalation, compensation, offboarding archive, and highly confidential access. | Must | P | SYS | Permission model | Each SOD rule has a passing denial test; conflicts cannot be bypassed by holding multiple roles. | IAM-004 |
| IAM-007 | Privileged role assignments and removals require a second approver and are audited. | Must | P | SA, EX | Approval workflow | The requester cannot approve their own request; the assignment activates only after approval; both identities are recorded. | IAM-006 |
| IAM-008 | Access provisioning requests are recorded with requester, subject, role, scope, justification, and status. | Should | P | ITA, HRM, SA | Workflow record exists | A request moves through requested → approved/rejected → provisioned; no request is silently dropped. | IAM-002 |
| IAM-009 | Offboarding triggers revocation of application roles, sessions, and external-account deactivation tasks. | Must | P | HRM, ITA | Offboarding workflow | Revocation is required before archive; completion is confirmed by IT; the user loses access immediately. | OFF-005 |
| IAM-010 | External identity provisioning is represented as an explicit intent and is executed only when a real integration is configured. | Must | P | ITA, SA | Integration decision | Without an integration, the request is recorded as "not configured"; the UI does not claim success. | AUTH-009 |
| IAM-011 | External account deactivation is tracked to confirmation when an integration exists, and as a manual task otherwise. | Must | P | ITA | Offboarding workflow | The task cannot be marked complete without a confirmation reference or a documented manual check. | IAM-010 |
| IAM-012 | Break-glass access is time-bound, reason-required, alerted, and reviewed after use. | Should | P | SA, ITA | Security policy | Access expires automatically; an alert is sent; a review record is required; the action is fully audited. | AUTH-011, AUD-001 |
| IAM-013 | Privileged access is reviewed periodically, with attestations recorded. | Could | P | SA, EX | Access review feature | A review campaign lists assignments; reviewers attest or revoke; results are retained. | IAM-007 |
| IAM-014 | Permission changes take effect immediately and cannot be bypassed by cached client state. | Must | P | SYS | Permission cache | A revoked permission is denied on the next request; the client refetches the principal after a 401/403. | AUTH-012 |
| IAM-015 | A user cannot grant themselves a role, permission, or scope they do not already hold. | Must | P | SYS | Role management | Self-escalation attempts are rejected and audited; no UI path allows it. | IAM-006 |

### 6.5 Employee records (EMP)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| EMP-001 | HR can create an employee record with legal name, work email, employment type, department, location, job title, manager, and start date. | Must | P | HRM | Department, location, job title exist; actor has `employee.create@organisation` | The employee is created with a generated number and draft/onboarding status; required fields are validated; an audit event is written. | ORG-002, ORG-003, ORG-004, EMP-002 |
| EMP-002 | Employee numbers are unique, configurable in format, and generated atomically. | Must | P | SYS, HRM | Numbering setting exists | Concurrent creations cannot produce duplicates; the number is immutable after assignment; the format is documented. | SET-001 |
| EMP-003 | Employment type and employment status are separate controlled vocabularies. | Must | P | HRM | Vocabularies configured | An employee has exactly one current type and status; invalid transitions are rejected; history retains prior values. | EMP-004 |
| EMP-004 | Employee status follows a defined lifecycle: draft → onboarding → active → on leave → offboarding → archived, with cancellation/failure paths. | Must | P | HRM, SYS | Status machine implemented | Only allowed transitions succeed; each transition records actor, time, reason, and effective date; archived records remain readable. | BUSINESS_WORKFLOWS |
| EMP-005 | Each employment has a department, location, job title, manager, and effective start date. | Must | P | HRM | Organisation data exists | Assignment is validated against active records; a manager cannot be the employee; changes preserve history. | ORG-002, ORG-005 |
| EMP-006 | Contract metadata is recorded with type, start, end (if any), probation, and status, without assuming a jurisdiction-specific template. | Must | P | HRM | Employment exists | Contract dates are validated; expiring contracts are reportable; contract documents are linked, not embedded. | DOC-001 |
| EMP-007 | Compensation records are separately permissioned, versioned, and never included in general employee views. | Must | P | HRM | Field permissions | Only HRM with compensation permission can read/manage; every view/change is audited; exports require additional approval. | ROLE_PERMISSION_MATRIX |
| EMP-008 | Emergency contact details are stored separately from general contact data and are visible only to the subject and authorized HR, with exceptional manager access audited. | Should | P | HRM, EMP, INT | Employee record | The subject can manage contacts; HRM can view; manager access requires an explicit emergency action and is audited. | EMP-011 |
| EMP-009 | Identity document metadata (type, issuer, expiry, verification status) is stored without exposing full numbers in general views. | Must | P | HRM | Document module | Numbers are masked; full reveal is a separate audited action; expired documents are flagged. | DOC-001 |
| EMP-010 | The employee directory supports server-side search, filters (department, location, employment type, status), sorting, pagination, and table/grid views. | Must | P | HRM, DM, TL, EX, SA | Employee data exists | Results respect scope and field permissions; filters combine correctly; page bounds are enforced; counts match. | GEN-005 |
| EMP-011 | The employee profile renders tabs and fields according to the viewer's field-level permissions. | Must | P | All | Profile data exists | Unauthorized fields are absent, not merely hidden; restricted tabs show a permission-denied state; profile loads within target time. | ROLE_PERMISSION_MATRIX |
| EMP-012 | Employee edits validate input, prevent stale overwrites, and record before/after changes. | Must | P | HRM | Employee exists | Invalid data is rejected with field errors; concurrent edits using an old version return 409; changes are audited. | GEN-008 |
| EMP-013 | Employment changes (department, manager, title, location, type, status) are effective-dated and preserve history. | Must | P | HRM | Employee exists | A future-dated change does not alter current state until effective; prior values remain queryable; reports use the correct effective record. | ORG-005 |
| EMP-014 | Employees are archived, never destructively deleted, when employment ends. | Must | P | HRM | Offboarding complete | Archive preserves the record, documents, and history; the employee disappears from active lists; restoration is controlled and audited. | OFF-007, GEN-006 |
| EMP-015 | Creation and updates detect probable duplicates by work email and legal name plus start date. | Should | P | HRM | Employee data | A likely duplicate is flagged for review; the user can justify continuation; the decision is audited. | EMP-001 |
| EMP-016 | Employees can request updates to permitted own fields; sensitive changes require HR approval. | Should | P | EMP, INT, HRM | Self-service enabled | Contact changes may apply directly per policy; legal name, bank, ID, and compensation require approval; requests are tracked. | EMP-011 |
| EMP-017 | Rehiring links a new employment to the prior person record without overwriting history. | Should | P | HRM | Prior record exists | A rehire creates a new employment; prior employment remains archived; access and onboarding are re-run. | EMP-014 |
| EMP-018 | Employee records expose a completeness checklist for mandatory onboarding data. | Should | P | HRM | Onboarding workflow | Missing mandatory fields are listed; onboarding completion is blocked until resolved; the checklist is permission-aware. | ONB-009 |

### 6.6 Onboarding (ONB)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| ONB-001 | HR can initiate onboarding from an accepted offer or a newly created employee. | Must | P | HRM | Employee or candidate exists | An onboarding process is created with owner, start date, and template; duplicate active processes are prevented. | EMP-001, REC-006 |
| ONB-002 | Onboarding templates are configurable by employment type, location, and department. | Should | P | HRM | Template model exists | A template selects the applicable checklist; changes affect new processes, not in-flight ones unless explicitly applied. | ORG-002, ORG-003 |
| ONB-003 | Onboarding checklists contain tasks with owner, due date, category (HR/IT/manager/employee), status, and dependencies. | Must | P | HRM, ITA, DM, TL, EMP, INT | Onboarding exists | Tasks are assigned and visible to owners; blocked tasks cannot complete before dependencies; overdue tasks are identifiable. | ONB-001 |
| ONB-004 | Task completion can require evidence (note, document, confirmation) and is audited. | Should | P | HRM, ITA, DM, EMP, INT | Task exists | A task requiring evidence cannot complete without it; completion records actor and time; reopening requires a reason. | DOC-001, AUD-001 |
| ONB-005 | Onboarding collects required documents with classification, expiry, and verification status. | Must | P | HRM, EMP, INT | Document module | Required documents are listed; missing/expired documents block completion where configured; access is restricted. | DOC-001, EMP-009 |
| ONB-006 | Onboarding can request equipment and create an asset allocation task. | Must | P | HRM, ITA | Asset module | A request is created and tracked; allocation links the asset to the employee; completion is confirmed by IT. | AST-002 |
| ONB-007 | Onboarding records application-access provisioning intent with role and scope, without claiming external provisioning when no integration exists. | Must | P | HRM, ITA | IAM workflow | The request is visible and actionable; without integration it is marked "manual/not configured"; no fake success. | IAM-010 |
| ONB-008 | Onboarding progress is calculated from mandatory tasks and displayed to authorized users. | Must | P | HRM, DM, EMP, INT | Checklist exists | Progress updates when tasks complete; the calculation excludes optional tasks; totals are consistent. | ONB-003 |
| ONB-009 | Onboarding completion requires all mandatory tasks and approvals; incomplete onboarding cannot silently become active. | Must | P | HRM | Checklist exists | Completion is blocked while mandatory tasks are open; an override requires a reason and privileged approval; status transition is audited. | ONB-003, EMP-004 |
| ONB-010 | Reminders and escalations are sent for upcoming and overdue onboarding tasks. | Should | P | SYS | Notification service | Owners receive reminders; overdue tasks escalate per configuration; duplicate reminders are suppressed. | NOTIF-001 |
| ONB-011 | Onboarding can be cancelled or withdrawn with a reason, preserving the record. | Should | P | HRM | Onboarding active | Cancellation stops tasks and notifies owners; the record remains for audit; restart creates a new process or explicit reopening. | ONB-001 |

### 6.7 Offboarding (OFF)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| OFF-001 | HR can initiate offboarding with last working day, reason category, and optional notes. | Must | P | HRM | Employee active | A process is created with owner and checklist; the last working day is validated; duplicate active processes are prevented. | EMP-004 |
| OFF-002 | Offboarding checklists cover HR, IT, manager, finance/asset, and employee clearance tasks. | Must | P | HRM, ITA, DM, EMP | Process exists | Tasks have owners and due dates; mandatory tasks block archive; completion is auditable. | OFF-001 |
| OFF-003 | Equipment return is tracked with asset, condition, return date, and confirmation. | Must | P | ITA, HRM | Assets assigned | Returned assets are released from the employee; missing/damaged assets are flagged; history is preserved. | AST-003 |
| OFF-004 | Knowledge and work handover is recorded with recipient, notes, and optional documents. | Should | P | DM, EMP | Process exists | Handover is assigned and acknowledged; incomplete handover is visible; the record is retained. | TASK-001, DOC-001 |
| OFF-005 | Access revocation is a mandatory offboarding step covering application roles, sessions, and external accounts. | Must | P | ITA, HRM | Process exists | Revocation is confirmed before archive; sessions are invalidated; external deactivation is confirmed or marked manual. | IAM-009, IAM-011 |
| OFF-006 | Account suspension timing is configurable relative to the last working day and is enforced. | Must | P | ITA, HRM | Policy configured | The account is suspended at the configured time; an early/late exception requires approval and audit. | AUTH-001 |
| OFF-007 | Final documents and the employment record are sealed and archived without destructive deletion. | Must | P | HRM | Clearance complete | Archive requires HR and IT confirmations; records remain readable per retention; archive is audited. | GEN-006, OFF-005 |
| OFF-008 | Retention and purge rules are configurable and applied by a scheduled, audited process. | Must | A | HRM, SA | Retention policy approved | Records are retained for the configured period; purge requires approval and produces evidence; legal hold blocks purge. | SET-003 |
| OFF-009 | Offboarding can be cancelled or postponed with a reason before access revocation. | Should | P | HRM | Process not archived | Cancellation restores the employee to active status where appropriate; completed revocation steps are not silently undone. | OFF-001 |
| OFF-010 | A reversible error path exists for offboarding initiated in mistake, with privileged approval. | Could | P | HRM, SA | Process exists | Reversal is approved, audited, and restores access only after security review; no automatic re-provisioning. | OFF-009 |

### 6.8 Attendance and time management (ATT)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| ATT-001 | Employees can check in for the current workday from the application. | Must | P | EMP, INT, DM, TL, HRM | Active employment; no open attendance record | A record is created with UTC timestamp, work mode, and source; duplicate open check-in is rejected. | ATT-004, ORG-006 |
| ATT-002 | Employees can check out, closing the open attendance record. | Must | P | EMP, INT | Open attendance record | Check-out time is recorded; duration is calculated; checking out twice is rejected. | ATT-001 |
| ATT-003 | Employees can start and end one or more breaks during an open attendance record. | Must | P | EMP, INT | Open attendance record | Break start/end are recorded; total break duration is calculated; overlapping breaks are rejected. | ATT-001 |
| ATT-004 | An employee can have at most one open attendance record at a time. | Must | P | SYS | Attendance service | A second open record is rejected; stale open records are flagged for correction, not silently closed. | ATT-001 |
| ATT-005 | Work schedules define expected days, hours, time zone, and grace periods per employee or group. | Must | P | HRM | Organisation calendars | A schedule can be assigned; attendance is evaluated against it; changes are effective-dated. | ORG-006 |
| ATT-006 | Work mode (office, remote, hybrid, field) is recorded or derived per attendance record. | Should | P | EMP, HRM | Work-mode configuration | The mode is stored with the record; reports can filter by mode; no geolocation is required. | ATT-001 |
| ATT-007 | Employees and authorized managers can view timesheets by day/week/month within scope. | Must | P | EMP, DM, TL, HRM | Attendance data | Totals match records; time zones are labelled; restricted employees are not exposed. | ATT-013 |
| ATT-008 | Employees can request a correction to their own attendance with date, times, reason, and optional evidence. | Must | P | EMP, INT | Attendance record or missing entry | A correction request is created; original values are preserved; the requester cannot approve it. | ATT-009 |
| ATT-009 | Managers or HR can approve or reject attendance corrections with a reason. | Must | P | DM, TL, HRM | Correction request | Approval updates the record and preserves the original; rejection requires a reason; both are audited. | IAM-006 |
| ATT-010 | Attendance anomalies (late, early, missing, long break, holiday work) are flagged for review and are not automatically treated as misconduct. | Must | P | HRM, DM | Attendance evaluated | Flags are informational; no disciplinary status is created; managers can annotate/resolve; reports distinguish flags from approved corrections. | BUSINESS_WORKFLOWS |
| ATT-011 | Missing attendance records are detectable and resolvable through correction or an approved manual entry. | Must | P | HRM, DM | Schedule exists | Missing days are listed; a manual entry requires reason and approval; resolution is audited. | ATT-008, ATT-014 |
| ATT-012 | Public holidays and non-working days are excluded from expected attendance according to the applicable calendar. | Must | P | SYS, HRM | Calendar configured | A holiday does not count as absence; holiday work is flagged separately; calendar changes are versioned. | ORG-006 |
| ATT-013 | Attendance is stored in UTC and displayed in the employee's or viewer's configured time zone with the zone label. | Must | P | SYS | Time-zone config | A record displays consistently across zones; the zone is visible where ambiguity is possible; no hardcoded CET/WET. | GEN-004 |
| ATT-014 | HR can create or adjust an attendance record manually with a mandatory reason and audit trail. | Should | P | HRM | Permission | Manual entries are marked as manual; the reason is stored; the employee can see the correction. | ATT-009 |
| ATT-015 | Authorized users can export attendance data for a bounded date range within their scope. | Should | P | HRM, DM | Export permission | Export respects scope and filters; the export is audited; sensitive metadata is minimised. | GEN-011 |
| ATT-016 | Attendance data is not used to compute an automated productivity or performance score. | Must | P | SYS | Analytics design | No productivity score is derived from attendance; analytics label attendance as operational, not performance. | ANA-007 |

### 6.9 Tasks and daily reports (TASK)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| TASK-001 | Managers and team leaders can create and assign tasks to employees within their scope. | Must | P | DM, TL | Assignee active; actor has task.assign scope | A task is created with assignee, creator, department, and status; cross-scope assignment is rejected. | EMP-005 |
| TASK-002 | Tasks record title, description, priority, due date, status, assignee, creator, and optional links/attachments. | Must | P | DM, TL, EMP | Task exists | Required fields are validated; description supports safe text; attachments follow document rules. | DOC-001 |
| TASK-003 | Task status follows a controlled workflow: todo → in progress → blocked → done, with cancellation. | Must | P | DM, TL, EMP | Task exists | Only allowed transitions succeed; done requires configured evidence; reopening requires a reason. | TASK-009 |
| TASK-004 | Task priority uses a controlled vocabulary (low, normal, high, urgent) and is displayed consistently. | Should | P | DM, TL | Task exists | Priority is validated; filters and badges use the same vocabulary; no free-text priority. | TASK-002 |
| TASK-005 | Due dates are validated, and overdue tasks are identifiable without changing their status automatically. | Must | P | DM, TL, EMP | Task exists | Past due dates are rejected on creation unless explicitly allowed; overdue is derived; no silent status change. | TASK-002 |
| TASK-006 | Employees can submit a daily report with date, summary, work completed, blockers, and linked tasks. | Must | P | EMP, INT | Active employment | One report per employee per day is enforced; the date cannot be in the future; the report is editable before review. | TASK-001 |
| TASK-007 | Daily reports can include supporting documents or links subject to document permissions. | Should | P | EMP, INT | Document module | Attachments are permission-checked; removing an attachment is audited; sensitive documents are not exposed to unauthorized reviewers. | DOC-001 |
| TASK-008 | Managers can review reports and provide feedback with an optional follow-up status. | Should | P | DM, TL | Report submitted | Feedback is stored with author and time; the employee can see it; editing feedback creates a revision or audit event. | TASK-006 |
| TASK-009 | Task completion can require evidence (note, link, or document) according to configuration. | Should | P | DM, TL, EMP | Task exists | A task requiring evidence cannot move to done without it; the evidence is linked and auditable. | DOC-001 |
| TASK-010 | Tasks and reports are visible only within the assignee/manager/HR scope. | Must | P | SYS | Scope model | An employee sees own tasks; a manager sees team tasks; HR sees aggregate or authorised detail; cross-team access is denied. | IAM-002 |
| TASK-011 | Tasks can be reassigned with a reason; the original assignee and history are preserved. | Should | P | DM, TL | Task exists | Reassignment requires a reason; the new assignee is notified; history shows both assignees. | TASK-003 |
| TASK-012 | A manager cannot review or approve their own report or task completion where a conflict exists. | Should | P | SYS | Review workflow | Self-review is rejected; an alternate reviewer or HR escalation is required. | IAM-006 |
| TASK-013 | Task status, reassignment, completion, and report review changes are audited. | Must | P | SYS | Audit service | Each change records actor, before/after status, and time; history is visible to authorised users. | AUD-001 |

### 6.10 Leave and administrative requests (LEAVE)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| LEAVE-001 | Leave types are configurable per legal entity/country with code, name, paid/unpaid flag, balance tracking, approval requirement, and document requirement. | Must | A | HRM | Legal review or approved default | A type can be created without code changes; jurisdiction-specific values are configuration, not hardcoded; changes are effective-dated. | SET-002 |
| LEAVE-002 | Employees can submit a leave request with type, start/end date or half-day, reason, and optional supporting document. | Must | P | EMP, INT | Eligible employment and leave type | The request is created in pending status; required fields are validated; the employee can view its status and history. | LEAVE-001 |
| LEAVE-003 | Leave requests are validated for date order, overlapping requests, applicable calendar, notice period, and balance where tracked. | Must | P | SYS | Leave type configured | Invalid ranges are rejected; overlapping approved/pending leave is flagged; balance shortfall is blocked or warned per policy. | ORG-006, LEAVE-004 |
| LEAVE-004 | Leave balances are calculated from an auditable ledger of entitlement, accrual, usage, adjustment, carryover, and expiry. | Must | A | HRM | Policy configured | The balance reconciles to ledger entries; manual adjustments require reason and approval; no balance is edited without a ledger event. | LEAVE-001 |
| LEAVE-005 | Leave approval follows a configurable hierarchy by type, duration, department, and legal entity. | Must | P | DM, TL, HRM | Approver configuration | The correct approver is selected; escalation applies when unavailable; the requester cannot approve. | IAM-002 |
| LEAVE-006 | Approvers can approve or reject with a reason; rejection reasons are visible to the requester. | Must | P | DM, TL, HRM | Pending request | Decision is recorded with actor/time; rejection requires a reason; the requester is notified; balance updates only on approval. | LEAVE-005 |
| LEAVE-007 | Employees can cancel pending requests and request cancellation of approved leave according to policy. | Must | P | EMP, INT | Request exists | Pending cancellation is immediate; approved cancellation requires approval where configured; balance is restored correctly. | LEAVE-004 |
| LEAVE-008 | Leave submission, decision, cancellation, and upcoming absence generate notifications to the relevant parties. | Should | P | SYS | Notification service | The requester and approver receive appropriate notifications; no medical detail is included; duplicates are suppressed. | NOTIF-001 |
| LEAVE-009 | An absence calendar shows approved leave within the viewer's scope with privacy-preserving detail. | Should | P | DM, TL, HRM, EMP | Approved leave exists | Team members see dates and leave type where appropriate, not reasons or medical documents; cross-scope access is denied. | LEAVE-006 |
| LEAVE-010 | Administrative requests (documents, equipment, access, letters) use a separate configurable request workflow. | Should | P | EMP, INT, HRM, ITA | Request types configured | A request is submitted, routed, and tracked; sensitive attachments follow document rules; completion is auditable. | DOC-001 |
| LEAVE-011 | A user cannot approve their own leave or a request in which they are the subject or direct beneficiary. | Must | P | SYS | Approval workflow | Self-approval is rejected even for HRM/DM; an alternate approver is required. | IAM-006 |
| LEAVE-012 | Jurisdiction-specific leave entitlements, accrual, carryover, and expiry are configurable; the product does not invent statutory rules. | Must | A | HRM | Legal review | No statutory value is hardcoded; unconfigured rules produce a clear "policy not configured" state, not a guess. | LEAVE-001, LEAVE-004 |
| LEAVE-013 | Approval authority can be delegated for a date range without transferring HR data access. | Should | P | DM, TL, HRM | Delegation configured | Delegated approvals record both identities; delegation expires; self-delegation and scope escalation are rejected. | IAM-006 |
| LEAVE-014 | Leave requests, decisions, balance adjustments, and cancellations are audited. | Must | P | SYS | Audit service | Each event records actor, request, before/after state, and time; history is visible to authorised users. | AUD-001 |

### 6.11 Documents and records (DOC)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| DOC-001 | Authorized users can upload a document with title, category, classification, owner, related employee/entity, and optional expiry. | Must | P | HRM, ITA, DM, EMP, INT | Upload permission and storage configured | Metadata is mandatory; the file is stored privately; the upload is scanned and audited; the document appears only within scope. | DOC-011 |
| DOC-002 | Documents are stored in private object storage and accessed through short-lived signed URLs after an authorization check. | Must | P | SYS | Storage configured | No public bucket URL is exposed; an expired URL fails; an unauthorized request cannot obtain a URL. | DOC-004 |
| DOC-003 | Document versions are immutable; uploading a new version creates a new version and preserves prior versions. | Must | P | HRM, ITA | Document exists | Version numbers increase; the current pointer changes; prior versions remain retrievable by authorized users; restore creates a new version. | DOC-001 |
| DOC-004 | Access is granted by role, scope, classification, ownership, or explicit time-bound grant, and denied by default. | Must | P | HRM, SA | Permission model | Unauthorized users cannot list or open the document; grants are auditable; highly confidential grants require a second approver. | ROLE_PERMISSION_MATRIX |
| DOC-005 | Every download and preview of a confidential/highly confidential document is audited with actor, document, version, time, and outcome. | Must | P | SYS | Audit service | Audit event is written even on denied attempts; no document content is stored in the audit event. | AUD-001 |
| DOC-006 | Document preview is sandboxed and supports only approved file types; active content is not rendered inline. | Must | P | SYS | Preview service | HTML/SVG/script content cannot execute in the application origin; unsupported types offer download instead; CSP applies. | DOC-011 |
| DOC-007 | Documents can be assigned for acknowledgement, with due date and completion tracking. | Should | P | HRM, EMP, INT | Document exists | Assigned users see the document; acknowledgement records user/time; overdue acknowledgements are reportable. | DOC-004 |
| DOC-008 | Signature requests are supported only through an authorised e-signature provider; otherwise the feature is unavailable and not presented as legally binding. | Could | A | HRM | Provider decision | Without a provider, no "signed" status is produced; with a provider, status and evidence are synchronised and audited. | DOC-003 |
| DOC-009 | Documents follow configurable retention, archival, and legal-hold rules; expiry is flagged. | Must | A | HRM, SA | Retention policy approved | Expired documents are flagged; purge requires approval and evidence; legal hold blocks deletion; archival preserves access controls. | SET-003 |
| DOC-010 | Document search and filtering operate on permitted metadata and never expose unauthorized titles or contents. | Must | P | HRM, ITA, DM | Document metadata | Search results respect scope and classification; counts do not leak restricted documents; filters are validated. | DOC-004, GEN-005 |
| DOC-011 | Uploads are validated for size, extension, declared MIME type, detected content type, and malware; limits are configurable. | Must | P | SYS | Storage/scanner | Oversized or disallowed files are rejected; MIME spoofing is detected; infected files are quarantined and never served. | — |
| DOC-012 | Document categories are configurable and determine default classification, retention, and required metadata. | Must | P | HRM, SA | Category model | A category can be created with defaults; changing defaults does not silently reclassify existing documents. | DOC-001 |
| DOC-013 | A document access matrix shows which roles/users can view, download, or manage a document. | Should | P | HRM, SA | Access grants exist | The matrix reflects effective access; it does not expose users outside the viewer's scope; changes are audited. | DOC-004 |
| DOC-014 | Document deletion is soft or retention-driven; destructive deletion requires privileged approval and leaves an audit record. | Must | P | SA, HRM | Retention policy | A deleted document is unavailable but recoverable during the retention window; permanent purge is approved and evidenced. | GEN-006, DOC-009 |
| DOC-015 | Employees can view their own permitted documents and required acknowledgements without seeing other employees' documents. | Must | P | EMP, INT | Self-service | Own documents are listed by category; restricted internal notes are absent; access is audited where required. | DOC-004 |

### 6.12 Assets (AST)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| AST-001 | Assets have a catalogue with type, manufacturer, model, serial number, purchase/warranty dates, status, and location. | Must | P | ITA | Asset module | Required fields are validated; serial numbers are unique where applicable; status is controlled. | — |
| AST-002 | IT can allocate an available asset to an active employee with allocation date, condition, and optional agreement. | Must | P | ITA | Asset available; employee active | Allocation creates an active assignment; an asset cannot have two active assignees; the employee sees the assignment. | EMP-001 |
| AST-003 | Assets can be returned, with date, condition, and notes; the assignment is closed and history preserved. | Must | P | ITA | Active assignment | Return releases the asset; condition is recorded; the asset status updates; history remains. | AST-002 |
| AST-004 | Asset status follows a controlled lifecycle: available, allocated, in maintenance, lost, retired, disposed. | Must | P | ITA | Asset exists | Only allowed transitions succeed; lost/disposed require a reason; status changes are audited. | AST-001 |
| AST-005 | Asset assignment history shows employee, dates, condition, and return details. | Must | P | ITA, HRM | Assignments exist | History is immutable; current assignment is distinguishable; unauthorized users cannot view other assignments. | AST-002 |
| AST-006 | Maintenance and repair records can be logged against an asset. | Should | P | ITA | Asset exists | A maintenance record captures dates, provider, cost (if permitted), and outcome; the asset is unavailable while in maintenance. | AST-004 |
| AST-007 | Onboarding can request assets and offboarding can require their return, linked to the respective workflows. | Must | P | ITA, HRM | Onboarding/offboarding exists | Requests and returns appear in the workflow; completion updates the asset; missing returns block offboarding archive where configured. | ONB-006, OFF-003 |
| AST-008 | Asset identifiers and assignment details are restricted to IT/HR and the assignee. | Must | P | ITA, HRM, EMP, INT | Permission model | Managers do not see serial numbers by default; employees see their own assignments; access is audited. | ROLE_PERMISSION_MATRIX |
| AST-009 | Asset allocation, return, status change, and maintenance are audited. | Must | P | SYS | Audit service | Each event records actor, asset, employee, and before/after state. | AUD-001 |

### 6.13 Recruitment (REC)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| REC-001 | HR/DM can create a requisition with title, department, location, employment type, headcount, and status. | Must | P | HRM, DM | Department exists | A requisition can be drafted, opened, put on hold, and closed; approval is configurable; duplicate active requisitions are visible. | ORG-002 |
| REC-002 | Candidates are recorded with name, contact, source, CV, consent, and current stage; candidate data is classified highly confidential. | Must | P | HRM, DM | Requisition exists | Required fields and consent are validated; access is scoped to the requisition; candidate data is not visible to unrelated users. | DOC-001 |
| REC-003 | Candidate stages follow a configurable pipeline (applied, screening, interview, offer, hired, rejected, withdrawn). | Must | P | HRM, DM | Candidate exists | Only allowed transitions succeed; stage history is preserved; rejection/withdrawal requires a reason. | REC-002 |
| REC-004 | Interviews can be scheduled with interviewer, date/time, mode, and feedback. | Should | P | HRM, DM | Candidate in interview stage | Scheduling checks interviewer availability where integrated; feedback is stored; no automated hiring decision is made. | REC-003 |
| REC-005 | Offers record terms, approval, issue date, expiry, and acceptance status. | Should | P | HRM | Candidate in offer stage | Offer approval is required; acceptance advances the candidate; declined/expired offers are recorded; no payroll data is created. | REC-003 |
| REC-006 | A hired candidate can be converted into an employee, linking the candidate, offer, and onboarding process without duplicate data entry. | Must | P | HRM | Offer accepted | Conversion creates one employee and one onboarding; the candidate is marked hired; the link is preserved. | EMP-001, ONB-001 |
| REC-007 | Candidate data follows a configurable retention and anonymisation policy. | Must | A | HRM, SA | Retention policy | Candidates are retained for the configured period; anonymisation removes PII while preserving aggregate metrics; deletion is audited. | SET-003 |
| REC-008 | Recruitment data is visible only to HR and the hiring manager for the requisition. | Must | P | HRM, DM | Scope model | Other managers cannot see candidates; interviewers see only assigned candidates; access is audited. | IAM-002 |
| REC-009 | Requisition, candidate stage, interview, offer, and conversion actions are audited. | Must | P | SYS | Audit service | Each event records actor, candidate/requisition, before/after stage, and time. | AUD-001 |

### 6.14 Analytics and reporting (ANA)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| ANA-001 | The dashboard presents permission-scoped KPIs for headcount, onboarding, attendance, leave, recruitment, and tasks. | Must | P | EX, HRM, DM, TL | Aggregate APIs exist | KPIs match documented definitions; scope is enforced; no individual sensitive data appears in aggregate tiles. | EMP-010, ATT-007 |
| ANA-002 | Headcount can be analysed by department, location, legal entity, employment type, and status, using effective dates. | Must | P | EX, HRM, DM, TL | Employee data | Figures reconcile to source records; historical dates use effective records; scope filtering works. | EMP-013 |
| ANA-003 | Attendance summaries show presence, absence, corrections, and anomalies without ranking employees. | Should | P | HRM, DM | Attendance data | Totals reconcile; anomalies are labelled; no productivity ranking is produced. | ATT-010 |
| ANA-004 | Recruitment metrics show open requisitions, pipeline counts, time-to-hire, and offer acceptance where data exists. | Should | P | HRM, DM | Recruitment data | Definitions are documented; missing data is shown as unavailable, not zero; scope applies. | REC-003 |
| ANA-005 | Retention/turnover metrics use documented definitions and effective dates. | Should | P | EX, HRM | Employee lifecycle data | The definition is visible; figures reconcile; small groups are suppressed where required. | EMP-004 |
| ANA-006 | Reports can be exported within scope and permission, with audit and rate limiting. | Must | P | EX, HRM, DM | Export permission | Export respects filters and scope; sensitive fields require additional permission; the export is audited. | GEN-011 |
| ANA-007 | Analytics must not present attendance as a productivity or performance score. | Must | P | SYS | Analytics design | No combined productivity metric exists; labels and documentation state the limitation. | ATT-016 |
| ANA-008 | Aggregates suppress or blur groups below a configurable threshold to reduce re-identification risk. | Should | P | SYS | Aggregate queries | A group below the threshold is hidden or merged; the rule is documented; tests verify suppression. | ANA-001 |

### 6.15 Audit (AUD)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| AUD-001 | Audit events are append-only and cannot be edited or deleted through the application. | Must | P | SYS | Audit store | No update/delete API exists; retention purge is the only removal path and is separately controlled. | GEN-006 |
| AUD-002 | Audit events record event ID, UTC timestamp, actor, action, resource type/ID, outcome, request ID, and a redacted change summary. | Must | P | SYS | Audit service | Required fields are present; sensitive values are masked; correlation with application logs is possible. | — |
| AUD-003 | Audit access is restricted by role and event category; raw sensitive payloads are not exposed. | Must | P | SA, ITA, HRM, EX | Permission model | HRM sees HR events, ITA sees security/account events, SA sees all, EX sees summaries; unauthorized access is denied. | ROLE_PERMISSION_MATRIX |
| AUD-004 | Audit logs support server-side filtering by actor, action, resource, outcome, and date range, with pagination. | Must | P | SA, ITA, HRM | Audit data | Filters combine correctly; date range is bounded; results are ordered; counts match. | GEN-005 |
| AUD-005 | Audit export is permission-checked, bounded, and itself audited. | Should | P | SA, ITA | Export permission | Large exports require approval; the export event records filters and row count; no sensitive payload is included unnecessarily. | GEN-011 |
| AUD-006 | Audit retention is configurable and enforced by a scheduled, audited process. | Must | A | SA | Retention policy | Events are retained for the configured period; purge is evidenced; legal hold is supported. | SET-003 |
| AUD-007 | Audit and application logs minimise PII and never record passwords, tokens, full identity numbers, or document contents. | Must | P | SYS | Logging standard | Log review finds no secrets; sensitive identifiers are masked; retention matches policy. | — |
| AUD-008 | Audit integrity is protected against tampering through restricted storage and, where feasible, hash chaining or signed batches. | Should | P | SA | Audit store | Tampering is detectable; verification evidence is available; the mechanism is documented. | AUD-001 |

### 6.16 Notifications (NOTIF)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| NOTIF-001 | The application provides in-app notifications for assignments, approvals, deadlines, document acknowledgements, and security events. | Should | P | All | Notification service | Notifications are scoped to the recipient; read/unread state persists; no sensitive content is displayed to the wrong user. | — |
| NOTIF-002 | Transactional email is used for password reset and configurable workflow notifications. | Should | P | SYS | Email provider configured | Email is delivered through an approved provider; failures are logged; no password or token is included in application logs. | AUTH-004 |
| NOTIF-003 | Users can configure notification preferences by category, except mandatory security notifications. | Could | P | All | Preferences model | Preferences are saved; mandatory security notices cannot be disabled; changes are audited. | NOTIF-001 |
| NOTIF-004 | Notifications never include compensation, identity numbers, medical details, or full document contents. | Must | P | SYS | Notification templates | Templates are reviewed; a test confirms sensitive fields are absent; links require authentication. | — |
| NOTIF-005 | Notification delivery failures are retried and visible to administrators without blocking the underlying business action. | Should | P | SA, ITA | Notification service | Failures are logged with retry count; the business transaction remains committed; administrators can inspect failures. | NOTIF-001 |

### 6.17 Settings and configuration (SET)

| ID | Requirement and expected behaviour | Priority | Status | Primary roles | Preconditions | Acceptance criteria | Depends on |
|---|---|---|---|---|---|---|---|
| SET-001 | Authorized administrators can configure organisation profile, legal entities, locations, departments, job titles, and numbering formats. | Must | P | SA, HRM | Settings permissions | Changes are validated, effective-dated where needed, and audited; invalid references are rejected. | ORG-001 |
| SET-002 | Leave types, accrual rules, approval chains, and carryover are configurable within approved policy boundaries. | Must | A | HRM | Legal/policy approval | Configuration is versioned; changes do not rewrite historical balances; unconfigured rules are explicit. | LEAVE-001 |
| SET-003 | Document and record retention, archival, legal hold, and purge rules are configurable. | Must | A | SA, HRM | Retention policy approved | Retention is applied by a scheduled job; purge requires approval; legal hold blocks deletion. | DOC-009, AUD-006 |
| SET-004 | Notification templates and event subscriptions are configurable without code changes. | Could | P | SA | Notification service | Templates are validated; sensitive placeholders are restricted; changes are audited. | NOTIF-001 |
| SET-005 | Default language, time zone, date/number format, and currency are configurable per organisation and user. | Must | P | SA, All | Localization model | Defaults apply to new users; users can override where allowed; formatting is consistent across modules. | GEN-004 |
| SET-006 | Integration availability flags are explicit and default to off; the UI never claims an integration is active when it is not configured. | Must | C | SA | Integration registry | Each integration shows configured/not configured; disabling it hides or labels dependent actions; no fake success. | IAM-010 |

---

## 7. Out of scope for the initial release (Won't)

| ID | Excluded capability | Priority | Status | Reason |
|---|---|---|---|---|
| OUT-001 | Payroll calculation, payslips, tax filing, and payment execution. | Won't | C | Not designed; high legal/financial risk; requires a payroll domain. |
| OUT-002 | Biometric time clocks, fingerprint/face recognition, and hardware terminals. | Won't | C | Not designed; privacy and hardware dependencies. |
| OUT-003 | Employee monitoring: keystroke logging, screenshots, continuous location tracking, or activity surveillance. | Won't | C | Not designed; conflicts with privacy and the "attendance is not productivity" principle. |
| OUT-004 | Performance review authoring, calibration, goals, and rating workflows. | Won't | A | Referenced only as a profile tab; no designed module or rules. |
| OUT-005 | Expense claims, reimbursements, and corporate card management. | Won't | C | Not designed; separate financial domain. |
| OUT-006 | Learning management, course delivery, and certification tracking. | Won't | C | Not designed. |
| OUT-007 | Benefits administration and insurance enrolment. | Won't | C | Not designed; jurisdiction-specific. |
| OUT-008 | Multi-tenancy and cross-organisation isolation. | Won't | P | Single organisation assumed; schema keeps an organisation reference for future work. |
| OUT-009 | Native iOS/Android applications. | Won't | P | Responsive web first; no mobile design exists. |
| OUT-010 | Real-time chat, presence, and social feeds. | Won't | C | Not designed; not required for workforce administration. |
| OUT-011 | Legally binding electronic signatures without an authorised provider. | Won't | C | No provider assumed; acknowledgement is not a signature. |
| OUT-012 | External identity provisioning/deactivation without company authorisation and credentials. | Won't | C | No IdP/SCIM access is assumed. |
| OUT-013 | AI/automated candidate scoring, ranking, or rejection. | Won't | C | High bias/legal risk; human decisions only. |
| OUT-014 | A general-purpose custom report builder. | Won't | P | Fixed, documented reports first; avoids an unmaintainable query surface. |
| OUT-015 | Background checks, drug testing, and medical screening. | Won't | C | Sensitive third-party processing; not designed. |

---

## 8. Cross-cutting business rules

Detailed workflows are in `docs/BUSINESS_WORKFLOWS.md`. The following rules apply across modules:

1. **No fake success.** A control either performs its action or is explicitly unavailable with an explanation.
2. **No self-approval.** A user cannot approve their own request or a request where they are the subject/beneficiary.
3. **No automatic misconduct.** Attendance anomalies and late reports are flags, not disciplinary findings.
4. **No productivity scoring from attendance.** Attendance is operational data.
5. **No destructive history deletion.** Archive and retention replace deletion.
6. **Sensitive data is field-level, not screen-level.** Hiding a tab is not authorization.
7. **Every privileged action is audited.** Including denials for sensitive resources.
8. **Configuration over invention.** Statutory, retention, and policy values are configurable and require approval.
9. **Demo data is labelled.** Fictional records and integrations are never presented as real.
10. **One canonical record per person/employment.** Cross-screen contradictions are prohibited by the data model and fixtures.
11. **UTC storage, local display.** Time-zone labels appear wherever ambiguity is possible.
12. **Scope follows the assignment, not the URL.** Client-supplied IDs never expand access.

---

## 9. Data requirements summary

The detailed model is in `docs/DOMAIN_MODEL.md` and `docs/ERD.md`.

- Core entities: Organisation, LegalEntity, Department, Location, Person, Employment, UserAccount, RoleAssignment, Document, Asset, Task, LeaveRequest, OnboardingProcess, OffboardingProcess, Requisition, Candidate, AuditEvent.
- Supporting entities: Contract, CompensationRecord, EmergencyContact, WorkSchedule, AttendanceRecord, BreakRecord, AttendanceCorrection, DailyReport, LeaveType, LeaveBalance, LeaveApproval, DocumentVersion, DocumentAccessGrant, AssetAssignment, Interview, Offer, Notification, Session.
- Workflow records: approvals, checklist tasks, provisioning requests, correction requests, stage transitions.
- Audit records: AuditEvent and access events; append-only.
- Value objects: Address, Money, DateRange, TimeZoneId, EmployeeNumber, Classification, PermissionScope.

Data classification and access rules are in `docs/ROLE_PERMISSION_MATRIX.md` section 5 and `docs/DOMAIN_MODEL.md` section 7.

---

## 10. Non-functional requirements

Measurable non-functional requirements are in `docs/NON_FUNCTIONAL_REQUIREMENTS.md`. They cover security, performance, availability, maintainability, scalability, accessibility, browser support, responsiveness, reliability, backup/recovery, logging, observability, and privacy. They are **proposed engineering targets**, not contractual SLAs.

---

## 11. Traceability to screens

All 23 designed screens are mapped to requirements, data, actions, permissions, validation, and states in `docs/SCREEN_REQUIREMENTS_MAPPING.md`. Navigation destinations without designed screens are addressed there with a recommendation to add, merge, defer, or remove.

---

## 12. Release acceptance criteria

The initial release is acceptable only when:

- [ ] All Must requirements are implemented or have an approved, documented exception.
- [ ] No Critical or High technical-debt item from `docs/TECHNICAL_DEBT.md` remains open without an approved exception.
- [ ] All 23 screens are migrated to real routes and APIs, or explicitly deferred with product approval.
- [ ] No `href="#"`, inert primary action, or fake success path remains.
- [ ] Authentication, authorization, and separation of duties are enforced server-side and tested.
- [ ] Sensitive fields are absent from unauthorized API responses.
- [ ] Loading, empty, error, permission-denied, validation, and success states exist for every data screen.
- [ ] WCAG 2.2 AA verification is recorded for critical workflows.
- [ ] Backup/restore and rollback are tested.
- [ ] Audit logging is complete for security- and business-relevant actions.
- [ ] No unverified integration or legal claim is displayed as fact.
- [ ] Demo data is labelled and cannot seed production.
- [ ] Test results are reported from actual runs, not inferred.

---

## 13. Assumptions and open questions

All assumptions, decisions, open questions, owners, and blocking phases are recorded in `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md`. The most consequential are:

1. Identity provider strategy (application-managed accounts first, SSO later).
2. Jurisdictions, statutory leave, and retention periods.
3. Whether compensation is in the initial release and who approves changes.
4. Whether performance reviews are in scope.
5. Whether external provisioning (Google/Entra/Okta/SCIM) is authorised.
6. The second approver for privileged changes.
7. Whether an Auditor or Finance role is required.
8. Whether multi-entity scope is needed at launch.

No assumption in this SRS should be read as a confirmed company policy.

---

## 14. Requirement summary

Counts by priority and status are reported in `docs/PHASE_2_COMPLETION_REPORT.md` after validation of the requirement tables. The SRS contains requirements for all modules named in the Phase 2 brief plus cross-cutting, notification, settings, and explicit exclusions.

**End of SRS v1.0.**


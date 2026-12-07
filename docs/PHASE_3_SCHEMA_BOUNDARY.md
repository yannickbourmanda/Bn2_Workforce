# BN2 Workforce — Phase 3 Schema Boundary

**Status:** Phase 3 entry-gate remediation deliverable; recommended boundary, pending approval (**DR-G03**)  
**Date:** 2026-12-06  
**Authority:** `docs/DOMAIN_MODEL.md`, `docs/ERD.md`, `docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md`, `docs/ROLE_PERMISSION_MATRIX.md`, `docs/DECISION_REGISTER.md`  
**Purpose:** Define exactly which database entities are implemented in Phase 3 and which are deferred to Phase 4, without redesigning the approved conceptual model or prematurely building future modules.  
**Milestone note (2026-12-06):** This boundary is an input to consolidated Milestone 3.1 (Database Architecture). Phase 3 now has three milestones: 3.1 database, 3.2 integrated backend/security/core HR, 3.3 quality and acceptance. The boundary itself is unchanged and remains pending **DR-G03**.

---

## 1. Boundary rule

Phase 3 implements:

- **A. Database infrastructure** — PostgreSQL configuration, conventions, migration framework, integrity testing.
- **B. Core platform entities** — organisation, identity, access, audit, settings, and the persistence required for scoped permissions and separation of duties.
- **C. Core HR entities** — people, employment, employment history, contracts, onboarding, offboarding, and recruitment foundations.

Phase 3 does **not** implement:

- **D. Future workforce-module entities** — attendance, leave, tasks and reports, documents and files, assets, notifications, analytics storage, and periodic access review.

This boundary follows Rule 8 of the Phase 3 brief ("no premature workforce-module implementation") while keeping the core HR lifecycle functional end to end. Every entity below traces to a Phase 2 domain-model section and a requirement family.

---

## 2. What must be approved before migrations

| Decision | Why it blocks the schema | Applies to |
|---|---|---|
| DR-G09 — Phase 2 sign-off | No implementation may begin without formal approval | All |
| DR-01 — eight-role catalogue | Role seed data and permission matrix | B |
| DR-02 — HR scope model | Role assignment scope evaluation | B |
| DR-03 — second approver | Approval persistence and SoD | B |
| DR-04 — compensation in release | Whether `CompensationRecord` is created | C |
| DR-06 — launch legal entity/country | Organisation/legal-entity seeds, calendars | B/C |
| DR-15 — Team Leader authority | Whether `Delegation` is required at launch | B |
| DR-18 — break-glass terms | `BreakGlassGrant` fields and expiry | B |
| DR-19 — contractor model | Employment type vs separate entity | C |
| DR-20 — concurrent employments | Employment uniqueness constraints | C |
| DR-23 — audit retention | `RetentionPolicy` seed and purge deferral | B |
| DR-24 — legal hold | `LegalHold` model and enforcement | B |
| DR-G04 — Team model gap | `Team`/`TeamMembership` are absent from the Phase 2 ERD | B |
| DR-G05 — identifier strategy | UUID vs bigint primary keys | A/B/C |
| DR-G06 — approval/delegation/break-glass persistence | Cross-cutting records absent from the ERD | B |

**Hard blockers for writing migrations:** DR-G04, DR-G05, DR-G06, DR-G09. The others may be resolved as conditional entity decisions if the corresponding table is deferred (for example, defer `CompensationRecord` if DR-04 is rejected).

---

## 3. Category A — Database infrastructure

No business tables. Phase 3 must establish:

| Item | Phase 3 requirement | Reference |
|---|---|---|
| Database engine | PostgreSQL (supported version confirmed in `DEVELOPMENT_ENVIRONMENT_ASSESSMENT.md`) | D-03; NFR |
| Database and roles | Separate application role, migration role where practical, test database; least privilege; no superuser in application settings | NFR-SEC |
| Encoding/time zone | UTF-8; `USE_TZ=True`; timestamps stored in UTC (`timestamptz`); display time zone resolved from location/user/organisation | GEN-004; D-12 |
| Identifier convention | Approved in DR-G05; default UUIDv4 for business entities | ERD §7.2 |
| Base columns | `id`, `created_at`, `updated_at`; actor fields where relevant; no mutable "created by name" duplication | Engineering standard |
| Migrations | Django migrations committed; forward-only in production; destructive operations require a documented plan | Roadmap Phase 4 |
| Constraints | Unique, check, foreign-key, and partial unique constraints enforced in PostgreSQL, not only in Python | Phase 3 brief |
| Archival | Status/archived flags and `PROTECT`/`RESTRICT` foreign keys; no destructive deletion of employment, approval, or audit history | GEN-006; D-11 |
| Audit append-only | No update/delete API for audit events; database permissions should prevent application-level mutation where feasible | AUD-001 |
| Extensions | Only those justified and approved. `pg_trgm` for directory search may be evaluated but is not required at launch. | Performance |
| Test database | Migrations applied from empty in CI; constraint tests executed against PostgreSQL, not SQLite | NFR-TEST |

**Deferred infrastructure:** connection pooling, read replicas, partitioning, hash-chained audit batches, and external secret stores. These are Phase 5/6 hardening unless a measured need appears.

---

## 4. Category B — Core platform entities (Phase 3)

These entities are required by organisation management, authentication, authorisation, audit, and the Phase 3 workflows.

| Entity | Domain model reference | Purpose | Requirement IDs | Phase |
|---|---|---|---|---|
| Organisation | `DOMAIN_MODEL.md` §3.1 | Single organisation root and defaults | ORG-001, ORG-009, GEN-004 | 3 |
| LegalEntity | §3.2 | Employing entity, country, currency, time zone | ORG-001, SET-001 | 3 |
| Department | §3.3 | Hierarchy, code, parent, manager, effective dates, status | ORG-002, ORG-007 | 3 |
| **Team** | **Gap — SRS §3 definition only** | Subset of a department led by a team leader; required for Team scope | TL role; `ROLE_PERMISSION_MATRIX.md` §1.2 | 3 (DR-G04) |
| **TeamMembership** | **Gap** | Effective-dated employment membership in a team | TL role; EMP scoping | 3 (DR-G04) |
| Location | §3.4 | Country, city, address, IANA time zone, calendar reference | ORG-003 | 3 |
| JobTitle | §3.5 | Reusable job-title catalogue | ORG-004 | 3 |
| Person | §3.6 | Identity independent of employment and account | EMP-001, EMP-017 | 3 |
| UserAccount | §3.10 | Authentication identity linked explicitly to Person/Employment | IAM-001, AUTH-001, AUTH-002 | 3 |
| Role | §3.11 | Eight-role catalogue (subject to DR-01) | IAM-002, IAM-004 | 3 |
| Permission | §3.12 | Versioned permission catalogue, including field-group codes and scope requirement | IAM-003, PERM-001 | 3 |
| RoleAssignment | §3.13 | User + role + scope + optional expiry + status | IAM-002, PERM-004, PERM-006 | 3 |
| Delegation | ERD §2 relationship catalogue | Date-bounded permission/scope delegation | Q-15, `ROLE_PERMISSION_MATRIX.md` §9 | 3 if DR-15 = delegation |
| **ApprovalRequest / ApprovalDecision** | **Gap — "module-specific with shared semantics"** | Dual-control record for compensation, privileged roles, offboarding archive, confidential grants | IAM-006, IAM-007; SOD-03, SOD-06, SOD-07 | 3 (DR-G06) |
| **BreakGlassGrant** | **Gap — workflow described, no entity** | Time-bound, reason-required, reviewed emergency access | IAM-012, AUTH-011 | 3 (DR-G06/DR-18) |
| Session | §4 supporting | Server-side session, expiry, revocation, minimal device metadata | AUTH-001 to AUTH-003, AUTH-010, AUTH-012 | 3 |
| AuditEvent | §3.20, §7 | Append-only business/security evidence | GEN-003, AUD-001 to AUD-008 | 3 |
| Setting | §4 supporting | Typed organisation configuration | SET-001, SET-005, SET-006 | 3 |
| IntegrationConfig | §4 supporting | Availability flags and secret **references**, never secret values | SET-006, IAM-010 | 3 |
| RetentionPolicy | §4 supporting | Configurable retention for audit and future records; purge job deferred | AUD-006, SET-003 | 3 (model only; purge Phase 5) |
| LegalHold | §4 supporting | Generic hold that blocks purge; no purge in Phase 3 | Q-24, SET-003 | 3 if DR-24 accepts modelling |

### 4.1 Notes on Category B

- **Team gap.** The Phase 2 ERD has no Team table although RoleAssignment permits a Team scope. Implementing Team scope without a Team entity would be unenforceable. DR-G04 must approve the addition before migrations.
- **Approval persistence gap.** Phase 3 mandatory separation of duties (compensation, privileged roles, offboarding archival) cannot be implemented with `AuditEvent` alone. A cross-cutting approval record is required. It must not bypass module state machines.
- **Break-glass gap.** IAM-012 requires expiry, review, and alerting. A persistence record is required; the alert adapter may remain a logged placeholder in development.
- **Secrets.** `IntegrationConfig` stores a reference to a secret, never the secret itself. No external integration is configured in Phase 3.
- **Sessions.** Django's session store may be database-backed; if so, it is infrastructure, not a duplicate of the `Session` record used for listing/revocation. The implementation document must state which store is authoritative.

---

## 5. Category C — Core HR entities (Phase 3)

| Entity | Domain model reference | Purpose | Requirement IDs | Phase |
|---|---|---|---|---|
| Employment | §3.7 | One engagement of a Person by a LegalEntity | EMP-001, EMP-003, EMP-004, EMP-014, EMP-017 | 3 |
| EmploymentAssignment | §3.8 | Effective-dated department, location, title, manager, work mode | EMP-005, EMP-013, ORG-005 | 3 |
| EmploymentStatusHistory | §3.9 | Validated status transitions with actor/reason/effective date | EMP-003, EMP-004 | 3 |
| Contract | §4 supporting | Contract metadata, dates, probation, status | EMP-006 | 3 |
| CompensationRecord | §4 supporting | Effective-dated compensation; highly confidential | EMP-007 | 3 **conditional on DR-04** |
| EmergencyContact | §4 supporting | Separate confidential field group | EMP-008 | 3 |
| IdentityDocument | §4 supporting | ID/passport metadata, masked/encrypted number, expiry | EMP-009 | 3 |
| WorkCalendar | §4 supporting | Versioned working days and holidays | ORG-006 | 3 |
| Holiday | §4 supporting | Non-working dates per calendar | ORG-006 | 3 |
| DepartmentLeadership | §4 supporting | Effective-dated department lead | ORG-002, ORG-005 | 3 |
| OnboardingTemplate | §4 supporting | Reusable checklist definition | ONB-002 | 3 |
| TemplateTask | §4 supporting | Template item, owner category, relative due date, dependencies | ONB-002, ONB-003 | 3 |
| OnboardingProcess | §5 workflow record | New-hire onboarding lifecycle | ONB-001, ONB-008, ONB-009, ONB-011 | 3 |
| ChecklistTask | §5 workflow record | Shared onboarding/offboarding task with process type | ONB-003 to ONB-006, OFF-002 to OFF-004 | 3 |
| OffboardingProcess | §5 workflow record | Departure, clearance, revocation, archive | OFF-001, OFF-005, OFF-007, OFF-009 | 3 |
| ProvisioningRequest | §4 supporting | Access provisioning intent and manual confirmation | IAM-008, IAM-010, IAM-011, ONB-007 | 3 |
| Requisition | §3.18 | Recruitment requisition | REC-001, REC-008 | 3 |
| Candidate | §3.19 | Candidate record, consent, current stage, retention metadata | REC-002, REC-003, REC-007, REC-008 | 3 |
| **CandidateStageEvent** | **Gap — history required by REC-003** | Immutable stage transitions with actor/reason | REC-003, REC-009 | 3 (documented extension) |
| Interview | §4 supporting | Interview scheduling and feedback | REC-004 | 3 |
| Offer | §4 supporting | Offer terms, approval, expiry, acceptance | REC-005, REC-006 | 3 |

### 5.1 Conditional and placeholder behaviour

- **Compensation (DR-04).** If compensation is deferred, `CompensationRecord` is not created in Phase 3. EMP-007 remains unimplemented and must be reported as such.
- **Onboarding required documents (ONB-005).** The Document module is deferred. Phase 3 `ChecklistTask` carries `requires_document` and a document-type code; the foreign key to `Document` is added in Phase 4. This is a planned additive change, not a hidden stub.
- **Equipment return (OFF-003).** The Asset module is deferred. Phase 3 `ChecklistTask` carries an equipment-return category and an external asset reference note; the foreign key to `AssetAssignment` is added in Phase 4.
- **Interviews/offers (REC-004/005, Should).** Included because they are part of the approved recruitment lifecycle and conversion path. If scope pressure requires, they may be deferred to Phase 4 with REC-006 conversion still working from a manually recorded accepted offer.
- **Candidate consent.** Stored as fields on `Candidate` (consent timestamp, version, source) rather than a separate table. Consent withdrawal is a future workflow; the retention decision (DR-32) governs purge.

---

## 6. Category D — Deferred workforce-module entities

These are explicitly **out of Phase 3**. Phase 4 implements them with additive migrations.

### 6.1 Phase 4 — Workforce modules

| Module | Deferred entities | Domain reference | Requirement family |
|---|---|---|---|
| Attendance | AttendanceRecord, AttendanceBreak, AttendanceCorrection, WorkSchedule | §4, §5 | ATT-001 to ATT-016 |
| Tasks and reports | Task, DailyReport, report feedback/attachments | §3.16, §5 | TASK-001 to TASK-013 |
| Leave | LeaveType, LeavePolicy, LeaveBalanceEntry, LeaveRequest, LeaveApproval, AdministrativeRequest | §3.17, §4, §5 | LEAVE-001 to LEAVE-014 |
| Documents | DocumentCategory, Document, DocumentVersion, FileObject, DocumentAccessGrant, DocumentAcknowledgement, SignatureRequest | §3.14, §4 | DOC-001 to DOC-015 |
| Assets | Asset, AssetAssignment, MaintenanceRecord | §3.15, §4 | AST-001 to AST-009 |
| Notifications | Notification, NotificationPreference | §4 supporting | NOTIF-001 to NOTIF-005 |

### 6.2 Phase 4 — Frontend and display

- No new database entities for analytics; aggregates are queries over Phase 3/4 tables.
- The audit read API uses `AuditEvent`; no new table.
- The frontend has no database schema of its own.

### 6.3 Phase 5 — Governance and hardening

| Entity/feature | Reason for deferral |
|---|---|
| AccessReview | Could-priority governance feature; depends on stable role assignments (IAM-013) |
| Retention/purge jobs | Require DR-23/DR-24 approval and dry-run evidence |
| Audit hash chaining/signed batches | Should-priority integrity enhancement; design after baseline audit volume is measured (AUD-008) |
| Notification delivery log | Depends on the notification service |

---

## 7. Cross-cutting additions requiring explicit approval

These are not in the Phase 2 ERD. They are listed separately so they are not mistaken for approved model content.

| Addition | Why required | Decision | Alternative if rejected |
|---|---|---|---|
| `Team`, `TeamMembership` | Team scope and Team Leader role are otherwise unenforceable | DR-G04 | Remove Team scope; restrict TL to self/department delegation only |
| `ApprovalRequest`, `ApprovalDecision` | Dual control for compensation, privileged roles, offboarding archive | DR-G06 | Add approval columns to each affected table (duplicative) |
| `BreakGlassGrant` | IAM-012 expiry, review, and revocation | DR-G06 / DR-18 | Do not offer break-glass at launch; privileged recovery via two administrators |
| `CandidateStageEvent` | REC-003 requires preserved stage history | DR-G03 | Reconstruct history from AuditEvent (weaker, harder to query) |

Approval of this document approves these additions as **model extensions**, not as changes to the approved conceptual model. `docs/ERD.md` should be updated in the same change record.

---

## 8. Migration order

Migrations must be dependency-ordered and applied from an empty database in CI.

| Order | Migration group | Depends on |
|---:|---|---|
| 1 | Infrastructure/base conventions (no tables or shared abstract base) | — |
| 2 | Organisation, LegalEntity, Location, Department, Team | Organisation |
| 3 | Person, JobTitle, WorkCalendar, Holiday | Organisation/entity |
| 4 | UserAccount, Role, Permission, RoleAssignment, Delegation, Session | Person/scope entities |
| 5 | ApprovalRequest, ApprovalDecision, BreakGlassGrant | UserAccount/scope entities |
| 6 | Employment, EmploymentAssignment, EmploymentStatusHistory | Person, LegalEntity, Department, Team, Location, JobTitle |
| 7 | Contract, CompensationRecord, EmergencyContact, IdentityDocument | Employment |
| 8 | DepartmentLeadership | Department, Employment |
| 9 | OnboardingTemplate, TemplateTask, OnboardingProcess, ChecklistTask | Employment, Department, Location |
| 10 | OffboardingProcess, ProvisioningRequest | Employment, Role, ChecklistTask |
| 11 | Requisition, Candidate, CandidateStageEvent, Interview, Offer | Department, Location, UserAccount |
| 12 | AuditEvent, Setting, IntegrationConfig, RetentionPolicy, LegalHold | Organisation/UserAccount |
| 13 | Indexes and constraints that require all tables | All above |

Rules:

- No migration may depend on data that does not exist in a fresh database.
- Seed data (roles, permissions, statuses) must be idempotent and versioned.
- No seed contains real employee data.
- `AuditEvent` must exist before Phase 3 services write audit records; group 12 may be split earlier if needed.

---

## 9. Integrity rules and constraints

### 9.1 Identity and employment

1. One Organisation in the initial release.
2. Every Employment belongs to exactly one Person and one LegalEntity.
3. `employee_number` is unique within the Organisation, immutable after assignment, and generated atomically (EMP-002).
4. At most one current EmploymentAssignment per Employment at any effective instant (partial unique index on open/current rows).
5. EmploymentAssignment date ranges must not overlap for the same Employment.
6. `effective_to` is null or greater than `effective_from`.
7. A manager cannot be the employee; reporting cycles are rejected by application validation and tested recursively (ORG-005).
8. Exactly one current EmploymentStatusHistory row; transitions follow the closed vocabulary (EMP-003/004).
9. Person may have multiple Employments (rehire/concurrent) subject to DR-20; at most one full-time employment at a time if approved.
10. Archived Employment remains readable; deletion is blocked.

### 9.2 Organisation

1. Department parent cannot be itself or create a cycle.
2. Department belongs to one LegalEntity; Location belongs to one LegalEntity and optionally a Department.
3. Team belongs to one Department; TeamMembership belongs to one Team and one Employment.
4. TeamMembership date ranges do not overlap for the same Employment/Team.
5. Archived departments/locations/teams cannot receive new assignments but remain referenced by history.
6. A Department has at most one current DepartmentLeadership.

### 9.3 Access control

1. `RoleAssignment` requires exactly one valid scope reference: Organisation, LegalEntity, Department, Team, or self (Employment). Enforce with a check constraint plus application validation.
2. A RoleAssignment cannot be self-approved if it is privileged (IAM-007).
3. Expired/revoked RoleAssignments grant no access on the next request (AUTH-012).
4. A user cannot grant themselves a role, permission, or scope (IAM-015).
5. Delegation cannot exceed the delegator's permissions or scope and must be date-bounded (matrix §9).
6. BreakGlassGrant requires a reason, start/end, approver (not the requester), and review status; expires automatically (IAM-012).
7. ApprovalDecision records are immutable; changing a decision creates a new record.
8. No self-approval: actor ≠ requester and actor ≠ subject where the rule applies (SOD-01).
9. Permission codes are unique and versioned; stale codes are rejected (PERM-008).

### 9.4 Onboarding, offboarding, recruitment

1. At most one active OnboardingProcess per Employment (ONB-001).
2. At most one active OffboardingProcess per Employment (OFF-001).
3. ChecklistTask dependencies are acyclic; mandatory incomplete tasks block activation/archive.
4. Offboarding archive requires access-revocation confirmation (OFF-005/007).
5. ChecklistTask completion requires the assigned owner or an authorised override; overrides are audited.
6. Candidate stage transitions follow the closed vocabulary and require a reason for rejection/withdrawal (REC-003).
7. Candidate data is visible only within the requisition scope (REC-008).
8. Candidate consent is recorded before processing where required (REC-002).
9. Conversion creates exactly one Employee and one OnboardingProcess, linked to the Candidate/Offer without duplicate records (REC-006).

### 9.5 Audit and retention

1. AuditEvent is append-only through the application; no update/delete endpoint exists (AUD-001).
2. AuditEvent does not cascade-delete with the referenced resource (domain §7).
3. AuditEvent references resources by type and ID, not by exclusive foreign keys.
4. No purge job runs in Phase 3.
5. LegalHold, if enabled, blocks any future purge.
6. Sensitive values (passwords, tokens, full ID numbers, document contents, compensation) never appear in audit payloads or logs (AUD-007).

### 9.6 Timestamps and time zones

1. All instants stored in UTC (`timestamptz`).
2. Effective dates are stored as dates (not timestamps) where the business meaning is a calendar date.
3. User/organisation time zone is an IANA identifier; display conversion happens at the API/UI boundary.
4. No naive datetime is persisted.

---

## 10. Index catalogue (candidate, to be verified by query review)

| Table | Index/constraint | Rationale | Source |
|---|---|---|---|
| Employment | `(organisation_id, employee_number)` unique | Identifier lookup and uniqueness | ERD §6 |
| Employment | `(person_id, status)` | Person employment history | ERD §6 |
| EmploymentAssignment | `(employment_id, effective_from, effective_to)` | Current and historical assignment | ERD §6 |
| EmploymentAssignment | Partial unique current row per employment | Invariant 4 | Domain §12 |
| RoleAssignment | `(user_account_id, role_id, scope_type, scope_id, status)` | Permission evaluation | ERD §6 |
| TeamMembership | `(team_id, employment_id, effective_to)` | Team scope queries | New |
| ApprovalRequest | `(status, approver_id, created_at)` | Pending approval queues | New |
| BreakGlassGrant | `(expires_at, status)` | Expiry job and review | New |
| Session | `(user_account_id, revoked_at, expires_at)` | Session listing/revocation | ERD §6 |
| AuditEvent | `(organisation_id, occurred_at)`, `(resource_type, resource_id)`, `(actor_id, occurred_at)` | Audit filters | ERD §6 |
| OnboardingProcess | `(employment_id, status)` | Active process lookup | New |
| OffboardingProcess | `(employment_id, status)` | Active process lookup | New |
| ChecklistTask | `(process_type, process_id, status, due_at)`, `(assignee_id, status)` | Work queues and overdue tasks | New |
| Requisition | `(department_id, status)`, `(legal_entity_id, status)` | Recruitment lists | New |
| Candidate | `(requisition_id, stage)`, `(retention_due_at)` | Pipeline and retention | ERD §6 |
| CandidateStageEvent | `(candidate_id, occurred_at)` | Stage history | New |
| IdentityDocument | `(person_id, expiry_date)` | Expiry alerts | New |
| RetentionPolicy | `(category)` unique | Configuration lookup | New |

Indexes are added only with a query justification. `pg_trgm`/full-text search for the employee directory should be evaluated in Phase 4 with measured data; it is not a Phase 3 assumption.

---

## 11. Sensitive-field storage requirements

| Field group | Storage requirement | Access requirement | Reference |
|---|---|---|---|
| National ID/passport number | Encrypted at rest; masked in API by default | HRM within scope; separate audited reveal | EMP-009; matrix §5.1 |
| Bank account/IBAN | Encrypted at rest; masked by default | HRM within scope; audited reveal | matrix §5.1 |
| Compensation | Restricted table; encrypted if feasible; never in general views | HRM scope, self, explicit executive grant; audited | EMP-007 |
| Emergency contact | Separate table/field group | Self, HRM; manager exceptional and audited | EMP-008 |
| Candidate data | Restricted table; consent/retention metadata | HRM + hiring manager for requisition | REC-002/008 |
| Authentication secrets | Hashed only; never stored or logged in plaintext | Never exposed | AUTH-005/013 |
| Audit payloads | Redacted change summary; no secrets/PII | Role/category scoped | AUD-002/007 |

Encryption/key-management mechanism is an implementation decision; it must not be invented as a compliance claim. If application-level encryption is used, key rotation and key loss must be documented before production.

---

## 12. Additive-change contract for Phase 4

Phase 4 may add to the Phase 3 schema without renaming or dropping Phase 3 columns:

| Phase 4 addition | Safe pattern |
|---|---|
| `ChecklistTask.document` FK | Nullable FK to `Document`; existing tasks remain valid |
| `ChecklistTask.asset_assignment` FK | Nullable FK to `AssetAssignment` |
| Attendance/leave/task/document/asset tables | New tables referencing Phase 3 `Employment`, `Department`, `UserAccount` |
| Document access grants | New tables; no change to core permission catalogue beyond new permission codes |
| Notification tables | New tables; audit/notification boundaries remain separate |
| Analytics | Queries/views; no mutation of core tables |

Prohibited without a formal migration plan:

- Renaming or dropping Phase 3 columns.
- Changing a status vocabulary in place.
- Making a nullable column non-null without a backfill.
- Adding a cascading delete to employment, approval, or audit records.
- Replacing UUID keys with sequential keys.
- Adding a second source of truth for role/permission checks.

---

## 13. Requirement traceability

| Requirement family | Phase 3 entities | Deferred entities |
|---|---|---|
| GEN-001 to GEN-012 | AuditEvent, Setting, all core entities | Analytics/export surfaces |
| ORG-001 to ORG-010 | Organisation, LegalEntity, Department, Team, Location, JobTitle, WorkCalendar, Holiday, DepartmentLeadership | — |
| AUTH-001 to AUTH-014 | UserAccount, Session, AuditEvent | MFA/SSO tables (not modelled) |
| IAM-001 to IAM-015 | Role, Permission, RoleAssignment, Delegation, ApprovalRequest/Decision, BreakGlassGrant, Session, AuditEvent | AccessReview |
| EMP-001 to EMP-018 | Person, Employment, EmploymentAssignment, EmploymentStatusHistory, Contract, CompensationRecord*, EmergencyContact, IdentityDocument | — |
| ONB-001 to ONB-011 | OnboardingTemplate, TemplateTask, OnboardingProcess, ChecklistTask, ProvisioningRequest | Document linkage (Phase 4) |
| OFF-001 to OFF-010 | OffboardingProcess, ChecklistTask, ProvisioningRequest, ApprovalRequest/Decision | Asset linkage (Phase 4) |
| REC-001 to REC-009 | Requisition, Candidate, CandidateStageEvent, Interview, Offer | Retention purge job (Phase 5) |
| AUD-001 to AUD-008 | AuditEvent, RetentionPolicy, LegalHold | Audit export UI, hash chaining |
| LEAVE, ATT, TASK, DOC, AST, NOTIF, ANA | — | All deferred to Phase 4/5 |

`*` `CompensationRecord` is conditional on DR-04.

---

## 14. Explicit exclusions from Phase 3

No table, column, or seed may be created for:

- Payroll, payslips, tax, payment execution (OUT-001).
- Biometric/time-clock hardware (OUT-002).
- Employee monitoring or location tracking (OUT-003).
- Performance review authoring/calibration (OUT-004).
- Expenses, learning, benefits (OUT-005/006/007).
- Multi-tenancy or tenant switching (OUT-008).
- Native mobile apps (OUT-009).
- Chat/social features (OUT-010).
- Legally binding e-signatures without a provider (OUT-011).
- External provisioning without authorisation (OUT-012).
- AI candidate scoring (OUT-013).
- Custom report builder (OUT-014).
- Background checks/medical screening (OUT-015).

If an implementation proposal requires any of these, it is out of scope and must return to the decision register.

---

## 15. Approval

This boundary is a recommendation, not an approval. It becomes effective when:

- [ ] DR-G03 is approved by the Engineering lead and Product owner.
- [ ] DR-G04, DR-G05, DR-G06 are approved or the affected entities are removed from Phase 3.
- [ ] Conditional decisions DR-04 and DR-24 are resolved.
- [ ] `docs/ERD.md` is updated to record the approved additions (Team, approval records, break-glass, candidate stage history).
- [ ] The approved boundary is referenced in `docs/DATABASE_DESIGN.md`.

**End of schema boundary.**

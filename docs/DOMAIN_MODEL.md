# BN2 Workforce — Domain Model

**Status:** Phase 2 deliverable  
**Purpose:** Define the business entities, responsibilities, relationships, lifecycles, and invariants before database design.  
**Constraint:** This is a conceptual model. It contains **no Django models, no migrations, and no implementation code**.

---

## 1. Modeling principles

1. **Person is not Employment.** A person can have multiple employments over time (rehire, change of entity). Employment is the relationship the product administers.
2. **Account is not Employment.** Authentication identity is separate from the HR record and can be disabled independently.
3. **Role is not Job Title.** Application roles grant access; job titles describe work. They must never be conflated.
4. **Effective dating over overwriting.** Department, manager, title, location, compensation, and policy changes preserve history.
5. **Workflow records are explicit.** Approvals, corrections, onboarding tasks, and provisioning requests are first-class records, not status strings on unrelated tables.
6. **Archive over delete.** Employment, approval, financial, and audit history is retained.
7. **Classification travels with data.** Every sensitive entity/field has a classification and an access rule.
8. **Audit is append-only.** Audit events are not editable business records.
9. **Configuration is data.** Leave rules, retention, numbering, calendars, and approval chains are configurable, not hardcoded.
10. **One organisation, prepared for entities.** The initial model supports one organisation with multiple legal entities and locations; it does not implement multi-tenancy.

---

## 2. Entity classification

| Class | Definition | Examples |
|---|---|---|
| Core entity | A primary business object with its own lifecycle | Organisation, LegalEntity, Department, Person, Employment, UserAccount, Role, Document, Asset, Task, LeaveRequest, Requisition |
| Supporting entity | Supports a core entity or a specific concern | Contract, CompensationRecord, EmergencyContact, IdentityDocument, WorkSchedule, Holiday, DepartmentLeadership, AssetAssignment |
| Value object | Immutable descriptive value without its own identity | Address, Money, DateRange, EmployeeNumber, TimeZoneId, Classification, PermissionScope |
| Workflow record | Represents a process or decision | OnboardingProcess, OffboardingProcess, AttendanceCorrection, LeaveApproval, ProvisioningRequest, DocumentAcknowledgement, SignatureRequest |
| Audit record | Immutable evidence of an action | AuditEvent, Session, Notification delivery log |

---

## 3. Core entities

### 3.1 Organisation

| Field | Detail |
|---|---|
| Responsibility | Root tenant and configuration scope for the product. |
| Key attributes | ID, name, slug, status, default time zone, default language, created/updated. |
| Relationships | 1—N LegalEntity, Department, Location, JobTitle, Role, DocumentCategory, Setting, RetentionPolicy. |
| Lifecycle | Active → suspended (administrative) → archived. |
| Owner | Super Administrator. |
| Invariants | Exactly one organisation in the initial release; every top-level entity belongs to it. |

### 3.2 LegalEntity

| Field | Detail |
|---|---|
| Responsibility | Represents an employing legal company within the organisation. |
| Key attributes | ID, organisation, name, registration identifier, country, status. |
| Relationships | 1—N Department, Location, Employment, LeavePolicy. |
| Lifecycle | Active → archived. |
| Owner | HRM/SA. |
| Invariants | An employment references exactly one legal entity; archived entities cannot receive new employments. |

### 3.3 Department

| Field | Detail |
|---|---|
| Responsibility | Organisational unit for reporting, work, and scoped permissions. |
| Key attributes | ID, organisation, legal entity, parent department, code, name, status, effective dates. |
| Relationships | Self-referencing hierarchy; 1—N EmploymentAssignment; 1—N DepartmentLeadership; 1—N Task. |
| Lifecycle | Draft → active → archived. |
| Owner | HRM/SA. |
| Invariants | No cycles; a department belongs to one legal entity; archived departments cannot receive new assignments. |

### 3.4 Location

| Field | Detail |
|---|---|
| Responsibility | Physical or remote work location with country, time zone, and calendar. |
| Key attributes | ID, organisation, legal entity, country code, city, address, IANA time zone, work calendar, status. |
| Relationships | 1—N EmploymentAssignment; 1—N WorkCalendar. |
| Lifecycle | Active → archived. |
| Owner | HRM/SA. |
| Invariants | Time zone is a valid IANA identifier; a location belongs to one legal entity. |

### 3.5 JobTitle

| Field | Detail |
|---|---|
| Responsibility | Reusable job/position catalogue. |
| Key attributes | ID, organisation, code, name, job family, status. |
| Relationships | 1—N EmploymentAssignment. |
| Lifecycle | Active → archived. |
| Owner | HRM. |
| Invariants | Renaming preserves historical assignments; archived titles cannot be newly assigned. |

### 3.6 Person

| Field | Detail |
|---|---|
| Responsibility | The human identity and personal data, independent of any one employment. |
| Key attributes | ID, organisation, legal name, preferred name, personal email, personal phone, address, date of birth, created/updated. |
| Relationships | 1—N Employment; 0..1 UserAccount; 1—N EmergencyContact; 1—N IdentityDocument. |
| Lifecycle | Created with first employment; retained across rehire; archived only under retention rules. |
| Owner | HRM (data subject for self-service fields). |
| Invariants | One canonical person per human; personal data is not duplicated across employments. |

### 3.7 Employment

| Field | Detail |
|---|---|
| Responsibility | The employment relationship between a person and a legal entity. |
| Key attributes | ID, person, employee number, legal entity, employment type, status, start date, end date, probation end, created/updated. |
| Relationships | 1—N EmploymentAssignment, EmploymentStatusHistory, Contract, CompensationRecord, OnboardingProcess, OffboardingProcess, AttendanceRecord, Task, DailyReport, LeaveRequest, AssetAssignment, DocumentAcknowledgement. |
| Lifecycle | Draft → onboarding → active → on leave → offboarding → archived; cancellation paths. |
| Owner | HRM. |
| Invariants | Employee number unique; exactly one current status; end date not before start date; archived employment is read-only except retention actions. |

### 3.8 EmploymentAssignment

| Field | Detail |
|---|---|
| Responsibility | Effective-dated assignment of department, location, job title, manager, and employment type. |
| Key attributes | ID, employment, department, location, job title, manager employment, effective from/to, change reason. |
| Relationships | N—1 Employment, Department, Location, JobTitle; self-reference to manager employment. |
| Lifecycle | Created on hire/change; closed on next change; never deleted. |
| Owner | HRM. |
| Invariants | No overlapping current assignments; no self-management; no reporting cycles; department/location/title must be active at the effective date. |

**Why a separate entity:** It preserves history without duplicating the employment and allows future-dated changes.

### 3.9 EmploymentStatusHistory

| Field | Detail |
|---|---|
| Responsibility | Records every status transition with effective date, reason, and actor. |
| Key attributes | ID, employment, from status, to status, effective date, reason, actor, created at. |
| Relationships | N—1 Employment. |
| Lifecycle | Append-only. |
| Owner | HRM/SYS. |
| Invariants | Transitions must be allowed by the status machine; the latest effective entry determines current status. |

### 3.10 UserAccount

| Field | Detail |
|---|---|
| Responsibility | Application login identity and authentication state. |
| Key attributes | ID, organisation, person (optional link), login email, status, password hash, MFA state, external subject reference, last login, created/updated. |
| Relationships | 1—N RoleAssignment, Session, Notification; N—1 Person (optional). |
| Lifecycle | Invited → active → suspended → deactivated → archived. |
| Owner | ITA/SA. |
| Invariants | Login email unique within the organisation; deactivated accounts cannot authenticate; account deletion does not delete employment. |

### 3.11 Role

| Field | Detail |
|---|---|
| Responsibility | Named bundle of permissions assigned with a scope. |
| Key attributes | ID, organisation, code, name, description, privileged flag, version, status. |
| Relationships | N—N Permission via RolePermission; 1—N RoleAssignment. |
| Lifecycle | Draft → active → deprecated → archived. |
| Owner | SA. |
| Invariants | Role codes unique; a role never implies all permissions; privileged roles require dual control for assignment. |

### 3.12 Permission

| Field | Detail |
|---|---|
| Responsibility | A single allowed action on a resource. |
| Key attributes | ID, code, resource, action, field group (if any), description, version. |
| Relationships | N—N Role. |
| Lifecycle | Versioned; deprecated permissions remain for historical audit but cannot be newly granted. |
| Owner | SA. |
| Invariants | Code is stable; removal is migration-safe; UI and API share the same code. |

### 3.13 RoleAssignment

| Field | Detail |
|---|---|
| Responsibility | Grants a role to a user with a scope and optional expiry. |
| Key attributes | ID, user account, role, scope type, scope reference, starts at, ends at, status, granted by, approved by. |
| Relationships | N—1 UserAccount, Role; scope reference to Organisation/LegalEntity/Department/Team or self. |
| Lifecycle | Requested → active → expired/revoked. |
| Owner | SA/ITA (within policy). |
| Invariants | Scope required; expiry enforced; no self-escalation; privileged assignments need a second approver. |

### 3.14 Document

| Field | Detail |
|---|---|
| Responsibility | A managed document with classification, metadata, versions, and access. |
| Key attributes | ID, organisation, title, category, classification, owner, related record, current version, status, retention until, legal hold. |
| Relationships | 1—N DocumentVersion, DocumentAccessGrant, DocumentAcknowledgement; N—1 DocumentCategory. |
| Lifecycle | Draft → available → superseded/archived → purged. |
| Owner | HRM/ITA/document owner. |
| Invariants | Classification mandatory; current version points to an available version; legal hold blocks purge. |

### 3.15 Asset

| Field | Detail |
|---|---|
| Responsibility | A tracked device, equipment item, or software licence. |
| Key attributes | ID, organisation, asset tag, type, manufacturer, model, serial number, purchase/warranty dates, status, location. |
| Relationships | 1—N AssetAssignment, MaintenanceRecord. |
| Lifecycle | Available → allocated → in maintenance → available; lost/retired/disposed. |
| Owner | ITA. |
| Invariants | One active assignment; serial number unique where applicable; retired assets cannot be allocated. |

### 3.16 Task

| Field | Detail |
|---|---|
| Responsibility | A unit of assigned work. |
| Key attributes | ID, organisation, title, description, creator, assignee employment, department, priority, due date, status, evidence, created/completed. |
| Relationships | 1—N TaskStatusHistory; N—1 Employment (assignee/creator); optional Document links. |
| Lifecycle | Todo → in progress → blocked → done; cancellation. |
| Owner | DM/TL (creator), EMP/INT (assignee). |
| Invariants | Assignee active; due date valid; status transitions controlled; completion evidence if required. |

### 3.17 LeaveRequest

| Field | Detail |
|---|---|
| Responsibility | A request for leave or absence. |
| Key attributes | ID, employment, leave type, start/end, half-day, reason, status, submitted/decided. |
| Relationships | N—1 Employment, LeaveType; 1—N LeaveApproval; 1—N LeaveBalanceEntry (usage). |
| Lifecycle | Draft → pending → approved/rejected/cancelled; cancellation of approved. |
| Owner | EMP/INT (requester), DM/TL/HRM (approver). |
| Invariants | No overlap with approved leave of the same type where prohibited; no self-approval; balance cannot go negative unless policy allows. |

### 3.18 Requisition

| Field | Detail |
|---|---|
| Responsibility | An approved request to hire. |
| Key attributes | ID, organisation, department, location, title, employment type, headcount, status, hiring manager. |
| Relationships | 1—N Candidate. |
| Lifecycle | Draft → open → on hold → closed. |
| Owner | HRM/DM. |
| Invariants | Closed requisitions cannot accept new candidates; headcount is bounded. |

### 3.19 Candidate

| Field | Detail |
|---|---|
| Responsibility | A person applying for a requisition. |
| Key attributes | ID, organisation, requisition, name, contact, source, CV document, consent, stage, retention until, anonymised at. |
| Relationships | N—1 Requisition; 1—N Interview, Offer; optional Document. |
| Lifecycle | Applied → screening → interview → offer → hired/rejected/withdrawn. |
| Owner | HRM/hiring manager. |
| Invariants | Highly confidential; consent recorded; stage transitions controlled; retention enforced. |

### 3.20 AuditEvent

| Field | Detail |
|---|---|
| Responsibility | Immutable evidence of a security- or business-relevant action. |
| Key attributes | ID, organisation, occurred at UTC, actor type/ID, action, resource type/ID, outcome, request ID, redacted change summary, source metadata hash. |
| Relationships | References any resource by type/ID; no cascading delete. |
| Lifecycle | Append-only; retention purge only. |
| Owner | SYS/SA. |
| Invariants | Cannot be edited/deleted via app; no secrets or document contents; required fields present. |

---

## 4. Supporting entities

| Entity | Responsibility | Key relationships | Notes |
|---|---|---|---|
| Contract | Employment contract metadata | N—1 Employment; optional Document | Dates, type, probation; no jurisdiction template assumed. |
| CompensationRecord | Effective-dated compensation | N—1 Employment; approved by | Highly confidential; never in general views. |
| EmergencyContact | Emergency contact details | N—1 Person | Separate field group; exceptional manager access audited. |
| IdentityDocument | ID/passport metadata | N—1 Person; optional Document | Number encrypted/masked; expiry/verification. |
| WorkSchedule | Expected days/hours/time zone | N—1 Organisation; 1—N Employment or group | Effective-dated; grace periods configurable. |
| WorkCalendar | Working days and holidays | N—1 Organisation, Location; 1—N Holiday | Versioned; country/location-specific. |
| Holiday | A non-working date | N—1 WorkCalendar | Date, name, type. |
| DepartmentLeadership | Effective-dated department lead | N—1 Department, Employment | Preserves leadership history without a circular current field. |
| DocumentCategory | Document defaults | N—1 Organisation; 1—N Document | Default classification/retention/required metadata. |
| DocumentVersion | Immutable file version | N—1 Document, FileObject | Version number, checksum, uploader. |
| FileObject | Stored file metadata | 1—N DocumentVersion | Private storage key, MIME, size, scan status. |
| DocumentAccessGrant | Explicit access | N—1 Document, grantee | Time-bound; reason; approver for highly confidential. |
| DocumentAcknowledgement | Required acknowledgement | N—1 DocumentVersion, Employment | Due date, acknowledged at, status. |
| SignatureRequest | E-signature request | N—1 DocumentVersion | Only with an authorised provider; otherwise unavailable. |
| AssetAssignment | Allocation history | N—1 Asset, Employment | Condition out/in; returned date. |
| MaintenanceRecord | Asset maintenance | N—1 Asset | Provider, dates, outcome, cost if permitted. |
| Interview | Candidate interview | N—1 Candidate, UserAccount (interviewer) | Feedback; no automated decision. |
| Offer | Candidate offer | N—1 Candidate | Terms, approval, expiry, acceptance. |
| LeaveType | Configurable leave category | N—1 Organisation/LegalEntity; 1—N LeavePolicy, LeaveRequest | Paid/unpaid, balance, documents, approval. |
| LeavePolicy | Rules per entity/type | N—1 LeaveType, LegalEntity | Accrual, entitlement, carryover, expiry, eligibility. |
| LeaveBalanceEntry | Auditable balance ledger | N—1 Employment, LeaveType | Entitlement, accrual, usage, adjustment, carryover, expiry. |
| LeaveApproval | Approval step | N—1 LeaveRequest, UserAccount | Decision, reason, delegation. |
| AdministrativeRequest | Non-leave admin request | N—1 Employment; optional Document | Category, routing, status. |
| OnboardingTemplate | Reusable checklist definition | 1—N TemplateTask | By employment type/location/department. |
| TemplateTask | Checklist definition item | N—1 OnboardingTemplate | Owner category, relative due date, required, dependencies. |
| ProvisioningRequest | Access provisioning intent | N—1 Employment, Role | Status, approver, execution, external reference. |
| Notification | In-app notification | N—1 UserAccount | Read state; no sensitive content. |
| NotificationPreference | Per-category preferences | N—1 UserAccount | Mandatory security notices not disableable. |
| Session | Authenticated session | N—1 UserAccount | Created, last seen, expires, revoked; device metadata. |
| Setting | Configurable organisation setting | N—1 Organisation | Typed value; classification; audited. |
| RetentionPolicy | Retention rule | N—1 Organisation | Category, period, purge approval, legal hold interaction. |
| LegalHold | Hold on records | References resource | Blocks purge; reason; released at. |
| IntegrationConfig | Integration availability | N—1 Organisation | Provider, enabled, secret reference (not secret value). |
| AccessReview | Periodic attestation campaign | N—1 Organisation | Assignments, reviewers, decisions. |

---

## 5. Workflow records

Workflow records are explicit because they carry state, approvers, timestamps, and audit evidence:

| Workflow record | Represents | Terminal states |
|---|---|---|
| OnboardingProcess | A new hire's onboarding | Completed, cancelled |
| OffboardingProcess | A departure and clearance | Archived, cancelled |
| ChecklistTask | A task within onboarding/offboarding | Done, waived, cancelled |
| AttendanceCorrection | A requested attendance fix | Applied, rejected, withdrawn |
| LeaveRequest | A leave request | Approved, rejected, cancelled |
| LeaveApproval | A decision step | Approved, rejected |
| ProvisioningRequest | Access request/execution | Provisioned, rejected, failed, manual-complete |
| DocumentAcknowledgement | Required reading | Acknowledged, overdue, waived |
| SignatureRequest | E-signature | Completed, declined, expired, unavailable |
| AccessReview | Periodic access attestation | Completed |

---

## 6. Value objects

| Value object | Fields | Rules |
|---|---|---|
| Address | Line 1, line 2, city, region, postal code, country | Country ISO code; no free-text country. |
| Money | Amount (decimal), currency (ISO 4217) | Never float; currency required. |
| DateRange | Start date, end date | End ≥ start; inclusive/exclusive documented per use. |
| EmployeeNumber | Formatted string | Unique, immutable, configurable format. |
| TimeZoneId | IANA identifier | Validated; no abbreviations like CET as storage. |
| EmailAddress | Normalised address | Validated; uniqueness where required. |
| PhoneNumber | E.164 or documented format | Country-aware where possible. |
| Classification | Public, Internal, Confidential, Highly Confidential | Ordered; can be raised, not silently lowered. |
| PermissionScope | Type + reference | Must resolve to a real scope. |
| WorkMode | Office, remote, hybrid, field, flexible | Controlled vocabulary. |
| ApprovalDecision | Approved, rejected, abstained | Immutable once recorded. |
| ChangeSummary | Redacted before/after | No secrets, tokens, or full document contents. |
| FileChecksum | Hash + algorithm | Used for integrity/deduplication. |

---

## 7. Audit and security records

| Record | Purpose | Retention/access |
|---|---|---|
| AuditEvent | Business/security evidence | Append-only; restricted by category; retention configurable. |
| Session | Authentication state | Revocable; metadata minimised; retention short. |
| Notification delivery log | Delivery/retry evidence | Operational retention; no sensitive content. |
| Access grant | Document access evidence | Retained with document/audit policy. |
| Login event | Part of AuditEvent | Security retention. |
| Export event | Part of AuditEvent | Security/compliance retention. |

Audit events reference resources by type and ID; they do not cascade-delete with the resource.

---

## 8. Relationship overview

```text
Organisation
├── LegalEntity 1—N Department, Location, Employment, LeavePolicy
├── Department (self-hierarchy) 1—N EmploymentAssignment, DepartmentLeadership
├── Location 1—N EmploymentAssignment, WorkCalendar
├── JobTitle 1—N EmploymentAssignment
├── Role 1—N RoleAssignment
├── DocumentCategory 1—N Document
├── RetentionPolicy, Setting, IntegrationConfig
└── AuditEvent

Person 1—N Employment
Person 1—0..1 UserAccount
Person 1—N EmergencyContact, IdentityDocument

Employment 1—N EmploymentAssignment, StatusHistory, Contract, CompensationRecord
Employment 1—N OnboardingProcess, OffboardingProcess
Employment 1—N AttendanceRecord, Task, DailyReport, LeaveRequest
Employment 1—N AssetAssignment, DocumentAcknowledgement

UserAccount 1—N RoleAssignment, Session, Notification
Role N—N Permission

Document 1—N DocumentVersion, AccessGrant, Acknowledgement
Asset 1—N AssetAssignment, MaintenanceRecord
Requisition 1—N Candidate 1—N Interview, Offer
LeaveType 1—N LeavePolicy, LeaveRequest, BalanceEntry
AttendanceRecord 1—N BreakRecord, Correction
Task 1—N TaskStatusHistory
```

The full ERD is in `docs/ERD.md`.

---

## 9. State vocabularies

### 9.1 Employment status

`draft`, `onboarding`, `active`, `on_leave`, `offboarding`, `archived`, `cancelled`.

### 9.2 Onboarding status

`not_started`, `in_progress`, `blocked`, `ready_for_activation`, `completed`, `cancelled`.

### 9.3 Offboarding status

`requested`, `approved`, `in_clearance`, `revocation_pending`, `revoked`, `archived`, `cancelled`.

### 9.4 Attendance status

`not_checked_in`, `working`, `on_break`, `checked_out`, `incomplete`, `flagged`, `corrected`, `excused`.

### 9.5 Task status

`todo`, `in_progress`, `blocked`, `done`, `cancelled`.

### 9.6 Daily report status

`draft`, `submitted`, `reviewed`, `follow_up`.

### 9.7 Leave status

`draft`, `pending`, `approved`, `rejected`, `cancelled`, `cancellation_requested`.

### 9.8 Document status

`draft`, `available`, `superseded`, `archived`, `legal_hold`, `purged`.

### 9.9 Asset status

`available`, `allocated`, `in_maintenance`, `lost`, `retired`, `disposed`.

### 9.10 Candidate stage

`applied`, `screening`, `interview`, `offer`, `hired`, `rejected`, `withdrawn`.

### 9.11 User account status

`invited`, `active`, `suspended`, `deactivated`, `archived`.

### 9.12 Vocabulary governance

- Vocabularies are closed lists shared by API, UI, and reports.
- Adding a value is a migration/config change, not free text.
- Deprecated values remain readable for history.
- Status transitions are validated by a state machine.

---

## 10. Sensitive data classification

| Data group | Classification | Default access |
|---|---|---|
| Legal name, work email, work phone, job title, department, manager | Internal | Directory within scope |
| Personal email, personal phone, home address | Confidential | Self and HRM |
| Date of birth | Confidential | Self masked, HRM |
| National ID/passport | Highly Confidential | HRM; self masked; reveal audited |
| Bank/IBAN | Highly Confidential | HRM; self masked; reveal audited |
| Compensation | Highly Confidential | HRM; self; explicit executive aggregate only |
| Emergency contact | Confidential | Self and HRM; manager exceptional and audited |
| Contract metadata | Confidential | HRM; self |
| Performance reviews | Confidential | HRM/manager/self per release policy (module deferred) |
| Attendance | Confidential | Self, manager scope, HRM |
| Leave and absence | Confidential | Self, approver, HRM; medical detail highly confidential |
| Documents | Classification per document | Role + scope + classification + grant |
| Assets | Internal/Confidential | IT, HR, assignee |
| Candidate data | Highly Confidential | HRM and hiring manager for the requisition |
| Audit/security metadata | Confidential/Highly Confidential | SA/ITA/HRM by category |
| Authentication secrets | Highly Confidential | Never exposed; hashed/tokenised |

**Rule:** Classification is a property of the data, not of the screen. Moving a field to a new screen does not change its access rules.

---

## 11. Ownership and lifecycle

| Entity | Business owner | Technical owner | Archive trigger |
|---|---|---|---|
| Organisation | Product owner/SA | SA | Never in normal operation |
| LegalEntity | HRM/Executive | SA | Entity closure |
| Department | HRM | SA | Restructure |
| Location | HRM | SA | Office closure |
| Person | HRM | HRM | Retention expiry |
| Employment | HRM | HRM | Offboarding complete |
| UserAccount | ITA | ITA | Offboarding/security |
| Role/Permission | SA | SA | Deprecation |
| Document | HRM/owner | HRM/ITA | Retention/closure |
| Asset | ITA | ITA | Disposal |
| Task | DM/TL | DM/TL | Completion/cancellation |
| LeaveRequest | Employee/HRM | HRM | Closure |
| Requisition/Candidate | HRM | HRM | Hire/closure/retention |
| AuditEvent | SA | SA | Retention purge only |

---

## 12. Business invariants

1. One organisation in the initial release.
2. Every employment belongs to exactly one legal entity and one person.
3. Employee number is unique and immutable.
4. Exactly one current employment assignment per employment at any effective instant.
5. No reporting cycles or self-management.
6. Exactly one current employment status; transitions are validated.
7. One open attendance record per employee.
8. One daily report per employee per day.
9. One active asset assignment per asset.
10. No leave overlap where prohibited by policy.
11. No balance change without a ledger entry.
12. No self-approval.
13. No offboarding archive without access-revocation confirmation.
14. No onboarding activation with incomplete mandatory tasks unless an audited override exists.
15. No document access without role/scope/classification/grant.
16. No destructive deletion of employment, approval, financial, or audit history.
17. No external integration success without a configured integration.
18. No sensitive field delivered to an unauthorized principal, even if the record is visible.
19. No attendance-derived productivity score.
20. Every material state transition is attributable and audited.

---

## 13. Multi-entity and future multi-tenancy stance

### 13.1 Initial model

- One organisation.
- One or more legal entities.
- Multiple departments and locations.
- International employees supported through location, time zone, calendar, currency, and locale.
- Remote workers represented by a location or remote designation, not a separate employments type.

### 13.2 Why not multi-tenancy now

- No confirmed requirement for multiple independent organisations.
- Multi-tenancy adds isolation, billing, configuration, and security complexity.
- The initial scale (~100 users) does not justify it.

### 13.3 Future-proofing without overbuilding

- Every top-level entity carries an `organisation` reference.
- Queries are always organisation-scoped.
- Unique constraints include the organisation where relevant.
- No cross-organisation identifiers are exposed.
- A future tenant isolation layer can be added without renaming core entities.

**Do not** implement tenant switching, per-tenant branding, or cross-tenant administration in the initial release.

---

## 14. Deliberately excluded from the domain model

- Payroll, tax, and payment execution.
- Performance review authoring and calibration.
- Learning, benefits, expenses.
- Biometric/time-clock hardware.
- Employee monitoring and location tracking.
- Chat/social features.
- Legally binding e-signature without a provider.
- AI candidate scoring.
- Custom report builder.
- Multi-tenancy.

These are recorded as `Won't` in the SRS and should not appear as hidden entities in Phase 3.

---

## 15. Open modeling questions

These must be resolved before or during Phase 3 database design:

1. Should contractors be modelled as Employment with a contractor type, or as a separate engagement entity?
2. Is one Person allowed to have concurrent employments in different legal entities? (Proposed: yes, but not concurrent full-time without approval.)
3. Should compensation be modelled as a single effective-dated record or a component model (base, bonus, allowance)? (Proposed: start with base + optional components.)
4. Are work schedules assigned per employment, per team, or both?
5. Is approval a generic workflow entity or module-specific records? (Proposed: module-specific records with shared approval semantics.)
6. Should documents relate to a Person, an Employment, or both? (Proposed: polymorphic related record with explicit type.)
7. How long are candidate records retained, and when is anonymisation triggered?
8. Is a separate Finance role/entity needed for compensation approval?
9. Should performance data be excluded entirely until a module is designed?
10. Is legal hold required at launch, or can it be a later control?
11. Should audit hash chaining be implemented at launch?
12. Are there works-council or employee-representation requirements affecting monitoring, attendance, or document access?

Until resolved, the proposed defaults in this document apply.

> **Tracking note (added 2026-12-06):** these questions are tracked with recommended resolutions and approval owners in `docs/DECISION_REGISTER.md`: Q1 → DR-19; Q2 → DR-20; Q3 → DR-04; Q4 → DR-G04 context; Q5 → DR-G06; Q6 → DR-12; Q7 → DR-32; Q8 → DR-01; Q9 → DR-05; Q10 → DR-24; Q11 → DR-23; Q12 → DR-21. They remain unresolved until the corresponding DR is approved.

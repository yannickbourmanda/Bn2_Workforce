# BN2 Workforce — Preliminary Entity Relationship Diagram

**Status:** Phase 2 deliverable / conceptual ERD  
**Scope:** Logical entities and relationships, not a physical database schema.  
**Constraint:** No Django models, migrations, SQL, or database code are defined here.

---

## 1. Reading the ERD

- `||--o{` means one-to-zero-or-many.
- `||--|{` means one-to-one-or-many.
- `}o--o|` means zero-or-one to zero-or-one.
- `PK` = primary key candidate; `FK` = foreign key; `UK` = uniqueness candidate.
- IDs are shown as UUIDs for modelling clarity; the final key strategy is a Phase 3 decision.
- Soft-delete/archive flags are omitted from most diagrams to reduce noise; they are described in the entity notes.
- Audit events reference resources by type/ID and do not cascade-delete.

---

## 2. ERD A — Organisation, people, employment, and access

```mermaid
erDiagram
    ORGANISATION ||--o{ LEGAL_ENTITY : contains
    ORGANISATION ||--o{ DEPARTMENT : owns
    ORGANISATION ||--o{ LOCATION : operates
    ORGANISATION ||--o{ JOB_TITLE : defines
    ORGANISATION ||--o{ ROLE : defines
    ORGANISATION ||--o{ DOCUMENT_CATEGORY : configures
    ORGANISATION ||--o{ SETTING : configures
    ORGANISATION ||--o{ RETENTION_POLICY : configures

    LEGAL_ENTITY ||--o{ DEPARTMENT : employs_in
    LEGAL_ENTITY ||--o{ LOCATION : operates
    LEGAL_ENTITY ||--o{ EMPLOYMENT : employs
    LEGAL_ENTITY ||--o{ LEAVE_POLICY : governs

    DEPARTMENT ||--o{ DEPARTMENT : parent_of
    DEPARTMENT ||--o{ EMPLOYMENT_ASSIGNMENT : assigns
    DEPARTMENT ||--o{ DEPARTMENT_LEADERSHIP : led_by

    LOCATION ||--o{ EMPLOYMENT_ASSIGNMENT : based_at
    LOCATION ||--o{ WORK_CALENDAR : uses

    JOB_TITLE ||--o{ EMPLOYMENT_ASSIGNMENT : titles

    PERSON ||--o{ EMPLOYMENT : has
    PERSON ||--o| USER_ACCOUNT : owns
    PERSON ||--o{ EMERGENCY_CONTACT : has
    PERSON ||--o{ IDENTITY_DOCUMENT : holds

    EMPLOYMENT ||--o{ EMPLOYMENT_ASSIGNMENT : assigned_as
    EMPLOYMENT ||--o{ EMPLOYMENT_STATUS_HISTORY : transitions
    EMPLOYMENT ||--o{ CONTRACT : governed_by
    EMPLOYMENT ||--o{ COMPENSATION_RECORD : compensated_by
    EMPLOYMENT ||--o{ ONBOARDING_PROCESS : onboards
    EMPLOYMENT ||--o{ OFFBOARDING_PROCESS : offboards

    EMPLOYMENT_ASSIGNMENT }o--|| EMPLOYMENT : manager
    EMPLOYMENT_ASSIGNMENT }o--|| DEPARTMENT : in
    EMPLOYMENT_ASSIGNMENT }o--|| LOCATION : at
    EMPLOYMENT_ASSIGNMENT }o--|| JOB_TITLE : as

    USER_ACCOUNT ||--o{ ROLE_ASSIGNMENT : receives
    ROLE ||--o{ ROLE_ASSIGNMENT : granted_as
    ROLE ||--o{ ROLE_PERMISSION : includes
    PERMISSION ||--o{ ROLE_PERMISSION : granted_by
    USER_ACCOUNT ||--o{ SESSION : authenticates
    USER_ACCOUNT ||--o{ DELEGATION : delegates
    USER_ACCOUNT ||--o{ NOTIFICATION : receives
    USER_ACCOUNT ||--o{ NOTIFICATION_PREFERENCE : configures

    WORK_CALENDAR ||--o{ HOLIDAY : contains
    WORK_CALENDAR ||--o{ WORK_SCHEDULE : patterns

    ORGANISATION {
        uuid id PK
        string name
        string slug UK
        string default_timezone
        string default_language
        string status
        datetime created_at
    }
    LEGAL_ENTITY {
        uuid id PK
        uuid organisation_id FK
        string name
        string registration_id
        string country_code
        string status
    }
    DEPARTMENT {
        uuid id PK
        uuid organisation_id FK
        uuid legal_entity_id FK
        uuid parent_id FK
        string code UK
        string name
        date effective_from
        date effective_to
        string status
    }
    LOCATION {
        uuid id PK
        uuid organisation_id FK
        uuid legal_entity_id FK
        string country_code
        string city
        string timezone
        uuid work_calendar_id FK
        string status
    }
    JOB_TITLE {
        uuid id PK
        uuid organisation_id FK
        string code UK
        string name
        string family
        string status
    }
    PERSON {
        uuid id PK
        uuid organisation_id FK
        string legal_name
        string preferred_name
        string personal_email
        string personal_phone
        string address_json
        date date_of_birth
        datetime created_at
    }
    EMPLOYMENT {
        uuid id PK
        uuid person_id FK
        uuid legal_entity_id FK
        string employee_number UK
        string employment_type
        string status
        date start_date
        date end_date
        date probation_end
        datetime created_at
    }
    EMPLOYMENT_ASSIGNMENT {
        uuid id PK
        uuid employment_id FK
        uuid department_id FK
        uuid location_id FK
        uuid job_title_id FK
        uuid manager_employment_id FK
        date effective_from
        date effective_to
        string change_reason
    }
    EMPLOYMENT_STATUS_HISTORY {
        uuid id PK
        uuid employment_id FK
        string from_status
        string to_status
        date effective_date
        string reason
        uuid actor_user_id FK
        datetime created_at
    }
    USER_ACCOUNT {
        uuid id PK
        uuid organisation_id FK
        uuid person_id FK
        string login_email UK
        string status
        string password_hash
        string mfa_state
        string external_subject
        datetime last_login_at
    }
    ROLE {
        uuid id PK
        uuid organisation_id FK
        string code UK
        string name
        boolean is_privileged
        int version
        string status
    }
    PERMISSION {
        uuid id PK
        string code UK
        string resource
        string action
        string field_group
        int version
    }
    ROLE_PERMISSION {
        uuid role_id FK
        uuid permission_id FK
    }
    ROLE_ASSIGNMENT {
        uuid id PK
        uuid user_account_id FK
        uuid role_id FK
        string scope_type
        uuid scope_id
        datetime starts_at
        datetime ends_at
        string status
        uuid granted_by FK
        uuid approved_by FK
    }
    DELEGATION {
        uuid id PK
        uuid delegator_user_id FK
        uuid delegate_user_id FK
        string permission_codes_json
        string scope_type
        uuid scope_id
        datetime starts_at
        datetime ends_at
        string reason
        string status
    }
    CONTRACT {
        uuid id PK
        uuid employment_id FK
        string contract_type
        date start_date
        date end_date
        date probation_end
        string status
        uuid document_id FK
    }
    COMPENSATION_RECORD {
        uuid id PK
        uuid employment_id FK
        decimal amount
        string currency
        string frequency
        date effective_from
        date effective_to
        string change_reason
        uuid approved_by FK
    }
    EMERGENCY_CONTACT {
        uuid id PK
        uuid person_id FK
        string name
        string relationship
        string phone
        string email
        int priority
    }
    IDENTITY_DOCUMENT {
        uuid id PK
        uuid person_id FK
        string document_type
        string issuer
        string number_encrypted
        date expiry_date
        string verification_status
        uuid file_document_id FK
    }
    DEPARTMENT_LEADERSHIP {
        uuid id PK
        uuid department_id FK
        uuid employment_id FK
        string leadership_role
        date effective_from
        date effective_to
    }
    WORK_CALENDAR {
        uuid id PK
        uuid organisation_id FK
        string name
        string country_code
        string timezone
        int version
        string status
    }
    HOLIDAY {
        uuid id PK
        uuid work_calendar_id FK
        date holiday_date
        string name
        string holiday_type
    }
    WORK_SCHEDULE {
        uuid id PK
        uuid organisation_id FK
        string name
        string timezone
        string weekly_pattern_json
        decimal expected_hours
        int grace_minutes
        date effective_from
        date effective_to
    }
    SETTING {
        uuid id PK
        uuid organisation_id FK
        string key UK
        string value_json
        string classification
        uuid updated_by FK
    }
    RETENTION_POLICY {
        uuid id PK
        uuid organisation_id FK
        string category
        int retention_months
        boolean purge_requires_approval
        string status
    }
    DOCUMENT_CATEGORY {
        uuid id PK
        uuid organisation_id FK
        string name
        string default_classification
        uuid retention_policy_id FK
        string required_metadata_json
    }
    NOTIFICATION {
        uuid id PK
        uuid user_account_id FK
        string category
        string title
        string body_ref
        datetime read_at
        datetime created_at
    }
    NOTIFICATION_PREFERENCE {
        uuid id PK
        uuid user_account_id FK
        string category
        boolean in_app
        boolean email
    }
    SESSION {
        uuid id PK
        uuid user_account_id FK
        datetime created_at
        datetime last_seen_at
        datetime expires_at
        datetime revoked_at
        string device_metadata
    }
```

### 2.1 ERD A relationship catalogue

| Parent | Relationship | Child | Cardinality | Notes |
|---|---|---|---|---|
| Organisation | contains | LegalEntity | 1:N | At least one entity at launch. |
| Organisation | owns | Department | 1:N | Department also references legal entity. |
| Organisation | operates | Location | 1:N | Location has time zone and calendar. |
| Organisation | defines | Role | 1:N | Role catalogue is organisation-level. |
| LegalEntity | employs | Employment | 1:N | Employment must reference one entity. |
| Department | parent_of | Department | 1:N | Self-referencing hierarchy; no cycles. |
| Department | assigns | EmploymentAssignment | 1:N | Effective-dated. |
| Department | led_by | DepartmentLeadership | 1:N | History preserved. |
| Location | based_at | EmploymentAssignment | 1:N | Employee work location. |
| Location | uses | WorkCalendar | N:1 | Calendar by country/location. |
| Person | has | Employment | 1:N | Rehire supported. |
| Person | owns | UserAccount | 1:0..1 | Account is optional. |
| Person | has | EmergencyContact | 1:N | Separate field group. |
| Person | holds | IdentityDocument | 1:N | Highly confidential. |
| Employment | assigned_as | EmploymentAssignment | 1:N | One current assignment. |
| Employment | transitions | EmploymentStatusHistory | 1:N | Append-only. |
| Employment | governed_by | Contract | 1:N | Contract metadata. |
| Employment | compensated_by | CompensationRecord | 1:N | Highly confidential. |
| EmploymentAssignment | manager | Employment | N:1 | Manager is another employment. |
| UserAccount | receives | RoleAssignment | 1:N | Scoped role grants. |
| Role | includes | RolePermission | 1:N | Permission bundle. |
| UserAccount | authenticates | Session | 1:N | Revocable. |
| UserAccount | delegates | Delegation | 1:N | Date-bounded. |
| WorkCalendar | contains | Holiday | 1:N | Versioned calendar. |

### 2.2 Key constraints (logical)

- `DEPARTMENT.code` unique within organisation.
- `EMPLOYMENT.employee_number` unique within organisation.
- `USER_ACCOUNT.login_email` unique within organisation.
- `ROLE.code` unique within organisation.
- `PERMISSION.code` globally unique.
- One current `EMPLOYMENT_ASSIGNMENT` per employment at an effective instant.
- No assignment where `manager_employment_id = employment_id`.
- `ROLE_ASSIGNMENT.scope_type` must match a resolvable scope.
- `ROLE_ASSIGNMENT.ends_at` must be after `starts_at`.
- `DELEGATION.delegate_user_id != delegator_user_id`.

---

## 3. ERD B — Onboarding, offboarding, attendance, tasks, and leave

```mermaid
erDiagram
    EMPLOYMENT ||--o{ ONBOARDING_PROCESS : has
    ONBOARDING_TEMPLATE ||--o{ ONBOARDING_PROCESS : instantiates
    ONBOARDING_TEMPLATE ||--o{ TEMPLATE_TASK : defines
    ONBOARDING_PROCESS ||--o{ CHECKLIST_TASK : contains
    TEMPLATE_TASK ||--o{ CHECKLIST_TASK : generates
    CHECKLIST_TASK ||--o{ CHECKLIST_TASK : depends_on

    EMPLOYMENT ||--o{ OFFBOARDING_PROCESS : has
    OFFBOARDING_PROCESS ||--o{ CHECKLIST_TASK : contains
    OFFBOARDING_PROCESS ||--o{ PROVISIONING_REQUEST : revokes
    ONBOARDING_PROCESS ||--o{ PROVISIONING_REQUEST : requests

    EMPLOYMENT ||--o{ ATTENDANCE_RECORD : records
    ATTENDANCE_RECORD ||--o{ BREAK_RECORD : includes
    ATTENDANCE_RECORD ||--o{ ATTENDANCE_CORRECTION : corrected_by
    WORK_SCHEDULE ||--o{ ATTENDANCE_RECORD : evaluates
    WORK_CALENDAR ||--o{ ATTENDANCE_RECORD : applies

    EMPLOYMENT ||--o{ TASK : assigned
    EMPLOYMENT ||--o{ TASK : created
    TASK ||--o{ TASK_STATUS_HISTORY : transitions
    EMPLOYMENT ||--o{ DAILY_REPORT : submits
    DAILY_REPORT ||--o{ REPORT_FEEDBACK : receives
    DAILY_REPORT }o--o{ TASK : references

    LEAVE_TYPE ||--o{ LEAVE_POLICY : configured_by
    LEAVE_TYPE ||--o{ LEAVE_REQUEST : requested_as
    EMPLOYMENT ||--o{ LEAVE_REQUEST : requests
    LEAVE_REQUEST ||--o{ LEAVE_APPROVAL : decided_by
    LEAVE_REQUEST ||--o{ LEAVE_BALANCE_ENTRY : consumes
    LEAVE_TYPE ||--o{ LEAVE_BALANCE_ENTRY : affects
    EMPLOYMENT ||--o{ LEAVE_BALANCE_ENTRY : owns
    EMPLOYMENT ||--o{ ADMINISTRATIVE_REQUEST : submits

    ONBOARDING_PROCESS {
        uuid id PK
        uuid employment_id FK
        uuid template_id FK
        string status
        uuid owner_user_id FK
        date start_date
        datetime completed_at
    }
    ONBOARDING_TEMPLATE {
        uuid id PK
        uuid organisation_id FK
        string name
        string employment_type
        uuid location_id FK
        boolean active
        int version
    }
    TEMPLATE_TASK {
        uuid id PK
        uuid template_id FK
        string title
        string category
        int relative_due_days
        boolean required
        uuid depends_on_id FK
    }
    CHECKLIST_TASK {
        uuid id PK
        string process_type
        uuid process_id
        uuid template_task_id FK
        string title
        string category
        uuid owner_user_id FK
        uuid owner_role_id FK
        date due_date
        string status
        string evidence_ref
        datetime completed_at
    }
    OFFBOARDING_PROCESS {
        uuid id PK
        uuid employment_id FK
        date last_working_day
        string reason_category
        string status
        datetime archived_at
        uuid initiated_by FK
    }
    PROVISIONING_REQUEST {
        uuid id PK
        uuid employment_id FK
        uuid role_id FK
        string scope_type
        uuid scope_id
        string status
        uuid requested_by FK
        uuid approved_by FK
        uuid executed_by FK
        string integration_status
        string external_reference
    }
    ATTENDANCE_RECORD {
        uuid id PK
        uuid employment_id FK
        date work_date
        datetime check_in_utc
        datetime check_out_utc
        string work_mode
        string source
        string status
        uuid schedule_id FK
        string timezone
        int anomaly_flags
    }
    BREAK_RECORD {
        uuid id PK
        uuid attendance_record_id FK
        datetime start_utc
        datetime end_utc
    }
    ATTENDANCE_CORRECTION {
        uuid id PK
        uuid employment_id FK
        uuid attendance_record_id FK
        date work_date
        datetime proposed_check_in_utc
        datetime proposed_check_out_utc
        string reason
        string status
        uuid requested_by FK
        uuid decided_by FK
        datetime decided_at
    }
    TASK {
        uuid id PK
        uuid organisation_id FK
        string title
        text description
        uuid creator_user_id FK
        uuid assignee_employment_id FK
        uuid department_id FK
        string priority
        date due_date
        string status
        string evidence_ref
        datetime completed_at
    }
    TASK_STATUS_HISTORY {
        uuid id PK
        uuid task_id FK
        string from_status
        string to_status
        uuid actor_user_id FK
        string reason
        datetime created_at
    }
    DAILY_REPORT {
        uuid id PK
        uuid employment_id FK
        date report_date
        text summary
        text completed_work
        text blockers
        string status
        datetime submitted_at
        uuid reviewed_by FK
        datetime reviewed_at
    }
    REPORT_FEEDBACK {
        uuid id PK
        uuid daily_report_id FK
        uuid author_user_id FK
        text comment
        boolean follow_up_required
        datetime created_at
    }
    LEAVE_TYPE {
        uuid id PK
        uuid organisation_id FK
        uuid legal_entity_id FK
        string code UK
        string name
        boolean paid
        boolean balance_tracked
        boolean requires_document
        string status
    }
    LEAVE_POLICY {
        uuid id PK
        uuid leave_type_id FK
        uuid legal_entity_id FK
        string accrual_rule_json
        decimal entitlement
        string carryover_rule
        int expiry_months
        string eligibility_json
    }
    LEAVE_REQUEST {
        uuid id PK
        uuid employment_id FK
        uuid leave_type_id FK
        date start_date
        date end_date
        boolean half_day
        string reason
        string status
        datetime submitted_at
        datetime decided_at
    }
    LEAVE_APPROVAL {
        uuid id PK
        uuid leave_request_id FK
        int step
        uuid approver_user_id FK
        string decision
        string reason
        datetime decided_at
        uuid delegated_from FK
    }
    LEAVE_BALANCE_ENTRY {
        uuid id PK
        uuid employment_id FK
        uuid leave_type_id FK
        string entry_type
        decimal quantity
        date effective_date
        uuid source_request_id FK
        string reason
        uuid created_by FK
    }
    ADMINISTRATIVE_REQUEST {
        uuid id PK
        uuid employment_id FK
        string category
        text details
        string status
        uuid assigned_to FK
        date due_date
    }
```

### 3.1 ERD B relationship catalogue

| Parent | Relationship | Child | Cardinality | Notes |
|---|---|---|---|---|
| Employment | has | OnboardingProcess | 1:N | One active process at a time. |
| OnboardingTemplate | instantiates | OnboardingProcess | 1:N | Versioned template. |
| OnboardingTemplate | defines | TemplateTask | 1:N | Relative due dates. |
| OnboardingProcess | contains | ChecklistTask | 1:N | Generated from template. |
| ChecklistTask | depends_on | ChecklistTask | 1:N | Blocks completion. |
| Employment | has | OffboardingProcess | 1:N | One active at a time. |
| OffboardingProcess | contains | ChecklistTask | 1:N | Reuses checklist entity with process type. |
| OnboardingProcess | requests | ProvisioningRequest | 1:N | Access intent. |
| OffboardingProcess | revokes | ProvisioningRequest | 1:N | Revocation tasks. |
| Employment | records | AttendanceRecord | 1:N | One per workday. |
| AttendanceRecord | includes | BreakRecord | 1:N | Multiple breaks. |
| AttendanceRecord | corrected_by | AttendanceCorrection | 1:N | Preserves original. |
| WorkSchedule | evaluates | AttendanceRecord | 1:N | Expected hours. |
| WorkCalendar | applies | AttendanceRecord | 1:N | Holidays. |
| Employment | assigned | Task | 1:N | Assignee. |
| Task | transitions | TaskStatusHistory | 1:N | Append-only. |
| Employment | submits | DailyReport | 1:N | One per day. |
| DailyReport | receives | ReportFeedback | 1:N | Manager feedback. |
| DailyReport | references | Task | M:N | Linked tasks. |
| LeaveType | configured_by | LeavePolicy | 1:N | Per legal entity. |
| Employment | requests | LeaveRequest | 1:N | Leave history. |
| LeaveRequest | decided_by | LeaveApproval | 1:N | Multi-step. |
| LeaveRequest | consumes | LeaveBalanceEntry | 1:N | Ledger. |
| Employment | owns | LeaveBalanceEntry | 1:N | Balance ledger. |

### 3.2 Key constraints (logical)

- One active onboarding/offboarding process per employment (configurable exception for parallel processes).
- `CHECKLIST_TASK` cannot complete while a dependency is incomplete.
- One open `ATTENDANCE_RECORD` per employment.
- `BREAK_RECORD.end_utc` ≥ `start_utc`; breaks cannot overlap.
- One `DAILY_REPORT` per employment per `report_date`.
- `LEAVE_REQUEST.end_date` ≥ `start_date`.
- No overlapping approved leave where the leave type prohibits it.
- `LEAVE_BALANCE_ENTRY` is append-only; corrections are new entries.
- `LEAVE_APPROVAL.approver_user_id` cannot equal the requester.
- `TASK_STATUS_HISTORY` is append-only.

---

## 4. ERD C — Documents, assets, recruitment, audit

```mermaid
erDiagram
    DOCUMENT_CATEGORY ||--o{ DOCUMENT : categorizes
    DOCUMENT ||--o{ DOCUMENT_VERSION : versions
    DOCUMENT ||--o{ DOCUMENT_ACCESS_GRANT : grants
    DOCUMENT ||--o{ DOCUMENT_ACKNOWLEDGEMENT : acknowledged_by
    DOCUMENT_VERSION ||--o{ DOCUMENT_ACKNOWLEDGEMENT : version
    DOCUMENT_VERSION ||--o{ SIGNATURE_REQUEST : signs
    FILE_OBJECT ||--o{ DOCUMENT_VERSION : stored_as
    EMPLOYMENT ||--o{ DOCUMENT_ACKNOWLEDGEMENT : assigned_to
    USER_ACCOUNT ||--o{ DOCUMENT_ACCESS_GRANT : grantee
    RETENTION_POLICY ||--o{ DOCUMENT : retains
    LEGAL_HOLD }o--|| DOCUMENT : blocks_purge

    ASSET ||--o{ ASSET_ASSIGNMENT : assigned
    ASSET ||--o{ MAINTENANCE_RECORD : maintained
    EMPLOYMENT ||--o{ ASSET_ASSIGNMENT : holds

    REQUISITION ||--o{ CANDIDATE : has
    CANDIDATE ||--o{ INTERVIEW : attended
    CANDIDATE ||--o{ OFFER : receives
    CANDIDATE ||--o| EMPLOYMENT : converts_to
    USER_ACCOUNT ||--o{ INTERVIEW : interviews

    AUDIT_EVENT }o--|| ORGANISATION : recorded_in
    ORGANISATION ||--o{ INTEGRATION_CONFIG : configures
    ORGANISATION ||--o{ ACCESS_REVIEW : runs

    DOCUMENT {
        uuid id PK
        uuid organisation_id FK
        string title
        uuid category_id FK
        string classification
        uuid owner_user_id FK
        string related_type
        uuid related_id
        uuid current_version_id FK
        string status
        date retention_until
        boolean legal_hold
    }
    DOCUMENT_CATEGORY {
        uuid id PK
        uuid organisation_id FK
        string name
        string default_classification
        uuid retention_policy_id FK
        string required_metadata_json
    }
    DOCUMENT_VERSION {
        uuid id PK
        uuid document_id FK
        int version_number
        uuid file_object_id FK
        uuid uploaded_by FK
        datetime uploaded_at
        string checksum
        string mime_type
        bigint size_bytes
    }
    FILE_OBJECT {
        uuid id PK
        string storage_key
        string filename
        string mime_type
        bigint size_bytes
        string checksum
        string scan_status
        datetime created_at
    }
    DOCUMENT_ACCESS_GRANT {
        uuid id PK
        uuid document_id FK
        string grantee_type
        uuid grantee_id
        string permission
        uuid granted_by FK
        uuid approved_by FK
        datetime expires_at
        string reason
    }
    DOCUMENT_ACKNOWLEDGEMENT {
        uuid id PK
        uuid document_version_id FK
        uuid employment_id FK
        datetime assigned_at
        datetime due_at
        datetime acknowledged_at
        string status
    }
    SIGNATURE_REQUEST {
        uuid id PK
        uuid document_version_id FK
        string provider
        string status
        datetime requested_at
        datetime completed_at
        string evidence_ref
    }
    ASSET {
        uuid id PK
        uuid organisation_id FK
        string asset_tag UK
        string asset_type
        string manufacturer
        string model
        string serial_number UK
        date purchase_date
        date warranty_until
        string status
        string location
    }
    ASSET_ASSIGNMENT {
        uuid id PK
        uuid asset_id FK
        uuid employment_id FK
        datetime allocated_at
        datetime returned_at
        string condition_out
        string condition_in
        string notes
    }
    MAINTENANCE_RECORD {
        uuid id PK
        uuid asset_id FK
        datetime started_at
        datetime completed_at
        string provider
        decimal cost
        string outcome
    }
    REQUISITION {
        uuid id PK
        uuid organisation_id FK
        uuid department_id FK
        uuid location_id FK
        string title
        string employment_type
        int headcount
        string status
        uuid hiring_manager_id FK
        date opened_at
        date closed_at
    }
    CANDIDATE {
        uuid id PK
        uuid organisation_id FK
        uuid requisition_id FK
        string name
        string email
        string phone
        string source
        uuid cv_document_id FK
        datetime consent_at
        string stage
        date retention_until
        datetime anonymized_at
    }
    INTERVIEW {
        uuid id PK
        uuid candidate_id FK
        uuid interviewer_user_id FK
        datetime scheduled_at
        string mode
        text feedback
        string recommendation
    }
    OFFER {
        uuid id PK
        uuid candidate_id FK
        string terms_json
        string status
        date issued_at
        date expires_at
        datetime accepted_at
        uuid approved_by FK
    }
    AUDIT_EVENT {
        uuid id PK
        uuid organisation_id FK
        datetime occurred_at
        string actor_type
        uuid actor_id
        string action
        string resource_type
        uuid resource_id
        string outcome
        string request_id
        string change_summary
    }
    INTEGRATION_CONFIG {
        uuid id PK
        uuid organisation_id FK
        string provider
        boolean enabled
        string secret_reference
        string status
    }
    ACCESS_REVIEW {
        uuid id PK
        uuid organisation_id FK
        string status
        date due_at
        datetime completed_at
    }
    LEGAL_HOLD {
        uuid id PK
        string resource_type
        uuid resource_id
        string reason
        uuid applied_by FK
        datetime released_at
    }
```

### 4.1 ERD C relationship catalogue

| Parent | Relationship | Child | Cardinality | Notes |
|---|---|---|---|---|
| DocumentCategory | categorizes | Document | 1:N | Defaults classification/retention. |
| Document | versions | DocumentVersion | 1:N | Immutable versions. |
| Document | grants | DocumentAccessGrant | 1:N | Explicit access. |
| Document | acknowledged_by | DocumentAcknowledgement | 1:N | Per employee/version. |
| FileObject | stored_as | DocumentVersion | 1:N | One file per version. |
| Employment | assigned_to | DocumentAcknowledgement | 1:N | Required reading. |
| Asset | assigned | AssetAssignment | 1:N | One active assignment. |
| Asset | maintained | MaintenanceRecord | 1:N | Maintenance history. |
| Requisition | has | Candidate | 1:N | Pipeline. |
| Candidate | attended | Interview | 1:N | Feedback. |
| Candidate | receives | Offer | 1:N | Terms/status. |
| Candidate | converts_to | Employment | 1:0..1 | On hire. |
| AuditEvent | recorded_in | Organisation | N:1 | Scoped. |
| LegalHold | blocks_purge | Document | N:1 | Blocks deletion. |

### 4.2 Key constraints (logical)

- `DOCUMENT.classification` is required and ordered.
- `DOCUMENT_VERSION.version_number` unique per document.
- `FILE_OBJECT.checksum` used for integrity; deduplication is a Phase 3 decision.
- One current `DOCUMENT_VERSION` per document.
- `DOCUMENT_ACCESS_GRANT` requires a grantor; highly confidential requires an approver.
- `ASSET_ASSIGNMENT` has at most one row with `returned_at IS NULL` per asset.
- `CANDIDATE.retention_until` drives anonymisation.
- `AUDIT_EVENT` has no update/delete path.
- `INTEGRATION_CONFIG.secret_reference` points to a secret store; secrets are never stored in the row.

---

## 5. Cross-ERD dependency notes

| Dependency | Why it matters |
|---|---|
| Employment → Department/Location/JobTitle | Effective-dated assignment is the backbone of directory, analytics, and permissions. |
| Person ↔ UserAccount | Account lifecycle must not delete employment; offboarding disables access. |
| RoleAssignment → scope | Every permission decision needs a resolvable scope. |
| Onboarding/Offboarding → ChecklistTask | Shared checklist entity reduces duplicate workflow logic. |
| Attendance → WorkSchedule/Calendar | Anomalies depend on expected days/hours and holidays. |
| LeaveRequest → LeaveBalanceEntry | Balances must be derived from a ledger, not a mutable number. |
| Document → Classification/AccessGrant | Access is a function of document, role, scope, and grant. |
| AssetAssignment → Employment | Allocation history survives employee archive. |
| Candidate → Employment | Conversion must not duplicate the person. |
| AuditEvent → any resource | Audit must survive resource archival. |

---

## 6. Index and uniqueness candidates (for Phase 3)

These are logical candidates, not a physical schema:

| Table | Candidate index/constraint |
|---|---|
| Employment | `(organisation_id, employee_number)` unique; `(person_id, status)` |
| EmploymentAssignment | `(employment_id, effective_from)`; current assignment lookup |
| RoleAssignment | `(user_account_id, role_id, scope_type, scope_id, status)` |
| AttendanceRecord | `(employment_id, work_date)`; open-record partial unique |
| DailyReport | `(employment_id, report_date)` unique |
| LeaveRequest | `(employment_id, start_date, end_date, status)` |
| LeaveBalanceEntry | `(employment_id, leave_type_id, effective_date)` |
| DocumentVersion | `(document_id, version_number)` unique |
| DocumentAccessGrant | `(document_id, grantee_type, grantee_id, permission)` |
| AssetAssignment | partial unique active assignment per asset |
| Candidate | `(requisition_id, stage)`; retention index |
| AuditEvent | `(organisation_id, occurred_at)`; `(resource_type, resource_id)`; `(actor_id, occurred_at)` |
| Notification | `(user_account_id, read_at, created_at)` |
| Session | `(user_account_id, revoked_at, expires_at)` |

---

## 7. ERD decisions and open questions

### 7.1 Decisions taken for this preliminary model

1. Separate `Person` and `Employment`.
2. Separate `UserAccount` and `Employment`.
3. Use `EmploymentAssignment` for effective-dated org data.
4. Reuse `ChecklistTask` for onboarding and offboarding with a process type.
5. Use a leave balance ledger rather than a mutable balance field.
6. Model document classification and grants explicitly.
7. Model asset assignment history separately from the asset.
8. Keep audit events independent of resource deletion.
9. Keep candidate data separate from employee data until conversion.
10. Include `organisation_id` on top-level entities without implementing multi-tenancy.

### 7.2 Open questions for Phase 3

1. UUID vs bigint keys, and public vs internal identifiers.
2. Whether `Person` and `Employment` should be merged for the first release (recommended: keep separate).
3. Whether contractors need a distinct `Engagement` entity.
4. Whether compensation needs components (base, bonus, allowance) at launch.
5. Whether schedules are assigned per employment or per team.
6. Whether approvals use a shared table or module-specific tables (current: module-specific with shared semantics).
7. Whether documents relate polymorphically or through explicit join tables.
8. Whether audit needs hash chaining at launch.
9. Whether legal hold is in the initial release.
10. Whether candidate CVs are stored as documents or in a separate recruitment store.

These questions must be resolved in Phase 3 before migrations are written.

> **Tracking note (added 2026-12-06):** these open questions are tracked with recommended resolutions and approval owners in `docs/DECISION_REGISTER.md`. Mapping: Q1 → DR-G05; Q2 → DR-01/DR-20 context; Q3 → DR-19; Q4 → DR-04; Q5 → DR-G04/DR-15 context; Q6 → DR-G06; Q7 → DR-12; Q8 → DR-23; Q9 → DR-24; Q10 → DR-12/DR-32. The questions remain unresolved until each DR is approved.

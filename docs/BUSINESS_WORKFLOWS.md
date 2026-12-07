# BN2 Workforce — Business Workflows

**Status:** Phase 2 deliverable  
**Purpose:** Define how work actually flows through BN2 Workforce, including states, actors, approvals, exceptions, and audit obligations.  
**Basis:** SRS requirements and the Phase 1 screen/issue inventory.  
**Rule:** These are proposed workflows. Jurisdiction-specific or company-specific rules remain configurable and require approval.

---

## 1. Workflow principles

1. Every workflow has an owner, a defined start, explicit states, and a terminal state.
2. Transitions are validated server-side; the UI cannot force an invalid state.
3. Approvals are explicit records, not implied by a status change.
4. No workflow relies on destructive deletion.
5. Exceptions are handled through corrections, escalations, or cancellations — not silent edits.
6. Every material transition is audited.
7. Notifications inform; they are not the system of record.
8. A workflow cannot claim an external integration succeeded unless the integration is configured and confirmed.

---

## 2. Employee lifecycle overview

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Onboarding: start onboarding
    Draft --> Cancelled: cancel before start
    Onboarding --> Active: mandatory onboarding complete
    Onboarding --> Cancelled: withdrawal / no-show
    Active --> OnLeave: approved leave starts
    OnLeave --> Active: leave ends
    Active --> Offboarding: offboarding initiated
    Offboarding --> Active: cancellation before revocation
    Offboarding --> Archived: clearance + revocation + archive
    Archived --> Active: rehire (new employment)
    Archived --> [*]
    Cancelled --> [*]
```

### 2.1 Lifecycle stages

| Stage | Meaning | Primary owner | Key records |
|---|---|---|---|
| Recruitment | Requisition and candidate pipeline before hire | HRM / hiring manager | Requisition, Candidate, Interview, Offer |
| Draft | Employment record created but not started | HRM | Person, Employment, Contract |
| Onboarding | Pre-start and first-days tasks | HRM, ITA, DM, employee | OnboardingProcess, ChecklistTask, Documents |
| Active | Normal employment | HRM / manager | Employment, Attendance, Tasks, Leave, Documents, Assets |
| On leave | Approved long leave or absence | HRM / manager | LeaveRequest, Employment status |
| Offboarding | Departure process and clearance | HRM, ITA, manager | OffboardingProcess, ClearanceTask, Revocation |
| Archived | Employment ended and retained | HRM | Archived Employment, Documents, Audit |

**Note:** "On leave" is a status overlay, not a separate employment. Short leave does not necessarily change the employment status; the model must allow both.

---

## 3. Employee creation and identity

### 3.1 Actors

- HRM: creates and owns the record.
- ITA: creates the application account and provisions access after approval.
- DM: may request creation; does not create HR records directly.
- Employee: provides data and completes self-service tasks.

### 3.2 Preconditions

- Legal entity, department, location, and job title exist.
- The actor has `employee.create@organisation` (or entity scope).
- Required onboarding policy is configured.

### 3.3 Flow

1. HRM selects "Add employee".
2. HRM enters legal name, work email, personal contact, employment type, department, location, job title, manager, start date, and contract details.
3. System validates required fields, uniqueness of work email, manager eligibility, department/location activity, and date logic.
4. System generates the employee number atomically and creates the Person and Employment records in `draft`.
5. System creates an onboarding process from the applicable template.
6. HRM attaches required documents or sends requests to the employee.
7. On or before the start date, mandatory onboarding tasks are completed.
8. HRM activates the employment; ITA confirms account and access provisioning.
9. Employee appears in the directory according to status and permissions.

### 3.4 Employee number rules

- Format is configurable (proposed default `BN2-0001`).
- Generated atomically; never reused.
- Immutable after assignment.
- Manual override is restricted and audited.
- A rehire receives a new employment but retains the Person link and prior history.

### 3.5 Validation rules

| Rule | Behaviour |
|---|---|
| Work email unique | Reject with field error |
| Manager cannot be self | Reject |
| Manager must be active | Reject or require a future-dated manager |
| Start date valid | Reject invalid/impossible dates |
| Department/location active | Reject archived selections |
| Employment type valid | Reject unknown values |
| Required documents | Block activation if policy requires them |
| Duplicate probable person | Warn and require justification |

### 3.6 Postconditions

- Employee exists with `draft` or `onboarding` status.
- Onboarding process exists.
- Audit event records creation and actor.
- No application access is granted until the provisioning step is approved.

### 3.7 Exceptions

- **Duplicate work email:** block; HR resolves identity conflict.
- **Manager not yet active:** allow a future-dated reporting line with approval.
- **Start date changed:** update onboarding due dates; do not silently rewrite completed tasks.
- **Creation in error:** cancel before activation; preserve the record for audit, or archive with reason.

---

## 4. Employment changes (mover workflow)

### 4.1 Change types

- Department transfer.
- Manager change.
- Job title change.
- Location/entity change.
- Employment type change.
- Status change (e.g., active → on leave).
- Compensation change (separately approved).

### 4.2 Flow

1. HRM (or DM via request) proposes a change with effective date and reason.
2. System validates the target department/location/title and reporting acyclicity.
3. Required approvals are applied (compensation always requires a second approver).
4. On approval, the change is scheduled.
5. At the effective date, the current assignment is closed and a new effective-dated assignment is created.
6. Access scope may change; affected sessions/permissions are re-evaluated.
7. Employee and manager are notified.
8. Audit records before/after values.

### 4.3 Invariants

- An employee has exactly one current department/location/title/manager assignment at any effective instant.
- Historical assignments are never overwritten.
- A transfer cannot create a reporting cycle.
- Compensation history is separate from employment history.
- A role/scope change caused by a move is explicit and audited.

---

## 5. Onboarding workflow

### 5.1 Actors

| Actor | Responsibility |
|---|---|
| HRM | Owns the process, documents, contract, policy acknowledgements |
| ITA | Account, equipment, access |
| DM/TL | Team introduction, buddy, first tasks |
| Employee/Intern | Personal data, documents, acknowledgements, first-day tasks |

### 5.2 Flow

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> InProgress: start onboarding
    InProgress --> Blocked: dependency or missing document
    Blocked --> InProgress: issue resolved
    InProgress --> ReadyForActivation: mandatory tasks complete
    ReadyForActivation --> Completed: HR activates employment
    InProgress --> Cancelled: withdrawal
    Blocked --> Cancelled: withdrawal
    Completed --> [*]
    Cancelled --> [*]
```

1. Onboarding is created from a template by employment type/location/department.
2. Tasks are generated with owners and due dates.
3. HR collects contract and required documents.
4. IT prepares the account and equipment.
5. Manager assigns a buddy and first-week plan.
6. Employee completes self-service tasks and acknowledgements.
7. Mandatory tasks are verified.
8. HR activates the employment; IT confirms access.
9. Onboarding completes; the employee moves to active.

### 5.3 Task categories

| Category | Examples | Owner |
|---|---|---|
| HR | Contract, ID documents, policy acknowledgements, payroll inputs (if in scope) | HRM |
| IT | Account, email, device, VPN, role assignment | ITA |
| Manager | Team introduction, buddy, first tasks, probation plan | DM/TL |
| Employee | Personal details, emergency contact, documents, acknowledgements | EMP/INT |
| Facilities | Desk, access badge (if in scope) | Configurable |

### 5.4 Completion rules

- Mandatory tasks must be complete or explicitly waived with reason and approval.
- Required documents must be present and verified.
- Access must be provisioned or explicitly deferred with a date.
- Completion is audited.
- Activation is a separate, privileged action from task completion.

### 5.5 Exceptions

- **No-show:** cancel onboarding, preserve record, notify HR/IT, do not activate.
- **Late documents:** keep onboarding blocked; escalate.
- **Start date change:** recalculate due dates; keep completed tasks.
- **Role change before start:** update template/tasks; re-evaluate access.
- **Equipment unavailable:** record a backorder task; do not mark IT complete.

---

## 6. Active employment operations

### 6.1 Directory and profile

- Directory lists employees within the viewer's scope and field permissions.
- Profile tabs render only permitted fields.
- Restricted tabs show a permission-denied state, not fabricated data.
- Searches and filters are server-side.
- Employee can request corrections to permitted own fields.

### 6.2 Work coordination

- Manager assigns tasks within scope.
- Employee updates task status and submits daily reports.
- Manager reviews and provides feedback.
- HR sees aggregate or authorised detail, not full team content by default.

### 6.3 Attendance

See section 7.

### 6.4 Leave

See section 9.

### 6.5 Documents

See section 11.

### 6.6 Assets

See section 13.

---

## 7. Attendance workflow

### 7.1 Daily flow

```mermaid
stateDiagram-v2
    [*] --> NotCheckedIn
    NotCheckedIn --> Working: check in
    Working --> OnBreak: start break
    OnBreak --> Working: end break
    Working --> CheckedOut: check out
    CheckedOut --> UnderReview: anomaly detected
    UnderReview --> CheckedOut: resolved / accepted
    UnderReview --> Corrected: correction approved
    Corrected --> [*]
    CheckedOut --> [*]
```

1. Employee checks in; system records UTC time, work mode, and source.
2. Employee may start/end breaks.
3. Employee checks out; system closes the record and calculates durations.
4. System evaluates against schedule/calendar and flags anomalies.
5. Flags are reviewed but do not create misconduct findings.
6. Missing or incorrect records are resolved through correction.

### 7.2 Attendance states

| State | Meaning |
|---|---|
| `not_checked_in` | No record for an expected workday |
| `working` | Open record, no active break |
| `on_break` | Open record with an active break |
| `checked_out` | Closed record |
| `incomplete` | Open record past the expected end or missing check-out |
| `flagged` | Anomaly requiring review |
| `corrected` | Correction approved and applied |
| `excused` | Covered by approved leave/holiday/travel |

### 7.3 Work modes

| Mode | Rules |
|---|---|
| Office | Expected location optional; no geolocation required |
| Remote | Allowed if policy permits; time zone from profile/location |
| Hybrid | Per-day mode or schedule-based; no surveillance |
| Field | Optional location note; no continuous tracking |
| Flexible | Schedule defines expected hours/cores; anomalies evaluated against the schedule |

### 7.4 Anomaly handling

| Anomaly | Detection | Default handling |
|---|---|---|
| Late check-in | After scheduled start + grace | Flag; manager may annotate |
| Early check-out | Before scheduled end − grace | Flag; manager may annotate |
| Missing check-in | Expected workday with no record | Flag; correction required |
| Missing check-out | Open record past expected end | Flag as incomplete; correction required |
| Long break | Break exceeds configured threshold | Flag; review, not accusation |
| Holiday work | Work on a public holiday | Flag; may be eligible for time off if policy says so |
| Leave overlap | Attendance on approved leave | Flag; correct or confirm |
| Duplicate check-in | Second open record | Reject second check-in |

### 7.5 Correction workflow

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Approved: manager/HR approves
    Requested --> Rejected: reason required
    Requested --> Withdrawn: requester withdraws
    Approved --> Applied: record updated
    Applied --> [*]
    Rejected --> [*]
    Withdrawn --> [*]
```

Rules:

- The requester cannot approve.
- Original values are preserved.
- A reason is mandatory.
- Evidence is optional but encouraged.
- Manual HR entries are marked as manual.
- Corrections are audited and visible to the employee.

### 7.6 Edge cases

- **Forgot check-out:** employee requests correction; no silent auto-close.
- **Overnight shift:** schedule and record support crossing midnight; dates remain unambiguous in UTC.
- **Travel across time zones:** UTC is authoritative; display uses the configured zone; the zone is labelled.
- **Daylight-saving transitions:** duration is calculated from UTC, not wall-clock subtraction.
- **Public holiday:** no expected attendance; work is flagged separately.
- **Approved leave:** attendance is `excused`; working during leave is flagged.
- **Sick leave:** no diagnosis is shown to managers; attendance is excused with confidential leave type.
- **System outage:** HR can create manual entries with reason; incident reference is recorded.

### 7.7 What attendance is not

- Not a productivity score.
- Not a basis for automatic discipline.
- Not continuous location tracking.
- Not a reason to collect keystrokes, screenshots, or personal device data.

---

## 8. Tasks and daily reports workflow

### 8.1 Task lifecycle

```mermaid
stateDiagram-v2
    [*] --> Todo
    Todo --> InProgress: start work
    Todo --> Cancelled: cancel with reason
    InProgress --> Blocked: blocker recorded
    Blocked --> InProgress: blocker resolved
    InProgress --> Done: completion + evidence
    InProgress --> Cancelled: cancel with reason
    Done --> InProgress: reopen with reason
    Done --> [*]
    Cancelled --> [*]
```

### 8.2 Assignment flow

1. Manager/team leader creates a task with title, description, assignee, priority, due date, and optional attachments.
2. System validates that the assignee is active and within the actor's scope.
3. Assignee is notified.
4. Assignee updates status; blockers are recorded.
5. Completion may require evidence.
6. Manager reviews and can reopen with a reason.
7. History records every transition.

### 8.3 Daily report flow

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted: submit
    Submitted --> Reviewed: manager feedback
    Reviewed --> FollowUp: needs action
    FollowUp --> Submitted: resubmit
    Reviewed --> [*]
```

Rules:

- One report per employee per day.
- Date cannot be in the future.
- Report links to tasks where possible.
- Editing after submission creates a revision or is blocked after review.
- Manager feedback is attributable and visible.
- Late reports are flagged, not treated as misconduct.
- Reports are self-declared; the product does not monitor activity.

### 8.4 Visibility

- Employee: own tasks/reports.
- Manager/team leader: team tasks/reports.
- HR: aggregate or authorised detail.
- Executives: aggregate only by default.
- No cross-team visibility without an explicit scope.

### 8.5 Exceptions

- **Assignee leaves:** reassign with reason; original assignee retained in history.
- **Duplicate task:** merge or cancel with reason.
- **No report:** manager can request; not an automatic penalty.
- **Sensitive attachment:** follows document classification.
- **Manager is the assignee:** self-review blocked; alternate reviewer.

---

## 9. Leave and administrative requests workflow

### 9.1 Leave request lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Pending: submit
    Pending --> Approved: approver approves
    Pending --> Rejected: approver rejects (reason)
    Pending --> Cancelled: requester cancels
    Approved --> CancellationRequested: request cancellation
    CancellationRequested --> Cancelled: approver approves
    CancellationRequested --> Approved: approver declines cancellation
    Approved --> [*]
    Rejected --> [*]
    Cancelled --> [*]
```

### 9.2 Submission

1. Employee selects leave type and dates (or half-days).
2. System validates date order, overlap, calendar, notice period, and balance (where tracked).
3. Required documents are attached (e.g., certificate) with confidential classification.
4. System determines the approval chain.
5. Request enters `pending`; approver is notified.
6. Requester can cancel while pending.

### 9.3 Approval

- Approver must have the permission at the correct scope.
- Approver cannot be the requester or beneficiary.
- Approval may be multi-step by type/duration/entity.
- Rejection requires a reason visible to the requester.
- Balance is committed only on final approval.
- Approval records are immutable; changes create new events.
- Delegation works only within the delegator's authority and date range.

### 9.4 Balance ledger

Every balance change is a ledger entry:

| Entry type | Effect |
|---|---|
| Entitlement | Adds configured entitlement |
| Accrual | Adds periodic accrual |
| Usage | Subtracts approved leave |
| Adjustment | Adds/subtracts with reason and approval |
| Carryover | Adds prior-period balance per policy |
| Expiry | Removes expired balance |
| Cancellation reversal | Restores previously used balance |

Rules:

- Current balance = sum of ledger entries.
- No direct balance edit without a ledger entry.
- Historical balances are reproducible.
- Unconfigured policy produces an explicit error, not a guessed entitlement.

### 9.5 Privacy

- Team calendar shows dates and leave type where appropriate, not reasons or medical documents.
- Sick leave certificates are highly confidential; managers see only the operational fact.
- HR sees policy-relevant detail within lawful basis.
- No diagnosis or medical detail is stored unless strictly required and approved.

### 9.6 Administrative requests

Separate categories (document letter, equipment, access, address change, certificate) with:

- Request form.
- Routing by category.
- Optional approval.
- SLA/due date.
- Attachments with classification.
- Completion evidence.
- Audit.

### 9.7 Exceptions

- **Insufficient balance:** block or allow negative balance per policy.
- **Overlapping request:** flag and require resolution.
- **Approver unavailable:** delegate or escalate.
- **Retroactive leave:** allowed if policy permits; requires reason.
- **Cancellation after approval:** restores balance only when approved.
- **Public holiday inside range:** excluded from leave day count if policy says so.
- **Half-day:** supported only if the leave type allows it.

---

## 10. Document workflow

### 10.1 Upload and classification

1. Authorized user selects a file and enters title, category, classification, owner, related record, and optional expiry.
2. System validates size, extension, declared MIME, detected MIME, and malware.
3. File is stored privately; metadata is created.
4. Classification determines default access.
5. Document becomes available to authorized users.
6. Upload is audited.

### 10.2 Versioning

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Available: upload + scan
    Available --> Superseded: new version uploaded
    Available --> Archived: retention/archive
    Superseded --> Archived
    Available --> LegalHold: hold applied
    LegalHold --> Available: hold released
    Archived --> Purged: approved purge
    Purged --> [*]
```

Rules:

- Versions are immutable.
- A new version creates a new record and updates the current pointer.
- Prior versions remain retrievable by authorized users.
- Restoring a prior version creates a new version, not a mutation.
- Legal hold blocks purge.
- Purge requires approval and evidence.

### 10.3 Access

- Deny by default.
- Role + scope + classification + ownership/grant.
- Explicit grants are time-bound where possible.
- Highly confidential grants require a second approver.
- Download and preview are separately controlled.
- Every confidential access is audited.

### 10.4 Acknowledgement

1. HR assigns a document for acknowledgement with a due date.
2. Employee sees the document and acknowledges.
3. System records user/time/version.
4. Overdue acknowledgements are reportable.
5. A new version may require re-acknowledgement per policy.

### 10.5 Signatures

- Only through an authorised e-signature provider.
- Without a provider, the product supports acknowledgement, not a legally binding signature.
- Provider status and evidence are synchronised and audited.
- No "signed" badge is shown without provider confirmation.

### 10.6 Exceptions

- **Malware detected:** quarantine; do not serve; notify security.
- **Wrong classification:** raise classification; access is re-evaluated; audit.
- **Expired document:** flag; block dependent workflows if policy requires.
- **Employee leaves:** documents follow retention; access removed with offboarding.
- **Legal hold:** blocks purge and normal deletion.

---

## 11. Identity and access workflow

### 11.1 Joiner

1. HR creates the employment and onboarding.
2. Onboarding creates an access-provisioning request with role and scope.
3. ITA reviews and creates the application account.
4. Roles are assigned within policy.
5. External provisioning is executed only if an integration exists; otherwise it is a manual task.
6. Employee is notified of account readiness.
7. Access is audited.

### 11.2 Mover

1. Employment change is approved.
2. System identifies role/scope impacts.
3. ITA/SA adjusts roles and scope.
4. Sessions may be invalidated if permissions are reduced.
5. External group changes are requested or executed if integrated.
6. Change is audited.

### 11.3 Leaver

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Approved: HR initiates offboarding
    Approved --> RevocationPending: last working day / trigger
    RevocationPending --> Revoked: app roles + sessions revoked
    Revoked --> ExternalPending: external accounts
    ExternalPending --> Confirmed: integration confirmation or manual check
    Confirmed --> Archived: HR + IT confirm
    RevocationPending --> Cancelled: offboarding cancelled
    Archived --> [*]
    Cancelled --> [*]
```

Rules:

- Revocation is mandatory before archive.
- Application roles and sessions are revoked immediately at the configured time.
- External deactivation is confirmed by integration or manual evidence.
- The user cannot retain an active session.
- Access revocation is audited.
- Rehire requires a new access decision; nothing is silently restored.

### 11.4 Break-glass

1. Requester states reason and required permission.
2. Time-bound access is granted.
3. Security/leadership is alerted.
4. Access expires automatically.
5. A review record is completed.
6. All actions are audited.

### 11.5 Integration reality

| Capability | Can be implemented independently? | Requires company authorisation? |
|---|---|---|
| Application accounts | Yes | No |
| Password authentication | Yes | No |
| Sessions and revocation | Yes | No |
| Application roles | Yes | No |
| Audit of access | Yes | No |
| Google Workspace SSO | No | Yes (tenant, consent, scopes) |
| Microsoft Entra ID SSO | No | Yes |
| Okta SSO | No | Yes |
| SCIM provisioning | No | Yes (token, endpoint, schema) |
| External deactivation | No | Yes (API access) |

**Rule:** The product must not claim an external capability until it is configured and verified. Without authorisation, it records intent and manual completion.

---

## 12. Recruitment workflow

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Open: approve/open
    Open --> OnHold: pause
    OnHold --> Open: resume
    Open --> Closed: filled/cancelled
    Closed --> [*]
```

### 12.1 Candidate pipeline

```mermaid
stateDiagram-v2
    [*] --> Applied
    Applied --> Screening
    Screening --> Interview
    Interview --> Offer
    Offer --> Hired: accepted
    Offer --> Rejected: declined/withdrawn
    Applied --> Rejected
    Screening --> Rejected
    Interview --> Rejected
    Rejected --> [*]
    Hired --> [*]
```

Rules:

- Candidate data is highly confidential and scoped to the requisition.
- Stage transitions are explicit and audited.
- Rejection/withdrawal requires a reason.
- Interviews record interviewer and feedback; no automated decision.
- Offers require approval and record acceptance/expiry.
- Hired candidate conversion creates one employee and one onboarding.
- Candidate retention/anonymisation is configurable.
- No AI scoring or automated rejection.

---

## 13. Asset workflow

```mermaid
stateDiagram-v2
    [*] --> Available
    Available --> Allocated: allocate
    Allocated --> Available: return
    Allocated --> InMaintenance: repair
    InMaintenance --> Available: repaired
    Allocated --> Lost: report lost
    Available --> Retired: retire
    Lost --> Retired: write off
    Retired --> [*]
```

Rules:

- One active assignment per asset.
- Assignee must be active.
- Allocation records condition and date.
- Return records condition and closes the assignment.
- Lost/disposed requires a reason.
- Onboarding can request; offboarding can require return.
- Asset history is immutable.
- Serial numbers are restricted.

---

## 14. Approval, delegation, and escalation

### 14.1 Approval record

Every approval stores:

- Request type and ID.
- Requester and subject.
- Approver and authority/scope.
- Decision (approved/rejected).
- Reason (mandatory for rejection; optional for approval).
- Timestamp.
- Delegation reference, if any.
- Audit/request ID.

### 14.2 Rules

1. No self-approval.
2. Approver must hold the permission at the correct scope.
3. Multi-step approvals run in order.
4. Delegation is date-bounded and cannot exceed the delegator's authority.
5. Escalation applies when the approver is unavailable or the SLA is exceeded.
6. A decision cannot be overwritten; a new decision/reversal is recorded.
7. Bulk approval is allowed only for independent, same-type requests and is audited.

### 14.3 Escalation

- Configurable by workflow and duration.
- Notifies the next approver or HR.
- Does not auto-approve.
- Records the escalation event.

---

## 15. Notification workflow

| Event | Recipient | Channel | Sensitive content |
|---|---|---|---|
| Leave submitted | Approver | In-app/email | No reason/medical detail |
| Leave decided | Requester | In-app/email | Decision and reason (non-medical) |
| Task assigned | Assignee | In-app/email | Title only |
| Report reviewed | Employee | In-app | Feedback link |
| Onboarding task due | Owner | In-app/email | Task title, no documents |
| Document acknowledgement | Employee | In-app/email | Document title only if permitted |
| Access revoked | Employee/manager/IT | In-app/email | No token or secret |
| Security alert | SA/ITA | In-app/email | Minimal metadata |
| Password reset | User | Email | Time-limited link, no password |

Rules:

- Notifications are not the source of truth.
- Sensitive values are never included.
- Mandatory security notices cannot be disabled.
- Delivery failures are logged and retried.
- Links require authentication.

---

## 16. Retention and archival workflow

1. Record reaches end of active life (employment ended, document superseded, candidate closed).
2. Record is archived, not deleted.
3. Retention period is derived from policy (configurable).
4. Legal hold can extend or block purge.
5. At expiry, a purge candidate list is produced.
6. Purge requires approval and produces evidence.
7. Audit events are retained according to their own policy.
8. Backups age out according to the backup policy.

**No legal period is asserted in this document.** Retention values require legal review and configuration.

---

## 17. Global exception handling

| Situation | Behaviour |
|---|---|
| API/network failure | Show retryable error; do not claim success |
| Concurrent edit | Return conflict; show current values; require reapply |
| Permission denied | Explain restriction without leaking record existence |
| Session expired | Preserve return path; re-authenticate |
| Approver unavailable | Delegate/escalate; do not auto-approve |
| Duplicate submission | Idempotency prevents duplicate records |
| Partial integration failure | Record local state as pending; retry; never fake completion |
| Missing configuration | Explicit "not configured" state; block dependent action |
| Data inconsistency | Flag for correction; do not silently overwrite |

---

## 18. Workflow invariants

1. One current employment assignment per employee per effective instant.
2. One open attendance record per employee.
3. One daily report per employee per day.
4. One active asset assignment per asset.
5. No self-approval.
6. No approval without the required permission and scope.
7. No archive of offboarding without access-revocation confirmation.
8. No onboarding activation with incomplete mandatory tasks unless explicitly overridden and audited.
9. No balance change without a ledger entry.
10. No destructive deletion of employment, approval, or audit history.
11. No external integration success without a real integration.
12. No sensitive field exposed solely because a user can view the record.
13. No attendance-derived productivity score.
14. No cross-scope access via identifier guessing.
15. Every material transition is auditable and attributable.

---

## 19. Workflow acceptance criteria

A workflow is implementation-ready only when:

- Actors and permissions are named.
- Preconditions and postconditions are explicit.
- States and allowed transitions are defined.
- Validation rules are testable.
- Exceptions have a defined behaviour.
- Audit events are specified.
- Notifications are specified.
- Sensitive data handling is defined.
- The API contract can represent every state.
- Tests cover the happy path, denial, conflict, and recovery.

These criteria are applied in Phase 3 (data model) and Phase 6 (module implementation). Under the consolidated six-phase roadmap (`docs/IMPLEMENTATION_ROADMAP.md` §2A), "Phase 3 (data model)" is consolidated **Phase 3 — Core System Architecture & Backend**, and "Phase 6 (module implementation)" is consolidated **Phase 4 — Workforce Modules & Frontend Development**.

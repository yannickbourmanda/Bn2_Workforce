# BN2 Workforce — Role and Permission Matrix

**Status:** Phase 2 deliverable / proposed model  
**Basis:** `docs/STAKEHOLDER_AND_USER_ROLES.md`, Phase 1 audit, and the Phase 2 brief.  
**Rule:** This is a proposed least-privilege model. It is not a confirmed BN2 SMART GROUP policy and must be approved before implementation.

---

## 1. Permission model

BN2 Workforce uses a layered authorization model:

```text
Effective access =
  Role assignment
  + Permission
  + Scope (self / team / department / legal entity / organisation)
  + Field-group access
  + Resource ownership or explicit grant
  + Workflow state
  − Separation-of-duties conflicts
```

All five positive dimensions must be satisfied. Any missing dimension results in denial.

### 1.1 Permission naming

```text
<resource>.<action>@<scope>
```

Examples:

- `employee.view@department`
- `employee.edit@organisation`
- `employee.compensation.view@organisation`
- `leave.approve@department`
- `document.view.confidential@department`
- `role.assign@organisation`
- `audit.view@organisation`

### 1.2 Scopes

| Code | Scope | Meaning |
|---|---|---|
| S | Self | The authenticated person's own record/requests |
| T | Team | Direct team or configured team membership |
| D | Department | Assigned department(s), including sub-departments if configured |
| E | Legal entity | All departments under one legal entity |
| O | Organisation | All entities and departments in the single organisation |

Scopes are **additive but bounded**: a department scope never includes another department; an organisation scope must be explicitly granted.

### 1.3 Decision rules

1. Deny by default.
2. A permission without a scope is invalid.
3. A role assignment without a scope is invalid, except self-service roles.
4. Field-level access is evaluated after record-level access.
5. Workflow state can block an otherwise permitted action (e.g., a closed leave request cannot be approved).
6. Separation-of-duties checks run last and can only deny, never grant.
7. A 403 is returned when record existence should not be disclosed; a 404 is used when even existence is sensitive.
8. The UI may hide unavailable actions, but the API always enforces the decision.

---

## 2. Role codes

| Code | Role |
|---|---|
| SA | Super Administrator |
| EX | Executive |
| HRM | HR Manager |
| ITA | IT Administrator |
| DM | Department Manager |
| TL | Team Leader |
| EMP | Employee |
| INT | Intern |

Legend for the matrix:

| Symbol | Meaning |
|---|---|
| M | Manage (create/edit/execute) within the stated scope |
| R | Read within the stated scope |
| A | Approve within the stated scope |
| S | Self-service only |
| C | Conditional: requires explicit grant, configuration, delegation, or feature enablement |
| — | No access by default |

A suffix such as `:O`, `:D`, `:T`, `:S` states the scope. Where a cell contains a qualifier in parentheses, the qualifier narrows the permission.

---

## 3. Functional permission matrix

The 21 actions below are the actions named in the Phase 2 brief, plus their scope.

| # | Action | SA | EX | HRM | ITA | DM | TL | EMP | INT |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | View employee records | R:O (basic/account only) | R:O (summary) | R:O (full) | R:O (account/basic only) | R:D (non-sensitive) | R:T (non-sensitive) | R:S | R:S (limited) |
| 2 | Create employees | — | — | M:O | — | C: request only | — | — | — |
| 3 | Edit employee records | — | — | M:O | — | C: approved change request, limited fields | — | C:S (contact fields, approval may apply) | C:S (contact fields, approval may apply) |
| 4 | Archive employee records | — | — | M:O (with offboarding closure) | — | — | — | — | — |
| 5 | View confidential documents | — | C:O (explicit grant) | R:O | C:O (IT/security documents only) | C:D (only documents shared with the department) | C:T (only documents shared with the team) | R:S (own, where permitted) | R:S (onboarding material only) |
| 6 | Upload documents | C:O (system/config docs) | — | M:O | C:O (IT/asset/security docs) | C:D (department documents only) | — | C:S (own requested documents) | C:S (own onboarding documents) |
| 7 | Manage departments | M:O (structural config) | R:O | M:O (HR structure) | — | R:D | R:T | — | — |
| 8 | Assign tasks | — | — | C:O | — | M:D | M:T | C:S (self-created personal task, if enabled) | C:S (self-created personal task, if enabled) |
| 9 | Review daily reports | — | R:O (aggregate/read-only) | R:O | — | R/A:D | R/A:T | R:S | R:S |
| 10 | Approve attendance corrections | — | — | A:O | — | A:D (not own) | C:A:T (if delegated) | — | — |
| 11 | Manage leave requests | — | — | M:O (policy/admin) | — | M:D (team administration) | C:M:T | S | S (if eligible) |
| 12 | Approve leave | — | — | A:O (not own) | — | A:D (not own) | C:A:T (if delegated, not own) | — | — |
| 13 | Manage assets | C:O (system config) | R:O (summary) | R:O | M:O | R:D | R:T | R:S | R:S |
| 14 | Initiate onboarding | — | — | M:O | — | C: request for department | — | — | — |
| 15 | Complete onboarding | — | — | M:O (HR tasks) | C:O (IT tasks) | C:D (department tasks) | C:T (team tasks) | C:S (own tasks) | C:S (own tasks) |
| 16 | Initiate offboarding | — | — | M:O | — | C: request for department | — | — | — |
| 17 | Revoke application access | M:O (security admin, with reason) | — | C: request only | M:O (execute) | — | — | — | — |
| 18 | Manage roles and permissions | M:O (catalogue; dual control for privileged roles) | C: approve privileged assignments | — | C: assign pre-approved non-privileged roles | — | — | — | — |
| 19 | View audit logs | R:O (security/admin) | C:O (summary only) | C:O (HR events only) | R:O (security/account events) | — | — | — | — |
| 20 | Access analytics | C:O (system metrics only) | R:O | R:O | C:O (security/asset metrics) | R:D | R:T | — | — |
| 21 | Configure organisation settings | M:O | C: approve sensitive settings | C:O (HR settings only) | C:O (technical/integration settings only) | — | — | — | — |

### 3.1 Notes on the matrix

- **Action 1 (view employee records):** "View employee" is not one permission. It is a bundle of field-group reads. See section 5.
- **Action 3 (edit employee records):** Department managers may submit a change request; they do not directly edit HR-owned fields.
- **Action 7 (manage departments):** Structural changes are high-impact. Proposed: HRM initiates, SA/Executive approves organisation-structure changes.
- **Action 10 (approve attendance):** HRM approval is for escalations and corrections outside manager scope. Managers cannot approve their own records.
- **Action 12 (approve leave):** HRM approval is for policy exceptions, HR-owned leave types, or escalations. Department managers approve their team. Team leaders only by delegation.
- **Action 17 (revoke access):** HRM requests revocation through offboarding; ITA executes and confirms. SA can execute security-driven revocation.
- **Action 18 (manage roles):** ITA can assign only roles in an approved, non-privileged bundle. Creating/altering the catalogue or granting privileged roles is SA responsibility with dual control.
- **Action 19 (view audit):** Access is filtered by event category. HRM sees HR events; ITA sees security/account events; SA sees all; Executive sees summaries, not raw sensitive payloads.
- **Action 20 (analytics):** Analytics are aggregate and scope-limited. Employees do not access organisational analytics.
- **Action 21 (settings):** Settings are partitioned: organisation identity, HR policy, security/integration, and notifications. Authority differs by partition.

---

## 4. Scope assignment rules

| Role | Default scope | Allowed additional scope | Scope assignment authority |
|---|---|---|---|
| SA | Organisation | None (already broad) | Dual control |
| EX | Organisation | Legal entity (optional) | Executive/board decision |
| HRM | Organisation or legal entity | Specific entities | Executive approval |
| ITA | Organisation | None | SA/Executive approval |
| DM | One or more departments | Sub-departments only | HRM/SA |
| TL | One or more teams | Teams within one department | DM/HRM |
| EMP | Self | None | Automatic with employment |
| INT | Self | None | Automatic with internship |

### 4.1 Scope constraints

1. A department manager cannot be scoped to a department they do not manage.
2. Scope assignments are date-bounded where temporary.
3. Scope changes are audited.
4. A user with multiple roles has the union of permissions, still bounded by each assignment's scope and field rules.
5. An organisation-scope HRM can see all employees; a legal-entity-scope HRM sees only that entity.
6. Cross-entity managers are possible only with an explicit multi-entity scope.

---

## 5. Field-level access matrix

Field groups are independent permissions. Record-level access does not imply field-level access.

Legend: `M` manage, `R` read, `K` masked/partially visible, `—` none, `C` conditional and audited.

| Field group | SA | EX | HRM | ITA | DM | TL | EMP | INT |
|---|---|---|---|---|---|---|---|---|
| Legal name | R:O | R:O | M:O | R:O | R:D | R:T | R:S | R:S |
| Work email / work phone | R:O | R:O | M:O | R:O | R:D | R:T | R:S | R:S |
| Personal email / personal phone | — | — | M:O | — | — | — | M:S | M:S |
| Home address | — | — | M:O | — | — | — | M:S | M:S |
| Date of birth | — | — | M:O | — | — | — | K:S | K:S |
| Employment type / status | R:O | R:O | M:O | R:O | R:D | R:T | R:S | R:S |
| Job title / department / manager | R:O | R:O | M:O | R:O | R:D | R:T | R:S | R:S |
| Contract metadata (dates, type) | — | C:O (summary) | M:O | — | — | — | R:S | R:S |
| Compensation / salary | — | C:O (aggregate only by default) | M:O | — | — | — | R:S (own) | R:S (own stipend) |
| National ID / passport number | — | — | M:O | — | — | — | K:S | K:S |
| Bank account / IBAN | — | — | M:O | — | — | — | K:S | K:S |
| Emergency contact | — | — | M:O | — | C:D (emergency use only, audited) | C:T (emergency use only, audited) | M:S | M:S |
| Performance reviews | — | C:O (summary) | M:O | — | R:D (own team) | R:T (own team) | R:S (released only) | R:S (released only) |
| Attendance records | — | R:O (aggregate) | M:O | — | R/A:D | R/A:T | R:S | R:S |
| Leave records | — | R:O (aggregate) | M:O | — | R/A:D | C:R/A:T | R:S | R:S (if eligible) |
| Asset assignments | R:O (config) | R:O (summary) | R:O | M:O | R:D | R:T | R:S | R:S |
| Security/audit metadata | R:O | C:O (summary) | C:O (HR events) | R:O | — | — | — | — |

### 5.1 Masking rules

- National ID, passport, bank account, and IBAN are masked by default even for the subject (`K`).
- Revealing a masked value requires a separate, audited `reveal` action.
- Compensation is not masked for HRM within scope, but export requires additional permission and audit.
- Emergency contacts are visible to the subject and HRM; manager access is exceptional and audited.
- Medical information, if ever collected, is a separate restricted store with no manager access.

### 5.2 Purpose limitation

Field access must have a stated purpose:

| Access | Permitted purpose |
|---|---|
| Manager viewing team roster | Work coordination, emergency contact only if justified |
| ITA viewing legal name/work email | Account provisioning |
| HRM viewing compensation | Employment administration, payroll preparation |
| Executive viewing aggregates | Strategic planning |
| Employee viewing own record | Self-service and correction |

Access for curiosity, performance ranking, or unrelated monitoring is prohibited by policy and must be technically constrained where feasible.

---

## 6. Document classification matrix

| Classification | SA | EX | HRM | ITA | DM | TL | EMP | INT |
|---|---|---|---|---|---|---|---|---|
| Public | R | R | R | R | R | R | R | R |
| Internal | R | R | R/M | R/M (IT docs) | R:D | R:T | R:S (assigned) | R:S (assigned) |
| Confidential | — | C (explicit) | M:O | C (security/asset only) | C:D (explicitly shared) | — | R:S (own) | — |
| Highly Confidential | — | C (explicit, time-bound) | M:O | — | — | — | K:S (own ID/bank) | K:S (own ID/bank) |

Rules:

1. Classification is mandatory on upload.
2. A document inherits the highest classification of its content; it can be raised, not silently lowered.
3. Explicit grants create a `DocumentAccessGrant` with grantor, grantee, permission, expiry, and reason.
4. Highly confidential grants require a second approver.
5. Download and preview are separate permissions.
6. Every access to confidential/highly confidential documents is audited.
7. Public documents may be accessed without authentication only if the product explicitly supports a public area; the default is authenticated internal access.

---

## 7. Approval authority matrix

| Approval | First approver | Second approver / escalation | Self-approval | Delegation |
|---|---|---|---|---|
| Leave request | DM or TL (if delegated) | HRM for policy exceptions | Prohibited | Allowed, date-bounded |
| Attendance correction | DM or TL (if delegated) | HRM escalation | Prohibited | Allowed, date-bounded |
| Employee record change (non-sensitive) | HRM | — | Prohibited for own record | Not applicable |
| Compensation change | HRM proposes | Executive or second authorised approver | Prohibited | Not applicable |
| Role assignment (non-privileged) | ITA or SA | — | Prohibited | Not applicable |
| Privileged role assignment (SA, HRM, ITA, EX) | SA/EX proposes | Second approver (SA/EX) | Prohibited | Not applicable |
| Offboarding archive | HRM confirms | ITA confirms access revocation | Prohibited | Not applicable |
| Highly confidential document access grant | HRM/document owner | Second authorised approver | Prohibited | Not applicable |
| Bulk export of confidential data | HRM/ITA with permission | Executive/SA approval if highly confidential | Prohibited | Not applicable |
| Break-glass access | Requester with reason | Automatic alert; post-hoc review | Prohibited for self-elevation | Not applicable |

### 7.1 Approval rules

- An approver must hold the approval permission at the correct scope.
- The approver must not be the requester, the subject, or a direct beneficiary.
- If the configured approver is unavailable, delegation or escalation applies.
- Rejection requires a reason that is visible to the requester, without exposing unrelated sensitive data.
- Approval decisions are immutable records; changing a decision creates a new event.
- Approval of one request cannot imply approval of another (no blanket approvals unless explicitly configured).

---

## 8. Separation-of-duties enforcement

| ID | Conflict | Enforcement |
|---|---|---|
| SOD-01 | User approves own leave/attendance/change | Hard deny; actor ≠ subject and actor ≠ requester |
| SOD-02 | HRM grants application roles | Hard deny unless separately assigned a role-admin permission; dual control for privileged roles |
| SOD-03 | ITA edits HR records or compensation | Hard deny by field permissions |
| SOD-04 | SA reads compensation/ID documents by default | Hard deny unless an explicit, time-bound grant exists |
| SOD-05 | User grants self a role/permission | Hard deny |
| SOD-06 | Single person changes compensation | Require second approver |
| SOD-07 | Single person archives offboarding without revocation confirmation | Require HR + IT confirmations |
| SOD-08 | Single person grants highly confidential document access | Require second approver |
| SOD-09 | Manager approves their own team's exception while being the subject | Hard deny |
| SOD-10 | Break-glass used without reason or review | Reject request; alert; mandatory review |

### 8.1 Conflict evaluation

Conflicts are evaluated **per action**, using:

- Actor identity.
- Subject identity.
- Requester identity.
- Role assignment and scope.
- Whether the action grants or elevates access.
- Whether the action changes compensation, identity, or security state.

The system must not rely on job titles or department names to infer conflicts.

---

## 9. Delegation model

```text
Delegation {
  delegator,
  delegate,
  permission_set (subset of delegator's permissions),
  scope (subset of delegator's scope),
  starts_at,
  ends_at,
  reason,
  status (scheduled | active | expired | revoked)
}
```

Rules:

1. Delegate cannot be the delegator.
2. Delegated permissions cannot exceed the delegator's effective permissions.
3. Delegated scope cannot exceed the delegator's scope.
4. Delegation is date-bounded.
5. Delegation does not transfer field access to compensation, identity documents, or medical data.
6. Delegated approvals record both identities.
7. Delegation can be revoked early; revocation is audited.
8. Delegation chains are not allowed by default (a delegate cannot re-delegate).

---

## 10. Enforcement requirements

| ID | Requirement | Priority |
|---|---|---|
| PERM-001 | Every API endpoint declares required permission(s) and scope. | Must |
| PERM-002 | Deny by default; missing permission means 403 (or 404 where existence is sensitive). | Must |
| PERM-003 | Field-level permissions are enforced in serializers/selectors, never only in the UI. | Must |
| PERM-004 | Scope is evaluated server-side from the role assignment, never from client-supplied parameters. | Must |
| PERM-005 | Separation-of-duties checks run server-side before mutation. | Must |
| PERM-006 | Permission changes take effect within the same session or force re-authentication. | Must |
| PERM-007 | Every permission decision for sensitive data is auditable. | Must |
| PERM-008 | Role and permission catalogues are versioned and migration-safe. | Should |
| PERM-009 | A permission simulator/test endpoint is available to administrators in non-production. | Could |
| PERM-010 | Automated tests cover the full role × action × scope matrix. | Must |

---

## 11. Test cases for the permission model

These are acceptance tests for Phase 3/5 implementation:

1. HRM at organisation scope can view compensation; HRM at legal-entity scope cannot view another entity's compensation.
2. DM can view team leave but not team compensation.
3. TL with delegation can approve leave; without delegation, cannot.
4. EMP can view own masked ID but cannot reveal it without a permitted reveal action.
5. SA cannot read compensation unless explicitly granted.
6. ITA can suspend an account but cannot edit an employee's job title.
7. A manager cannot approve their own leave even if they hold HRM.
8. A second approver is required for a compensation change.
9. Offboarding cannot be archived until IT confirms revocation.
10. A revoked role loses access on the next request, not at the next login.
11. Cross-department access is denied by scope.
12. A 403 does not leak whether a record exists.
13. Document access grants expire and are audited.
14. Break-glass access expires automatically and triggers an alert.
15. A user cannot elevate their own role.

---

## 12. Open permission questions

1. Should HRM be organisation-wide by default, or entity-scoped?
2. Is a separate Finance role required for compensation approval?
3. Should executives have standing access to individual compensation, or only aggregate/approved reports?
4. Should managers see emergency contacts? (Proposed: exceptional, audited.)
5. Should employees see their own performance reviews before or after sign-off?
6. Should team leaders have default approval authority or only delegation?
7. Is a read-only Auditor role required?
8. What is the maximum break-glass duration and who reviews it?
9. Should document access grants be time-limited by default?
10. Who owns the role catalogue: SA, HRM, or a joint governance group?

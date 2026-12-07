# BN2 Workforce — Stakeholders and User Roles

**Status:** Phase 2 deliverable  
**Basis:** Phase 1 audit (`docs/FRONTEND_AUDIT.md`), Phase 1 architecture (`docs/FRONTEND_ARCHITECTURE.md`), and the Phase 2 product brief.  
**Caveat:** BN2 Workforce is an independent product initiative. The roles below are **proposed product roles**, not confirmed BN2 SMART GROUP job titles, delegations, or policies. They require approval before implementation.

---

## 1. Purpose

This document defines:

- Who has an interest in the product.
- The personas the product must serve.
- The eight proposed application roles.
- How roles differ from employment types and job positions.
- The authority domains behind each role.
- Separation-of-duties principles.
- Delegation and privileged-access rules.
- Governance questions that must be answered before Phase 3.

The permission mechanics are in `docs/ROLE_PERMISSION_MATRIX.md`. Functional requirements are in `docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md`.

---

## 2. Stakeholder map

### 2.1 Internal stakeholders

| Stakeholder | Interest | Influence | Engagement |
|---|---|---|---|
| Product owner / initiative lead | Product direction, scope, prioritisation | High | Approves SRS and phase gates |
| Executive sponsor (proposed CEO/Executive) | Workforce visibility, risk, cost, compliance | High | Approves scope, sensitive-data access, analytics |
| HR leadership | Employee lifecycle, records, leave, onboarding/offboarding | High | Defines HR rules, validates workflows, approves data classification |
| IT / security | Accounts, access, integrations, audit, incident response | High | Defines identity strategy, revocation, security controls |
| Department managers | Team tasks, attendance, leave approvals, performance context | Medium–High | Validate manager workflows and scoped visibility |
| Employees and interns | Self-service, clarity, privacy, fair treatment | Medium | Usability and privacy validation |
| Legal / privacy adviser | Retention, lawful processing, cross-border data, contracts | Medium | Reviews data classification and retention |
| Finance (if in scope) | Compensation approvals, asset cost, headcount | Medium | Confirms whether compensation/budget fields are required |
| Engineering team | Buildability, maintainability, operability | High | Owns technical feasibility and estimates |

### 2.2 External stakeholders (not assumed to exist)

| Stakeholder | Interest | Status |
|---|---|---|
| Identity provider administrators (Google Workspace, Microsoft Entra ID, Okta) | SSO, provisioning, deprovisioning | **Not confirmed.** No tenant, consent, or integration exists. |
| Email delivery provider | Transactional notifications and password reset | To be selected; not assumed. |
| Object storage provider | Private document storage | To be selected; not assumed. |
| Payroll provider | Salary and payslip data | **Out of scope** unless separately commissioned. |
| Background-check provider | Pre-employment screening | **Out of scope** initially. |
| E-signature provider | Legally binding signatures | **Out of scope** unless a provider is authorised. |
| Regulators / works councils | Employment data, retention, consultation | Jurisdiction-dependent; **not confirmed**. |

### 2.3 Stakeholder conflicts to manage

- Executives want broad visibility; employees and privacy principles require minimisation.
- IT needs account data; HR owns employment data. Neither should automatically receive the other's sensitive fields.
- Managers need operational context; they do not automatically need compensation, identity documents, medical details, or exit reasons.
- HR needs records to administer employment; HR does not automatically need application-administration rights.
- Security needs audit visibility; audit logs themselves contain sensitive metadata.

These conflicts are resolved through **scoped permissions, field-level access, purpose limitation, and separation of duties**, not through a single "admin" role.

---

## 3. Personas

Personas describe representative users. They are fictional and do not represent real BN2 SMART GROUP staff.

### P1 — Salma, Super Administrator

- **Context:** Application owner/operator with platform-administration responsibility.
- **Goals:** Keep the platform configured, roles correct, integrations healthy, audit trustworthy.
- **Needs:** Role catalogue, configuration, security events, break-glass controls, safe bulk operations.
- **Pain:** Being treated as an all-powerful superuser who can read salaries or medical records.
- **Success:** Can administer the platform without seeing unnecessary HR data; every privileged action is auditable.
- **Key tasks:** Manage role catalogue, configure settings, investigate access issues, review audit/security events, manage integrations.

### P2 — Karim, Executive

- **Context:** CEO or executive responsible for workforce strategy.
- **Goals:** Understand headcount, attrition, hiring, attendance trends, and organisational risk.
- **Needs:** Organisation-wide aggregates, drill-down within permission, exportable board reports.
- **Pain:** Raw operational detail and sensitive records obscure decision-making.
- **Success:** Sees trustworthy aggregates with definitions and freshness, without accessing individual compensation or identity documents by default.
- **Key tasks:** View dashboard and analytics, review trend reports, approve executive-level exceptions when explicitly delegated.

### P3 — Nadia, HR Manager

- **Context:** Owns HR administration and policy execution.
- **Goals:** Maintain accurate employee records, run onboarding/offboarding, manage leave policy, keep documents compliant.
- **Needs:** Full HR records within lawful basis, workflows, reminders, document versioning, retention controls.
- **Pain:** Manual spreadsheets, inconsistent data, unclear approval ownership.
- **Success:** Lifecycle workflows complete on time; sensitive fields are controlled and audited.
- **Key tasks:** Create/edit employees, initiate onboarding/offboarding, manage documents, configure leave types, approve HR exceptions, view HR analytics.

### P4 — Yassine, IT Administrator

- **Context:** Manages accounts, devices, and access.
- **Goals:** Provision and revoke access promptly, keep asset inventory accurate, investigate security events.
- **Needs:** Account status, role assignment (within policy), asset allocation, revocation workflow, audit access.
- **Pain:** Being asked to edit HR records or approve leave; unclear authority boundaries.
- **Success:** Can act on access and assets without exposure to compensation or medical data.
- **Key tasks:** Create/suspend application accounts, assign approved roles, allocate/return assets, execute revocations, review security audit events.

### P5 — Omar, Department Manager

- **Context:** Manages a department or function.
- **Goals:** Assign work, review reports, approve team leave and attendance corrections, onboard new team members.
- **Needs:** Team roster, tasks, reports, leave queue, attendance summary, onboarding checklist visibility.
- **Pain:** Inconsistent data and unclear approval authority; access to data they do not need.
- **Success:** Can manage the team within department scope; cannot see compensation, identity documents, or other departments.
- **Key tasks:** Assign tasks, review daily reports, approve team leave/attendance, request onboarding/offboarding, view department analytics.

### P6 — Leila, Team Leader

- **Context:** First-line lead with narrower authority than a department manager.
- **Goals:** Coordinate daily work, review reports, flag issues.
- **Needs:** Team task board, report review, limited approval authority if delegated.
- **Pain:** Being given department-wide visibility or HR authority by accident.
- **Success:** Sees only their team; approvals only where explicitly configured.
- **Key tasks:** Assign tasks, review reports, provide feedback, request corrections/escalations.

### P7 — Amira, Employee

- **Context:** Permanent or fixed-term employee.
- **Goals:** Complete work, submit reports, request leave, update personal details, access own documents.
- **Needs:** Self-service workspace, clear statuses, privacy, mobile access.
- **Pain:** Repeating data, unclear approval status, invasive monitoring.
- **Success:** Can complete self-service tasks without contacting HR; sees only their own sensitive data.
- **Key tasks:** Check in/out, submit daily reports, request leave, upload requested documents, view own profile/assets, manage sessions.

### P8 — Tariq, Intern

- **Context:** Intern or trainee with a time-bound arrangement.
- **Goals:** Complete onboarding, submit reports, request leave where permitted, access learning/working documents.
- **Needs:** Clear onboarding checklist, restricted document access, supervisor feedback.
- **Pain:** Being treated as a full employee for confidential data, or as an outsider for basic workflows.
- **Success:** Has the self-service capabilities needed for the internship and no unnecessary access.
- **Key tasks:** Complete onboarding tasks, check in/out if applicable, submit reports, view own records, request leave if policy allows.

---

## 4. Proposed roles

### 4.1 Role list

| Code | Role | Authority domain | Default scope | Default exclusions |
|---|---|---|---|---|
| SA | Super Administrator | Application/platform administration | Organisation | HR records beyond basic directory/account data; compensation; identity documents; leave approval |
| EX | Executive | Strategic oversight | Organisation | Routine record editing; compensation detail by default; identity documents; operational approvals unless delegated |
| HRM | HR Manager | HR administration | Organisation (or legal entity, configurable) | Application role catalogue; infrastructure; security configuration; leave approval for own requests |
| ITA | IT Administrator | Identity/account and asset operations | Organisation | HR record editing; compensation; leave approval; role-catalogue design |
| DM | Department Manager | Department management | Assigned department(s) | Other departments; compensation; identity documents; application administration |
| TL | Team Leader | Team coordination | Assigned team(s) | Department-wide data; HR record editing; compensation; role management |
| EMP | Employee | Self-service | Self | Other employees' sensitive data; management actions |
| INT | Intern | Restricted self-service | Self | Confidential documents; approval authority; HR/application administration |

### 4.2 Role descriptions

#### SA — Super Administrator

**Purpose:** Operate the application safely.

**Can:**
- Manage organisation-level application settings.
- Manage the role and permission catalogue, subject to separation of duties.
- Configure integrations and feature flags.
- View security/audit events.
- Perform time-bound break-glass actions with reason and alerting.
- Manage sessions and force logout.

**Cannot by default:**
- Read compensation, national ID, bank details, medical information, or exit reasons.
- Edit employment records.
- Approve leave or attendance corrections.
- Grant themselves additional HR field access.

**Note:** If the same person must also perform HR work, they receive a **separate HR role assignment** with its own scope and audit trail. The system must not infer HR authority from Super Administrator status.

#### EX — Executive

**Purpose:** Strategic oversight and accountable decision-making.

**Can:**
- View organisation-wide aggregate dashboards and approved reports.
- View directory-level information.
- Receive explicitly granted access to confidential reports.
- Approve designated exceptions where a policy assigns executive approval.

**Cannot by default:**
- Edit employee records.
- View individual compensation, identity documents, medical data, or emergency contacts.
- Manage roles, accounts, or assets.
- Approve routine leave or attendance.

**Note:** Executive access to highly confidential data must be explicit, time-bounded where practical, and audited.

#### HRM — HR Manager

**Purpose:** Administer the employee lifecycle and HR records.

**Can:**
- Create, edit, and archive employee records within scope.
- Manage contracts, compensation, identity-document metadata, emergency contacts, and HR documents.
- Initiate and complete onboarding/offboarding.
- Configure leave types and policies within approved parameters.
- Approve HR exceptions and leave where configured.
- View HR analytics and HR-related audit events.

**Cannot by default:**
- Manage the application role catalogue or grant privileged application roles.
- Configure infrastructure, SSO, or security settings without IT/SA involvement.
- Approve their own leave, attendance, or employment changes.

#### ITA — IT Administrator

**Purpose:** Operate accounts, access, and assets.

**Can:**
- Create, suspend, and deactivate application accounts.
- Assign pre-approved, non-privileged role bundles within policy.
- Allocate and recover assets.
- Execute access revocations requested through offboarding or security workflows.
- View security/audit events and account metadata.

**Cannot by default:**
- Edit HR records, compensation, contracts, or identity documents.
- Approve leave or attendance.
- Design or grant privileged roles beyond the approved catalogue.
- Read HR documents unrelated to IT/security.

#### DM — Department Manager

**Purpose:** Manage a department's people and work.

**Can:**
- View non-sensitive team employee records.
- Assign tasks and review daily reports for the department.
- Approve team leave and attendance corrections within policy.
- Request onboarding/offboarding and view related checklists.
- View department analytics.
- Provide manager feedback.

**Cannot by default:**
- View compensation, identity documents, bank details, medical data, or exit reasons.
- Edit HR records beyond approved change requests.
- Approve their own requests.
- Manage roles, accounts, or organisation settings.

#### TL — Team Leader

**Purpose:** Coordinate a team's daily work.

**Can:**
- View team member basic/employment information needed for coordination.
- Assign tasks and review reports for the team.
- Provide feedback.
- Approve leave/attendance only if explicitly delegated and configured.

**Cannot by default:**
- View other teams or the whole department.
- Edit HR records, compensation, documents, or roles.
- Initiate offboarding or revoke access.

#### EMP — Employee

**Purpose:** Self-service and contributing work.

**Can:**
- View and update permitted own profile fields.
- Check in/out, request attendance corrections, submit reports.
- Request leave and view own balances.
- View own documents, assets, and access status.
- Manage own sessions and notification preferences.

**Cannot:**
- View other employees' sensitive records.
- Approve any request, including their own.
- Manage roles, accounts, assets, or organisation settings.

#### INT — Intern

**Purpose:** Restricted self-service for a time-bound arrangement.

**Can:**
- Complete assigned onboarding tasks.
- Check in/out and submit reports if the arrangement requires it.
- View own basic records and assigned documents.
- Request leave only if the applicable policy permits.

**Cannot:**
- Access confidential/highly confidential documents beyond explicitly assigned onboarding material.
- Approve requests.
- View other interns' or employees' records.
- Access HR, IT, or administrative functions.

**Important:** "Intern" is an **application role profile**, not an employment type. Employment type (`intern`, `permanent`, `fixed_term`, `part_time`, `contractor`) is a separate attribute. An intern may be assigned the INT role; a contractor may use EMP with a restricted document policy.

---

## 5. Role vs employment type vs position

These are three different concepts and must not be conflated:

| Concept | Example | Determines |
|---|---|---|
| Application role | HRM, DM, EMP, INT | What the user can do in the product |
| Employment type | Permanent, fixed-term, part-time, intern, contractor | Contract terms, eligibility rules, onboarding template, leave policy |
| Job position/title | Software Engineer, HR Officer, Finance Analyst | Organisational reporting and display; not authorization by itself |

**Rule:** A job title never grants access. A department never grants access by itself. Access comes from assigned roles, scope, and explicit grants.

**Example:** A "Head of Finance" title does not automatically grant compensation access. That requires an authorised HR/Finance role assignment and approval.

---

## 6. Authority domains

The permission model separates six authority domains. A person may hold more than one, but each is granted explicitly.

| Domain | Description | Typical roles | Must not imply |
|---|---|---|---|
| Application administration | Configuration, role catalogue, integrations, security settings | SA | HR data access |
| HR authority | Employee records, contracts, compensation, HR documents, lifecycle | HRM | Application role administration |
| IT authority | Accounts, access execution, assets, security events | ITA | HR record editing or leave approval |
| Department management | Team work, reports, leave/attendance approvals | DM, TL | Organisation-wide visibility or HR data |
| Executive visibility | Aggregates and approved reports | EX | Operational editing or routine approvals |
| Self-service | Own records and requests | EMP, INT | Any authority over others |

### 6.1 Least-privilege rules

1. Every role starts with the minimum permissions required for its purpose.
2. Sensitive field groups are separate permissions, not bundled with "view employee".
3. Scope is explicit: self, team, department, legal entity, or organisation.
4. A permission granted at organisation scope must be justified and reviewed.
5. No role receives "all permissions" implicitly.
6. Super Administrator is not a superuser over HR data.
7. Access is denied by default; absence of a permission means denial.
8. Permissions are enforced server-side; UI hiding is not enforcement.

---

## 7. Separation of duties

### 7.1 Mandatory conflicts

The following combinations must be prevented or require a second approver:

| Conflict | Rule |
|---|---|
| Self-approval | A user cannot approve their own leave, attendance correction, employment change, compensation change, or role change. |
| HR record + application admin | The same assignment must not let one person both edit HR records and grant application roles without a second approver. |
| Compensation change | The proposer cannot be the sole approver. Requires a second authorised approver. |
| Role escalation | A user cannot grant themselves a role or permission they do not already hold, nor approve their own elevation. |
| Offboarding archive | Archival requires HR confirmation and IT confirmation that access was revoked. |
| Highly confidential document grant | Requires the document owner/HRM and a second authorised approver. |
| Break-glass | Time-bound, reason required, alerts sent, post-incident review. |
| Audit access | A person who can modify a record should not be the only person able to review its audit trail where avoidable. |

### 7.2 Practical handling when staff are few

At ~100 employees, one person may legitimately hold multiple roles (e.g., HR Manager who is also a Department Manager). The system must:

- Allow multiple role assignments.
- Evaluate conflicts **per action**, not by banning role combinations outright.
- Block self-approval even when the person holds an approval role.
- Require a second approver for privileged changes where configured.
- Record the acting role/scope in the audit event.

**Do not** solve separation of duties by creating one omnipotent administrator.

### 7.3 Delegation

- A manager may delegate approval authority for a defined date range.
- Delegation cannot be to self.
- Delegation cannot exceed the delegator's own scope.
- Delegated actions record both the delegate and the original authority.
- Delegation expires automatically and is audited.
- Delegation does not transfer HR record access.

### 7.4 Break-glass access

Break-glass is for genuine incidents (e.g., account lockout during a security event), not convenience.

- Requires a stated reason.
- Time-bound (proposed default: 60 minutes; configurable).
- Grants only the minimum named permission.
- Sends an alert to security/leadership.
- Is fully audited.
- Is reviewed after use.
- Cannot be used to read compensation or identity documents unless explicitly authorised for the incident.

---

## 8. Role assignment governance

| Assignment | Who requests | Who approves | Notes |
|---|---|---|---|
| EMP / INT | HRM or ITA | HRM or SA (configurable) | Tied to employment; removed on offboarding |
| DM / TL | HRM or EX | SA or EX | Scope must be named (department/team) |
| HRM | EX | Second executive/SA | High-impact HR authority |
| ITA | SA or EX | Second approver | Security-sensitive |
| SA | Existing SA/EX | Second approver | Dual control; never self-approved |
| Temporary delegation | Manager | Their manager or HRM | Date-bounded |
| Break-glass | SA/ITA | Automatic with alert, post-review | Time-bound |

### 8.1 Role review

- Privileged roles (SA, HRM, ITA, EX) should be reviewed at least quarterly.
- Role assignments should have an optional expiry date.
- Offboarding must remove all role assignments and sessions.
- Dormant accounts should be flagged after a configurable period.
- Access reviews are a **Should** for the initial release and a **Must** before scaling beyond the initial organisation.

---

## 9. Role-related product requirements

These summarise requirements detailed in the SRS:

- IAM-001: Application accounts are separate from employment records.
- IAM-002: Roles are assignable with explicit scope.
- IAM-004: Least privilege and deny-by-default.
- IAM-005: Super Administrator has no automatic HR field access.
- IAM-006: Separation of duties is enforced.
- IAM-007: Privileged role changes require a second approver.
- IAM-012: Break-glass access is time-bound and audited.
- IAM-015: No self-escalation.
- EMP-011: Profile visibility is field-level.
- AUTH-012: Sessions are invalidated when roles change or access is revoked.

---

## 10. Open role questions

These require product/company decisions and are recorded in `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md`:

1. Are the eight proposed roles sufficient, or is a separate Recruiter, Finance, or Auditor role required?
2. Should HR authority be organisation-wide or split by legal entity/country?
3. Who is the second approver for compensation and privileged role changes? (Executive, another HRM, Finance?)
4. Are department managers allowed to request (but not execute) employee record changes?
5. Should team leaders have any approval authority by default, or only when delegated?
6. Should employees see their own performance reviews before or after manager sign-off?
7. Is an external auditor role needed, with read-only access to a defined evidence set?
8. Are works councils or employee representatives involved in monitoring/attendance decisions?
9. What is the policy for shared or generic accounts? (Recommended: prohibit.)
10. What is the maximum acceptable break-glass duration?

Until these are answered, the proposed defaults in this document apply and are marked as proposals, not company policy.

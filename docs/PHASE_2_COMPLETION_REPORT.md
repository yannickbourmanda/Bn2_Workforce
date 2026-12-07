# BN2 Workforce — Phase 2 Completion Report

**Phase:** 2 — Requirements and Domain Model  
**Status:** Complete; awaiting review and approval  
**Scope of this phase:** Requirements, roles, permissions, workflows, domain model, ERD, non-functional targets, assumptions, and screen mapping.  
**Implementation status:** No product code, Django models, migrations, dependencies, tests, or integrations were created in this phase.

---

## 1. Executive summary

Phase 2 turns the Phase 1 audit into an implementation-ready specification. It defines:

- What the product must do, for whom, and under which rules.
- A least-privilege role and permission model with scoped authority and separation of duties.
- End-to-end business workflows with states, approvals, exceptions, and audit obligations.
- A conceptual domain model and preliminary ERD.
- Measurable (but non-contractual) non-functional targets.
- Explicit assumptions and unresolved business decisions.
- A complete mapping of all 23 designed screens, plus explicit handling of every navigation destination that has no designed screen.

All Phase 2 acceptance criteria are met **as documentation**. Nothing in this report claims that the product is implemented or tested.

---

## 2. Documents created

| # | Document | Purpose | Size (bytes) |
|---:|---|---|---:|
| 1 | `docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md` | Functional requirements with IDs, priority, roles, preconditions, acceptance criteria, dependencies | 72,377 |
| 2 | `docs/STAKEHOLDER_AND_USER_ROLES.md` | Stakeholders, personas, eight roles, authority domains, separation of duties | 23,487 |
| 3 | `docs/ROLE_PERMISSION_MATRIX.md` | Layered permission model, 21-action matrix, field/classification/approval rules | 19,872 |
| 4 | `docs/BUSINESS_WORKFLOWS.md` | Lifecycle, attendance, tasks, leave, documents, identity, onboarding/offboarding, recruitment, assets, archiving | 30,201 |
| 5 | `docs/DOMAIN_MODEL.md` | Entities, responsibilities, relationships, ownership, lifecycle, invariants, state vocabularies | 29,999 |
| 6 | `docs/ERD.md` | Three Mermaid ERDs, relationship catalogues, logical constraints, index candidates | 31,697 |
| 7 | `docs/NON_FUNCTIONAL_REQUIREMENTS.md` | Measurable security, performance, availability, accessibility, privacy, and operational targets | 20,272 |
| 8 | `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md` | Assumptions, identity options, 32 open questions, risk register, decision log | 23,118 |
| 9 | `docs/SCREEN_REQUIREMENTS_MAPPING.md` | All 23 screens mapped to data, actions, permissions, validation, and states; unrepresented destinations addressed | 40,711 |
| 10 | `docs/PHASE_2_COMPLETION_REPORT.md` | This report | — |

Phase 1 documents remain unchanged and available for cross-reference: `FRONTEND_AUDIT.md`, `TECHNICAL_DEBT.md`, `DESIGN_TOKENS.md`, `COMPONENT_ARCHITECTURE.md`, `FRONTEND_ARCHITECTURE.md`, `IMPLEMENTATION_ROADMAP.md`.

---

## 3. Requirement inventory

### 3.1 Totals

| Metric | Value |
|---|---:|
| Total requirements (including explicit exclusions) | 208 |
| Functional requirements (excluding `OUT`) | 193 |
| Explicit exclusions (`OUT`, priority `Won't`) | 15 |
| Duplicate requirement IDs | 0 |
| Must | 140 |
| Should | 46 |
| Could | 7 |
| Won't | 15 |
| Must + Should | 186 |

### 3.2 By module

| Module | Requirements | Must | Should | Could | Won't |
|---|---:|---:|---:|---:|---:|
| GEN — cross-cutting | 12 | 10 | 2 | 0 | 0 |
| ORG — organisation | 10 | 7 | 2 | 1 | 0 |
| AUTH — authentication | 14 | 11 | 2 | 1 | 0 |
| IAM — identity and access | 15 | 12 | 2 | 1 | 0 |
| EMP — employee records | 18 | 13 | 5 | 0 | 0 |
| ONB — onboarding | 11 | 7 | 4 | 0 | 0 |
| OFF — offboarding | 10 | 7 | 2 | 1 | 0 |
| ATT — attendance | 16 | 13 | 3 | 0 | 0 |
| TASK — tasks and reports | 13 | 7 | 6 | 0 | 0 |
| LEAVE — leave and requests | 14 | 10 | 4 | 0 | 0 |
| DOC — documents and records | 15 | 12 | 2 | 1 | 0 |
| AST — assets | 9 | 8 | 1 | 0 | 0 |
| REC — recruitment | 9 | 7 | 2 | 0 | 0 |
| ANA — analytics and reporting | 8 | 4 | 4 | 0 | 0 |
| AUD — audit | 8 | 6 | 2 | 0 | 0 |
| NOTIF — notifications | 5 | 1 | 3 | 1 | 0 |
| SET — settings and configuration | 6 | 5 | 0 | 1 | 0 |
| OUT — explicit exclusions | 15 | 0 | 0 | 0 | 15 |

### 3.3 Status codes

| Status | Meaning | Count |
|---|---|---:|
| C | Confirmed by the Phase 2 brief or accepted Phase 1 scope | 13 |
| P | Proposed by this specification | 182 |
| A | Assumption-dependent; requires a business/legal decision | 13 |

Status `C` does not mean "approved company policy." It means the requirement follows directly from the stated brief or accepted scope. All policy, legal, and retention values remain configuration-dependent.

### 3.4 Requirement quality check

| Check | Result |
|---|---|
| Every requirement has a unique ID | Pass |
| Every requirement has a priority from `Must/Should/Could/Won't` | Pass |
| Every functional requirement names at least one primary role or `SYS` | Pass |
| Every requirement has expected behaviour and acceptance criteria | Pass |
| Every requirement has a dependency field (or explicit `—`) | Pass |
| Confirmed, proposed, assumed, and unresolved items are separated | Pass |
| No assumption is presented as confirmed company policy | Pass |

---

## 4. Roles and authority

### 4.1 Roles evaluated

| Code | Role | Primary authority |
|---|---|---|
| SA | Super Administrator | Application configuration, role catalogue, security settings; **no automatic HR/compensation access** |
| EX | CEO / Executive | Organisation-wide aggregate insight; approval authority where configured |
| HRM | HR Manager | Employment records, onboarding/offboarding, leave policy, documents; **no application role administration** |
| ITA | IT Administrator | Accounts, sessions, assets, integration configuration; **no HR record editing or leave approval** |
| DM | Department Manager | Department-scoped employees, tasks, attendance, leave approvals |
| TL | Team Leader | Team-scoped operational actions; approval only where delegated |
| EMP | Employee | Self-service; own data, tasks, attendance, leave, documents |
| INT | Intern | Self-service with restricted access and supervised scope |

### 4.2 Permission model

The model layers:

1. **RBAC** — named roles.
2. **Explicit scope** — self, team, department, legal entity, organisation.
3. **Field-group access** — sensitive fields are separately controlled.
4. **Ownership or explicit grant** — for documents and exceptional access.
5. **Workflow state** — approval rights depend on request state.
6. **Separation-of-duties constraints** — subtractive, never additive.

All 21 actions named in the Phase 2 brief are covered. The matrix supports scoped permissions and denies by default.

### 4.3 Separation of duties

Implemented as explicit rules:

- No self-approval of leave, attendance corrections, tasks, or reports.
- Super Administrator cannot read compensation or identity documents by default.
- IT Administrator cannot edit HR records, approve leave, or grant HR roles.
- HR Manager cannot administer the application role catalogue.
- Privileged role assignment requires a second approver.
- Compensation changes require a second approver.
- Offboarding archive requires HR and IT confirmation.
- Highly confidential document grants require a second approver.
- Break-glass access is time-bound, alerted, and reviewed.

---

## 5. Workflows documented

| # | Workflow | Key coverage |
|---:|---|---|
| 1 | Employee lifecycle | Recruitment → selection → offer → onboarding → active → leave/movement → offboarding → archived |
| 2 | Employee creation and identity | Validation, employee number, account separation, exceptions |
| 3 | Employment changes (mover) | Effective dating, approvals, access re-evaluation, invariants |
| 4 | Onboarding | Template tasks, owners, dependencies, activation, no-show |
| 5 | Active employment operations | Directory, profile, tasks, attendance, leave, documents, assets |
| 6 | Attendance | Check-in/out, breaks, modes, anomalies, corrections, DST/time zones, privacy limits |
| 7 | Tasks and daily reports | Assignment, status, evidence, review, reassignment, visibility |
| 8 | Leave and administrative requests | Submission, hierarchy, balance ledger, cancellation, privacy, exceptions |
| 9 | Documents | Upload, classification, versioning, access, acknowledgement, signatures, retention |
| 10 | Identity and access | Joiner, mover, leaver, revocation, break-glass, integration reality |
| 11 | Recruitment | Requisition, pipeline, interviews, offers, conversion, retention |
| 12 | Assets | Allocation, return, maintenance, loss, disposal |
| 13 | Approval, delegation, escalation | Approval record, rules, delegation bounds, escalation |
| 14 | Notification | Event/recipient matrix, sensitive-content rules |
| 15 | Retention and archival | Archive → retention → legal hold → approved purge |
| 16 | Global exception handling | Network, conflict, denial, expiry, duplicates, partial integration failure |

All workflows define actors, preconditions, states, transitions, exceptions, audit events, and invariants.

---

## 6. Domain model and ERD

### 6.1 Entity counts

| Category | Count |
|---|---:|
| Core entities | 20 |
| Supporting entities | 34 |
| Workflow records | 10 |
| Value objects | 13 |
| Audit/security records | 6 |

### 6.2 Core entities

Organisation, LegalEntity, Department, Location, JobTitle, Person, Employment, EmploymentAssignment, EmploymentStatusHistory, UserAccount, Role, Permission, RoleAssignment, Document, Asset, Task, LeaveRequest, Requisition, Candidate, AuditEvent.

### 6.3 Key modelling decisions

1. **Person ≠ Employment ≠ UserAccount.** Supports rehire, concurrent employments, and independent authentication lifecycle.
2. **Effective-dated EmploymentAssignment.** Department, location, title, manager, and type changes preserve history.
3. **Leave balance as an append-only ledger.** No mutable balance field.
4. **Documents have classification, immutable versions, and explicit grants.** Access is deny-by-default.
5. **Assets have assignment history separate from the asset.**
6. **ChecklistTask is reused for onboarding and offboarding** with a process type.
7. **AuditEvent is independent of resource lifecycle** and never cascade-deletes.
8. **Candidate data stays separate from employee data until conversion.**
9. **Organisation reference on top-level entities** without implementing multi-tenancy.
10. **No payroll, performance authoring, monitoring, or multi-tenancy entities.**

### 6.4 ERD coverage

Three diagrams cover:

- **ERD A:** Organisation, people, employment, access.
- **ERD B:** Onboarding, offboarding, attendance, tasks, leave.
- **ERD C:** Documents, assets, recruitment, audit.

Each includes a relationship catalogue and logical constraints. Index/uniqueness candidates are listed for Phase 3.

---

## 7. Screen coverage

| Metric | Result |
|---|---:|
| Designed screens | 23 |
| Screens mapped to requirements | 23 |
| Designed screens missing from the export | 0 |
| Navigation destinations without designed screens addressed | 17 |
| Design gaps identified as states/variants (not new screens) | 9 |
| Screens with data entry or workflow actions | 15 |
| Screens that are primarily read-only or analytics | 8 |

Every mapped screen includes intended users, purpose, required data, actions, permissions, validation, loading, empty, error, success, dependencies, and requirement IDs.

Unrepresented destinations are explicitly **merged, deferred, or recommended for a later design** — none is silently invented as a finished screen.

---

## 8. Critical decisions

| ID | Decision | Status |
|---|---|---|
| D-01 | Modular monolith, not microservices | Confirmed for planning |
| D-02 | Next.js App Router + React + TypeScript | Confirmed for planning |
| D-03 | Django + DRF + PostgreSQL; `/api/v1` | Confirmed for planning |
| D-04 | Session cookies + CSRF; no JWT in localStorage | Proposed |
| D-05 | Preserve Stitch design tokens exactly | Confirmed for planning |
| D-06 | 23-screen baseline | Confirmed for planning |
| D-07 | One organisation, multiple legal entities; no multi-tenancy | Proposed |
| D-08 | Application-managed accounts first; SSO/provisioning deferred behind flags | Proposed |
| D-09 | Staged hybrid identity architecture; app owns roles and sessions | Proposed |
| D-10 | No fake integrations or fake success states | Confirmed for planning |
| D-11 | Archive, never destructively delete, employment/audit history | Confirmed for planning |
| D-12 | UTC storage, local display with IANA zones | Confirmed for planning |
| D-13 | Demo data is fictional, labelled, environment-gated | Confirmed |
| D-14 | OpenAPI-generated frontend types | Proposed |
| D-15 | Explicit `Won't` list for payroll, performance, monitoring, multi-tenancy | Proposed |

---

## 9. Outstanding questions

Phase 3 is blocked by the first group unless an approved default is recorded.

### 9.1 Blocking or high-impact

| ID | Question | Proposed default |
|---|---|---|
| Q-01 | Are the eight roles sufficient, or is a Recruiter/Finance/Auditor role needed? | Eight roles; add only with a named use case |
| Q-02 | Is HR authority organisation-wide or split by legal entity? | Organisation-wide at launch; entity scope supported |
| Q-03 | Who is the second approver for compensation and privileged roles? | Executive or a second authorised HRM/SA |
| Q-04 | Is compensation in the initial release? | Included, highly restricted |
| Q-05 | Are performance reviews in scope? | Deferred |
| Q-06 | Which countries/legal entities are in scope at launch? | One entity/country until confirmed |
| Q-07 | What are the statutory leave and retention rules? | Configurable; no invented values |
| Q-08 | Is an identity provider authorised, and which one? | App-managed accounts |
| Q-10 | Is external provisioning authorised? | Manual with recorded intent |
| Q-19 | Are contractors a separate engagement type? | Employment type `contractor` |
| Q-20 | Can one person have concurrent employments? | Allowed with approval; not concurrent full-time |
| Q-21 | Are works councils/employee representatives involved? | No monitoring; confirm |
| Q-23 | What is the audit retention period? | 12 months engineering default, configurable |

The full list of 32 questions, with owners, blocking phases, and proposed defaults, is in `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md`.

---

## 10. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | Scope expands beyond 23 screens | High | High | Freeze scope; change control |
| R-02 | Legal/retention assumptions are wrong | Medium | High | Configurable policy; legal review |
| R-03 | IdP decision delays identity work | High | Medium | App accounts first; SSO flagged |
| R-04 | Sensitive HR data exposed | Medium | Critical | Field-level permissions; tests; audit |
| R-05 | Small team cannot deliver full scope | High | High | Must-first roadmap; defer Could/Won't |
| R-06 | Ambiguity causes rework | High | High | Sign-off gates; open-question log |
| R-07 | Prototype assumptions leak into production | Medium | High | Demo gating; no fake success |
| R-08 | Low adoption due to mistrust | Medium | High | Privacy-by-design; communication |
| R-11 | Retention purge deletes needed data | Low | Critical | Dry run; approval; legal hold |
| R-12 | Permission bug grants cross-scope access | Medium | Critical | Matrix tests; deny-by-default |
| R-18 | Time-zone/date bugs | Medium | High | UTC storage; DST tests |

The full register is in `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md` section 6.

---

## 11. Acceptance criteria status

| Phase 2 acceptance criterion | Status | Evidence |
|---|---|---|
| Every module has documented functional requirements and acceptance criteria | Met | SRS sections 6.1–6.17 |
| Roles and boundaries are clear | Met | `STAKEHOLDER_AND_USER_ROLES.md`, `ROLE_PERMISSION_MATRIX.md` |
| Lifecycle and attendance/leave rules are complete | Met | `BUSINESS_WORKFLOWS.md` sections 2–9 |
| Security and data classification are defined | Met | SRS GEN/AUD/DOC, `ROLE_PERMISSION_MATRIX.md` section 5, `DOMAIN_MODEL.md` section 10 |
| Integrations are explicit and not assumed | Met | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` section 4 |
| All 23 screens are mapped | Met | `SCREEN_REQUIREMENTS_MAPPING.md` sections 4.1–4.23 |
| Unrepresented navigation destinations are addressed | Met | `SCREEN_REQUIREMENTS_MAPPING.md` section 5 |
| Domain model and ERD are coherent | Met | `DOMAIN_MODEL.md`, `ERD.md` |
| Unresolved decisions are recorded | Met | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` sections 5–6 |
| No implementation has started | Met | No code, models, migrations, or dependencies created |

### 11.1 What was not done (and is not claimed)

- No tests were run.
- No application code was written.
- No Django models or migrations exist.
- No dependencies were installed.
- No integration was configured or verified.
- No legal or retention value was approved.
- No performance, accessibility, or security measurement was performed.

---

## 12. Recommended next phase

> **Revised 2026-12-06 during Phase 3 gate remediation.** Under the consolidated six-phase structure (`docs/IMPLEMENTATION_ROADMAP.md` §2A), the next phase is **Phase 3 — Core System Architecture & Backend**, which absorbs the former "Data model, permissions, and API contracts" scope. The content below is retained; read "Phase 3" through that consolidated definition.

**Proceed to Phase 3 — Core System Architecture & Backend** (formerly "Data model, permissions, and API contracts") only after Phase 2 approval.

Phase 3 should:

1. Resolve the blocking open questions (Q-01 to Q-10, plus Q-19 to Q-24).
2. Confirm the legal entity/country scope and retention approach.
3. Convert the conceptual model into database design and constraints.
4. Implement the permission evaluation rules and matrix tests.
5. Define the `/api/v1` contract and generate the OpenAPI schema.
6. Write ADRs for key decisions (keys, audit integrity, approvals, documents).
7. Not build UI screens beyond what Phase 3 needs for contract validation.

Phase 3 must not begin while role boundaries, compensation scope, or retention/leave approach remain undecided without an approved default.

---

## 13. Sign-off

| Reviewer | Area | Status |
|---|---|---|
| Product owner | Scope, priorities, acceptance | Pending |
| HR lead | Employment, leave, documents, privacy | Pending |
| IT/security | Identity, access, audit, integrations | Pending |
| Engineering lead | Domain model, ERD, NFR feasibility | Pending |
| Legal/privacy | Retention, statutory leave, data residency | Pending |

**Phase 2 is complete as documentation and is ready for review. It is not approved, and Phase 3 has not started.**

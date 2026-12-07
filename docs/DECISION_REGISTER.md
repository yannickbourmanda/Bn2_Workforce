# BN2 Workforce — Decision Register

**Status:** Phase 3 entry-gate remediation deliverable  
**Date:** 2026-12-06  
**Purpose:** Consolidate every open Phase 2 decision into one traceable register, with recommended resolutions for approval.  
**Authority rule:** No decision in this register is approved unless the Approval date and Evidence columns contain an explicit approval reference. Proposed defaults from Phase 2 are **not** approvals.

---

## 1. Status summary

| Measure | Count |
|---|---:|
| Business decisions tracked (Q-01 to Q-32) | 32 |
| Approved business decisions | 0 |
| Business decisions — Open, approval required | 30 |
| Business decisions — Deferred, deferral itself pending approval | 2 (DR-05, DR-16) |
| Governance/architecture decisions tracked | 9 |
| Governance decisions owner-directed for documentation only | 1 (DR-G01) |
| Governance decisions recommended, not approved | 3 (DR-G02, DR-G03, DR-G07) |
| Governance decisions open | 5 (DR-G04, DR-G05, DR-G06, DR-G08, DR-G09) |
| **Total pending (excluding owner-directed DR-G01)** | **40** |

Status vocabulary:

| Status | Meaning |
|---|---|
| Open — approval required | No decision recorded; blocks the phase shown in the Phase 2 register. |
| Deferred — deferral pending approval | A recommendation to postpone, which itself needs approval. |
| Recommended — not approved | Architect recommendation recorded; no authority has approved it. |
| Owner-directed — documentation only | The project owner directed a document-structure change. This is not approval of product policy, requirements, or implementation. |

---

## 2. Master index

| Decision | Original | Topic | Status | Required approver(s) |
|---|---|---|---|---|
| DR-01 | Q-01 | Role catalogue sufficiency | Open — approval required | Product owner + HR |
| DR-02 | Q-02 | HR authority scope | Open — approval required | HR + Executive |
| DR-03 | Q-03 | Second approver | Open — approval required | Executive + HR |
| DR-04 | Q-04 | Compensation in initial release | Open — approval required | Product + HR + Finance |
| DR-05 | Q-05 | Performance reviews in scope | Deferred — deferral pending approval | Product + HR |
| DR-06 | Q-06 | Countries / legal entities at launch | Open — approval required | HR + Legal + Executive |
| DR-07 | Q-07 | Statutory leave and retention rules | Open — approval required | Legal + HR |
| DR-08 | Q-08 | Identity provider authorisation | Open — approval required | IT/Security + Executive |
| DR-09 | Q-09 | MFA at launch | Open — approval required | IT/Security |
| DR-10 | Q-10 | External provisioning authorisation | Open — approval required | IT/Security + Executive |
| DR-11 | Q-11 | Email delivery provider | Open — approval required | IT |
| DR-12 | Q-12 | Private object storage | Open — approval required | IT + Security |
| DR-13 | Q-13 | E-signature provider | Open — approval required | Legal + IT |
| DR-14 | Q-14 | Manager access to emergency contacts | Open — approval required | HR + Legal |
| DR-15 | Q-15 | Team Leader approval authority | Open — approval required | HR |
| DR-16 | Q-16 | Employee visibility of performance reviews | Deferred — deferral pending approval | HR |
| DR-17 | Q-17 | Read-only Auditor role | Open — approval required | Security + Legal |
| DR-18 | Q-18 | Break-glass duration and review | Open — approval required | Security |
| DR-19 | Q-19 | Contractor engagement model | Open — approval required | HR + Legal |
| DR-20 | Q-20 | Concurrent employments | Open — approval required | HR + Legal |
| DR-21 | Q-21 | Works councils / representation | Open — approval required | Legal + HR |
| DR-22 | Q-22 | Hosting region / data residency | Open — approval required | Legal + IT |
| DR-23 | Q-23 | Audit retention period | Open — approval required | Legal + Security |
| DR-24 | Q-24 | Legal hold at launch | Open — approval required | Legal |
| DR-25 | Q-25 | Maximum document size | Open — approval required | IT + HR |
| DR-26 | Q-26 | Demo environment and banner | Open — approval required | Product owner |
| DR-27 | Q-27 | Unavailable navigation behaviour | Open — approval required | Product owner |
| DR-28 | Q-28 | Browser/device support matrix | Open — approval required | Product + IT |
| DR-29 | Q-29 | Access review ownership | Open — approval required | Security + Executive |
| DR-30 | Q-30 | Demo avatars/photos licensing | Open — approval required | Product + Legal |
| DR-31 | Q-31 | "Active employee" definition | Open — approval required | HR |
| DR-32 | Q-32 | Candidate retention/anonymisation | Open — approval required | Legal + HR |
| DR-G01 | — | Six-phase roadmap consolidation | Owner-directed — documentation only | Project owner |
| DR-G02 | — | Deliverable naming and mapping | Recommended — not approved | Product owner + Engineering |
| DR-G03 | — | Phase 3 schema boundary | Recommended — not approved | Engineering + Product |
| DR-G04 | — | Team / TeamMembership model gap | Open — approval required | HR + Engineering |
| DR-G05 | — | Identifier strategy (UUID vs bigint) | Open — approval required | Engineering |
| DR-G06 | — | Approval, delegation, break-glass persistence | Open — approval required | Engineering + Security |
| DR-G07 | — | Toolchain baseline (Python/Django/PostgreSQL) | Recommended — not approved | Engineering |
| DR-G08 | — | Version-control baseline | Open — engineering action | Engineering |
| DR-G09 | — | Phase 2 formal sign-off | Open — approval required | Product, HR, IT/Security, Engineering |

---

## 3. Business decisions (Q-01 to Q-32)

### DR-01 — Role catalogue sufficiency

| Field | Value |
|---|---|
| Original question | Q-01 |
| Description | Are the eight proposed roles sufficient, or is a Recruiter, Finance, or Auditor role required? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Eight roles: Super Administrator, CEO/Executive, HR Manager, IT Administrator, Department Manager, Team Leader, Employee, Intern. Add only with a named use case. |
| Recommended resolution | Approve the eight roles for launch. Do not add Recruiter, Finance, or Auditor without a named business process, owner, and documented permission set. Recruiting activity is performed by HRM and the hiring Department Manager. |
| Alternative options | (a) Add a Recruiter role restricted to requisitions/candidates; (b) add a read-only Auditor role; (c) add a Finance role for compensation approval. Each adds role × scope × field test coverage. |
| Consequences | Adding roles later requires new permission sets, migration, seed updates, and matrix tests. Excluding them keeps the least-privilege model small but concentrates recruitment work in HRM. |
| Required approver | Product owner, with HR Manager endorsement |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-01; `ROLE_PERMISSION_MATRIX.md` §2; `PHASE_2_COMPLETION_REPORT.md` §9.1 |

### DR-02 — HR authority scope

| Field | Value |
|---|---|
| Original question | Q-02 |
| Description | Is HR authority organisation-wide or split by legal entity? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Organisation-wide for launch; legal-entity scope supported by the model. |
| Recommended resolution | Approve organisation-wide HRM scope for launch, but implement the scope model as data (role assignment carries scope), not as a hard-coded "HR sees everything" rule. Entity-scoped HRM must be configurable without a migration. |
| Alternative options | (a) Entity-scoped HRM by default; (b) mixed model where compensation is entity-scoped and general HR data is organisation-wide; (c) organisation-wide only, no entity scope until later. |
| Consequences | Organisation-wide HRM simplifies launch but increases the blast radius of a compromised HR account. Entity scoping is safer but requires more role assignments and testing. |
| Required approver | HR lead + Executive |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-02; `ROLE_PERMISSION_MATRIX.md` §4; `ERD.md` §2.2 |

### DR-03 — Second approver for privileged changes

| Field | Value |
|---|---|
| Original question | Q-03 |
| Description | Who is the second approver for compensation changes and privileged role assignments? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Executive, or a second authorised HRM/SA who is not the requester or subject. |
| Recommended resolution | Implement a configurable approval policy with a safe default: the second approver must hold the relevant approval permission at organisation scope, must not be the requester, the subject, or a direct beneficiary. Default pool: Executive plus one separately authorised HRM/SA. |
| Alternative options | (a) Executive only; (b) any two distinct privileged administrators; (c) external/board approval for executive compensation. |
| Consequences | A single approver pool that is too small blocks operations; one that is too broad defeats dual control. The rule must be enforced server-side and tested. |
| Required approver | Executive + HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-03; `ROLE_PERMISSION_MATRIX.md` §7; `SOFTWARE_REQUIREMENTS_SPECIFICATION.md` IAM-007, IAM-006 |

### DR-04 — Compensation in the initial release

| Field | Value |
|---|---|
| Original question | Q-04 |
| Description | Is compensation included in the initial release? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Included, highly restricted, audited; no payroll calculation. |
| Recommended resolution | Include effective-dated compensation records as a highly confidential field group, visible to HRM within scope, the subject for their own record, and Executive only in aggregate unless explicitly granted. Exclude payroll, payslips, tax, and payment execution (OUT-001). |
| Alternative options | (a) Defer compensation entirely; (b) store a single base salary only; (c) component model (base, bonus, allowance) from launch. |
| Consequences | Deferring removes EMP-007, compensation-related SOD tests, and the compensation approval workflow. Including components increases schema and approval complexity. |
| Required approver | Product owner + HR lead + Finance representative |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-04; `DOMAIN_MODEL.md` §4 CompensationRecord; `SOFTWARE_REQUIREMENTS_SPECIFICATION.md` EMP-007 |

### DR-05 — Performance reviews

| Field | Value |
|---|---|
| Original question | Q-05 |
| Description | Are performance reviews in scope for the initial release? |
| Status | Deferred — deferral pending approval |
| Proposed default (Phase 2) | Deferred; no authoring module. Profile tab shows unavailable if no data. |
| Recommended resolution | Approve the deferral and record performance review authoring as `Won't` (OUT-004). Do not create performance tables in Phase 3. Keep the field-group placeholder in the permission matrix for future use only. |
| Alternative options | (a) Read-only imported performance summaries; (b) full performance module (rejected: no requirements, high legal sensitivity). |
| Consequences | No performance data in analytics or profile. Revisit only with an approved module design and legal review. |
| Required approver | Product owner + HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-05; SRS OUT-004; `DOMAIN_MODEL.md` §14 |

### DR-06 — Countries and legal entities at launch

| Field | Value |
|---|---|
| Original question | Q-06 |
| Description | Which countries and legal entities are in scope at launch? |
| Status | Open — approval required |
| Proposed default (Phase 2) | One legal entity and one country until confirmed; model supports multiple. |
| Recommended resolution | Approve a single launch legal entity and country, seeded as configuration rather than code. Record the actual entity name, country, currency, and IANA time zone only when HR/Legal provides them. Do not invent statutory rules. |
| Alternative options | (a) Multiple entities from launch; (b) multiple countries with a single entity; (c) defer entity selection and use a clearly fictional demo entity. |
| Consequences | The entity/country choice affects calendars, holidays, currency, retention, and leave policy. An unconfirmed choice must not be presented as a legal configuration. |
| Required approver | HR lead + Legal + Executive |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-06; `DOMAIN_MODEL.md` §13; SRS ORG-001, ORG-003 |

### DR-07 — Statutory leave and retention rules

| Field | Value |
|---|---|
| Original question | Q-07 |
| Description | What statutory leave and retention rules apply? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Configurable; no invented statutory values; unconfigured rules are explicit. |
| Recommended resolution | Approve a configurable policy engine with no hard-coded statutory values. Phase 3 stores configuration and versioning structures only; the leave engine remains Phase 4. Until Legal supplies values, the system must display "not configured". |
| Alternative options | (a) Hard-code one jurisdiction's statutory minimums (not recommended); (b) launch with no leave module; (c) import policy values from an approved HR source. |
| Consequences | Without approved values, leave cannot be calculated. Hard-coding risks legal non-compliance. |
| Required approver | Legal + HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-07; SRS SET-002, LEAVE requirements; `NON_FUNCTIONAL_REQUIREMENTS.md` §11 |

### DR-08 — Identity provider authorisation

| Field | Value |
|---|---|
| Original question | Q-08 |
| Description | Is an identity provider authorised, and which one? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Application-managed accounts; SSO deferred behind a disabled feature flag. |
| Recommended resolution | Approve application-managed accounts for launch with Django session authentication. Keep authentication behind a provider interface; do not implement Google, Microsoft, Okta, SAML, or SCIM without written authorisation and a configured tenant. |
| Alternative options | (a) OIDC with an authorised provider; (b) SAML; (c) staged hybrid with app accounts first, OIDC later. |
| Consequences | App accounts add a password-support burden but remove external dependencies. Any SSO claim before configuration would violate D-10. |
| Required approver | IT/Security lead + Executive |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-08 and §4; SRS AUTH-001, AUTH-009; `ROLE_PERMISSION_MATRIX.md` §1 |

### DR-09 — MFA at launch

| Field | Value |
|---|---|
| Original question | Q-09 |
| Description | Is MFA required at launch? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Optional, feature-flagged; never advertised as active unless configured. |
| Recommended resolution | Approve MFA as out of scope for the Phase 3 launch baseline unless Security requires it. If required, implement TOTP only after a policy decision; do not claim MFA enforcement. |
| Alternative options | (a) Mandatory TOTP for privileged roles; (b) optional for all; (c) defer entirely. |
| Consequences | Mandatory MFA adds enrolment/support flows and recovery paths. Optional MFA with no provider is effectively absent and must not be presented as a security control. |
| Required approver | IT/Security lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-09; SRS AUTH-008 |

### DR-10 — External provisioning authorisation

| Field | Value |
|---|---|
| Original question | Q-10 |
| Description | Is external identity provisioning authorised? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Manual provisioning with recorded intent; no external calls. |
| Recommended resolution | Approve manual provisioning only. Record provisioning intent and confirmation references. Do not deactivate Google/Microsoft/Okta accounts without an authorised integration. |
| Alternative options | (a) SCIM with an authorised IdP; (b) provider-specific APIs; (c) manual with evidence attachments. |
| Consequences | Manual provisioning depends on IT discipline and cannot prove external revocation. Any future integration needs secrets management and audit. |
| Required approver | IT/Security lead + Executive |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-10 and §4; SRS IAM-010, IAM-011; OUT-012 |

### DR-11 — Email delivery provider

| Field | Value |
|---|---|
| Original question | Q-11 |
| Description | Is email delivery available, and through which provider? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Provider interface; development adapter only; no production provider assumed. |
| Recommended resolution | Approve a provider-agnostic email interface. Use a console/file adapter in development and tests. Select a production provider only after IT confirms credentials, sending domain, and data-processing terms. |
| Alternative options | (a) Transactional provider (e.g. SES/Postmark/SendGrid); (b) organisation SMTP; (c) no email at launch (password reset unavailable — not acceptable). |
| Consequences | Password reset and notifications require email. Without a configured provider, reset must be explicitly unavailable rather than faking success. |
| Required approver | IT lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-11; SRS AUTH-004, NOTIF-002 |

### DR-12 — Private object storage

| Field | Value |
|---|---|
| Original question | Q-12 |
| Description | Is private object storage available, and which provider/region? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Storage abstraction; local development adapter; no production provider assumed. |
| Recommended resolution | Approve a private-storage abstraction with a local filesystem adapter for development and tests. Select production storage only after IT confirms region, encryption, retention, and access policy. Files must never be publicly served. |
| Alternative options | (a) S3-compatible object storage; (b) Azure Blob; (c) managed database file storage (not recommended for large files). |
| Consequences | Document and asset modules cannot be production-ready without private storage. Phase 3 defers document/asset entities, so this decision can be resolved before Phase 4. |
| Required approver | IT lead + Security |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-12; SRS DOC-001; `NON_FUNCTIONAL_REQUIREMENTS.md` NFR-SEC |

### DR-13 — E-signature provider

| Field | Value |
|---|---|
| Original question | Q-13 |
| Description | Is an e-signature provider authorised? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Acknowledgement only; signatures unavailable. |
| Recommended resolution | Approve acknowledgement only for launch. Do not implement legally binding signatures or claim them. |
| Alternative options | (a) Authorised e-signature provider; (b) wet-signature upload with manual verification (still not legally binding without review). |
| Consequences | Contracts and policy acknowledgements can be tracked but not legally signed. |
| Required approver | Legal + IT |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-13; SRS OUT-011; `DOMAIN_MODEL.md` §4 SignatureRequest |

### DR-14 — Manager access to emergency contacts

| Field | Value |
|---|---|
| Original question | Q-14 |
| Description | Should managers see emergency contacts? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Exceptional, audited access only. |
| Recommended resolution | Deny standing manager access. Provide an explicit emergency action that reveals only the minimum necessary contact data, requires a reason, and writes an audit event. |
| Alternative options | (a) Managers see emergency contacts for their team; (b) HR-only access; (c) subject-initiated sharing. |
| Consequences | Broader access increases privacy exposure. Exceptional access adds workflow and audit complexity. |
| Required approver | HR lead + Legal |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-14; SRS EMP-008; `ROLE_PERMISSION_MATRIX.md` §5 |

### DR-15 — Team Leader approval authority

| Field | Value |
|---|---|
| Original question | Q-15 |
| Description | Should Team Leaders have default approval authority? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Delegation only. |
| Recommended resolution | Approve delegation-only authority. A Team Leader may approve leave/attendance only through a date-bounded delegation from a Department Manager that cannot exceed the delegator's permissions or scope. |
| Alternative options | (a) Default team-scoped approval; (b) approval only for selected request types; (c) no approval authority. |
| Consequences | Delegation-only requires a delegation model, expiry, and audit. Default authority simplifies operations but weakens the approval hierarchy. |
| Required approver | HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-15; `ROLE_PERMISSION_MATRIX.md` §9; SRS LEAVE-006 |

### DR-16 — Employee visibility of performance reviews

| Field | Value |
|---|---|
| Original question | Q-16 |
| Description | Should employees see performance reviews before sign-off? |
| Status | Deferred — deferral pending approval |
| Proposed default (Phase 2) | Not applicable until a performance module exists. |
| Recommended resolution | Close as not applicable for the initial release. Record that any future performance module must define release timing before implementation. |
| Alternative options | (a) Visible immediately; (b) visible after sign-off; (c) never self-visible. |
| Consequences | None for Phase 3 because performance authoring is out of scope. |
| Required approver | HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-16; SRS OUT-004 |

### DR-17 — Read-only Auditor role

| Field | Value |
|---|---|
| Original question | Q-17 |
| Description | Is a read-only Auditor role required? |
| Status | Open — approval required |
| Proposed default (Phase 2) | No; SA/ITA/HRM have scoped audit access. |
| Recommended resolution | Do not add an Auditor role at launch. Provide scoped audit-read permissions to SA, ITA, HRM, and Executive summary access as defined in the matrix. Revisit if an external auditor requires independent access. |
| Alternative options | (a) Add an Auditor role with read-only audit access; (b) time-bound external auditor grants; (c) export-only evidence packs. |
| Consequences | Without a dedicated role, external auditors need a privileged account or an export. Adding a role later is a catalog change with tests. |
| Required approver | Security lead + Legal |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-17; `ROLE_PERMISSION_MATRIX.md` action 19 |

### DR-18 — Break-glass duration and review

| Field | Value |
|---|---|
| Original question | Q-18 |
| Description | What is the break-glass duration and review process? |
| Status | Open — approval required |
| Proposed default (Phase 2) | 60 minutes; post-use review. |
| Recommended resolution | Approve 60-minute maximum, reason required, automatic expiry, alert on grant, mandatory post-use review, and revocation. Break-glass must not be self-approved and must not grant more than the minimum required field groups. |
| Alternative options | (a) 15/30 minutes; (b) duration by incident severity; (c) no break-glass at launch. |
| Consequences | Break-glass is a high-risk path. It needs a persistence model, expiry job, alerting, and review evidence. |
| Required approver | Security lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-18; SRS IAM-012; `ROLE_PERMISSION_MATRIX.md` §7 |

### DR-19 — Contractor engagement model

| Field | Value |
|---|---|
| Original question | Q-19 |
| Description | Are contractors a separate engagement type? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Employment type `contractor`. |
| Recommended resolution | Model contractors as Employment with `employment_type = contractor` for launch. Do not create a separate engagement entity without a legal/HR requirement (e.g. statement-of-work, agency, or invoice handling). |
| Alternative options | (a) Separate ContractorEngagement entity; (b) agency/vendor entity; (c) exclude contractors from launch. |
| Consequences | A single employment model keeps lifecycle and access consistent. If contractor invoicing or agency relationships are needed, a separate entity will be required later. |
| Required approver | HR lead + Legal |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-19; `DOMAIN_MODEL.md` §15.1; SRS EMP-003 |

### DR-20 — Concurrent employments

| Field | Value |
|---|---|
| Original question | Q-20 |
| Description | Can one person have concurrent employments? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Allowed with approval; not concurrent full-time. |
| Recommended resolution | Allow one Person to hold multiple Employments across legal entities, with at most one full-time employment at a time, subject to HR approval. Enforce with a partial unique constraint and application validation. |
| Alternative options | (a) One employment per person; (b) unlimited concurrent employments; (c) concurrent only across entities. |
| Consequences | Person/Employment separation supports rehire and concurrency. Constraints must be carefully defined to avoid blocking legitimate part-time combinations. |
| Required approver | HR lead + Legal |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-20; `DOMAIN_MODEL.md` §12 invariant 2; `ERD.md` §2.2 |

### DR-21 — Works councils and employee representation

| Field | Value |
|---|---|
| Original question | Q-21 |
| Description | Are works councils or employee representatives involved? |
| Status | Open — approval required |
| Proposed default (Phase 2) | No monitoring; attendance operational only; confirm. |
| Recommended resolution | Confirm no works-council consultation is required for the initial scope. If consultation is required, block attendance/leave implementation until completed. Do not introduce monitoring features. |
| Alternative options | (a) Formal consultation before Phase 4; (b) exclude attendance until consultation; (c) documented no-objection. |
| Consequences | Attendance and leave can require consultation in some jurisdictions. Proceeding without confirmation creates legal risk. |
| Required approver | Legal + HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-21; SRS ATT-016, OUT-003 |

### DR-22 — Hosting region and data residency

| Field | Value |
|---|---|
| Original question | Q-22 |
| Description | What is the hosting region and data-residency requirement? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Document the region; make no compliance claim. |
| Recommended resolution | Approve a documented hosting region before production. For Phase 3 development, use local PostgreSQL only. Do not claim GDPR/ISO/SOC compliance. |
| Alternative options | (a) Single approved region; (b) region per legal entity; (c) on-premises hosting. |
| Consequences | Region affects backup, latency, and legal exposure. Changing regions after data exists is costly. |
| Required approver | Legal + IT lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-22; `NON_FUNCTIONAL_REQUIREMENTS.md` §11 |

### DR-23 — Audit retention period

| Field | Value |
|---|---|
| Original question | Q-23 |
| Description | What is the audit retention period? |
| Status | Open — approval required |
| Proposed default (Phase 2) | 12 months engineering default, configurable; no legal claim. |
| Recommended resolution | Approve 12 months as a configurable engineering default, explicitly not a legal retention statement. Audit purge must be a separately approved, audited job. Do not enable purge until Legal approves. |
| Alternative options | (a) 24/36 months; (b) jurisdiction-specific periods; (c) indefinite retention. |
| Consequences | Longer retention increases storage and privacy exposure. Shorter retention may conflict with investigation needs. |
| Required approver | Legal + Security lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-23; SRS AUD-006; `DOMAIN_MODEL.md` §7 |

### DR-24 — Legal hold at launch

| Field | Value |
|---|---|
| Original question | Q-24 |
| Description | Is legal hold required at launch? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Model it; enable if required. |
| Recommended resolution | Model a generic legal-hold record now so retention/purge logic can check it, but do not enable purge in Phase 3. Approve whether legal hold is operationally required at launch. |
| Alternative options | (a) Required at launch with approval workflow; (b) model only, enable later; (c) exclude entirely. |
| Consequences | Retrofitting legal hold after purge jobs exist is risky. Modelling it early is low-cost. |
| Required approver | Legal |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-24; SRS SET-003; `DOMAIN_MODEL.md` §4 LegalHold |

### DR-25 — Maximum document size

| Field | Value |
|---|---|
| Original question | Q-25 |
| Description | What is the maximum document size? |
| Status | Open — approval required |
| Proposed default (Phase 2) | 25 MB, configurable. |
| Recommended resolution | Approve 25 MB as a configurable server-enforced limit, with request-size limits and storage quotas. No document upload is implemented in Phase 3. |
| Alternative options | (a) 10 MB; (b) 50 MB; (c) per-category limits. |
| Consequences | Larger limits increase storage and abuse risk. The limit must be enforced server-side, not only in the UI. |
| Required approver | IT lead + HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-25; SRS DOC-001; NFR-SEC |

### DR-26 — Demo environment and banner

| Field | Value |
|---|---|
| Original question | Q-26 |
| Description | Is a demo environment with a visible banner required? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Yes; gated seed and banner. |
| Recommended resolution | Approve a demo mode that is environment-gated, uses fictional data, displays a persistent banner, and cannot be enabled in production. No demo seed in Phase 3 unless needed for tests (tests use their own fixtures). |
| Alternative options | (a) No demo environment; (b) demo data without banner (rejected); (c) separate demonstration instance only. |
| Consequences | Demo data must never be mistaken for real employee data. Enforcing environment gating prevents production contamination. |
| Required approver | Product owner |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-26; SRS GEN-007; `PHASE_2_COMPLETION_REPORT.md` D-13 |

### DR-27 — Unavailable navigation behaviour

| Field | Value |
|---|---|
| Original question | Q-27 |
| Description | Should unavailable navigation items be hidden or shown disabled? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Hide until implemented; no dead links. |
| Recommended resolution | Hide destinations that are not implemented. Where a route exists but the capability is unconfigured (e.g. SSO), show an explicit "not configured" state, never a fake success. |
| Alternative options | (a) Show disabled with explanation; (b) show a roadmap label; (c) hide entirely. |
| Consequences | Hidden items reduce confusion but can obscure planned scope. Disabled items need accessible explanations. |
| Required approver | Product owner |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-27; `SCREEN_REQUIREMENTS_MAPPING.md` §5 |

### DR-28 — Browser and device support

| Field | Value |
|---|---|
| Original question | Q-28 |
| Description | What is the initial browser/device support matrix? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Latest two majors plus iOS Safari 16+. |
| Recommended resolution | Approve the proposed matrix for Phase 4/5 testing. Phase 3 is API-only and does not depend on it. |
| Alternative options | (a) Latest one major; (b) desktop-only; (c) include older Safari versions. |
| Consequences | A wider matrix increases test effort; a narrower one may exclude employees. |
| Required approver | Product owner + IT lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-28; `NON_FUNCTIONAL_REQUIREMENTS.md` §9 |

### DR-29 — Access review ownership

| Field | Value |
|---|---|
| Original question | Q-29 |
| Description | Who reviews access periodically? |
| Status | Open — approval required |
| Proposed default (Phase 2) | SA + Executive quarterly. |
| Recommended resolution | Approve quarterly review by SA and an Executive, with evidence retained. Access review is not implemented in Phase 3; the decision is recorded for Phase 5. |
| Alternative options | (a) Security team only; (b) HR + IT; (c) annual review. |
| Consequences | Periodic review is a governance control; without an owner it will not happen. |
| Required approver | Security lead + Executive |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-29; SRS IAM-013 |

### DR-30 — Demo avatars and photos

| Field | Value |
|---|---|
| Original question | Q-30 |
| Description | Are real photos/avatars licensed for demo use? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Generated fictional avatars. |
| Recommended resolution | Approve generated fictional avatars only. Do not use real employee photos or unlicensed stock likenesses. |
| Alternative options | (a) Licensed stock photos; (b) initials-based avatars; (c) no avatars. |
| Consequences | Using real or unlicensed images creates privacy and licensing risk. |
| Required approver | Product owner + Legal |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-30; `FRONTEND_AUDIT.md` image findings |

### DR-31 — Definition of "active employee"

| Field | Value |
|---|---|
| Original question | Q-31 |
| Description | What is the definition of "active employee" for analytics? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Status `active` or `on_leave`, using effective date. |
| Recommended resolution | Approve `active` + `on_leave` as the headcount definition, excluding `draft`, `onboarding`, `offboarding`, `archived`, and `cancelled`. Record the definition next to every headcount metric. |
| Alternative options | (a) Include onboarding; (b) exclude on-leave; (c) FTE-weighted headcount. |
| Consequences | Ambiguous definitions produce inconsistent KPIs across dashboards and reports. |
| Required approver | HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-31; SRS ANA-002; `DOMAIN_MODEL.md` §9.1 |

### DR-32 — Candidate retention and anonymisation

| Field | Value |
|---|---|
| Original question | Q-32 |
| Description | What is the candidate retention/anonymisation period? |
| Status | Open — approval required |
| Proposed default (Phase 2) | Configurable; no legal claim. |
| Recommended resolution | Approve a configurable retention period supplied by Legal/HR; no default statutory value. Until configured, retain candidate records and block purge. Phase 3 stores consent and retention metadata; the purge job is Phase 5. |
| Alternative options | (a) 6/12/24 months; (b) delete on request; (c) jurisdiction-specific rules. |
| Consequences | Candidate data is highly confidential; over-retention increases privacy risk. Purge without policy is unsafe. |
| Required approver | Legal + HR lead |
| Approval date | — (pending) |
| Evidence / reference | `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` Q-32; SRS REC-007; `DOMAIN_MODEL.md` §4 Candidate |

---

## 4. Governance and architecture decisions

### DR-G01 — Six-phase roadmap consolidation

| Field | Value |
|---|---|
| Original question | — (entry-gate report §5.1) |
| Description | Replace the original 12-phase roadmap with the six-phase structure: Frontend Audit & Architecture; Requirements & Domain Modelling; Core System Architecture & Backend; Workforce Modules & Frontend Development; Integration, Testing & QA; Deployment & Production Readiness. |
| Status | Owner-directed — documentation only |
| Proposed default (Phase 2) | Not applicable; the original roadmap used 12 phases. |
| Recommended resolution | Adopt the six-phase structure and retain the original definitions as an annex in `docs/IMPLEMENTATION_ROADMAP.md`. |
| Alternative options | (a) Keep 12 phases and treat the prompt's Phase 3 as a sub-phase; (b) renumber without retaining the original text. |
| Consequences | The six-phase model makes Phase 3 a large backend phase; the retained annex preserves traceability. |
| Required approver | Project owner |
| Approval date | 2026-12-06 (direction date; not an approval of Phase 2 content) |
| Evidence / reference | Phase 3 remediation instruction, 2026-12-06: "The approved project structure is intended to contain six major phases." Documented in `IMPLEMENTATION_ROADMAP.md` §2A. Covers documentation structure only, not Phase 2 requirements or any product decision. |

### DR-G02 — Deliverable naming and mapping

| Field | Value |
|---|---|
| Original question | — (entry-gate report §5.2) |
| Description | Reconcile the original roadmap deliverable names (`DATABASE_DESIGN.md`, `PERMISSION_ENFORCEMENT.md`, `STATUS_VOCABULARIES.md`, `DEMO_DATA.md`, `BACKEND_SETUP.md`, `AUTH.md`, `SECURITY.md`) with the consolidated Phase 3 document set. |
| Status | Recommended — not approved |
| Proposed default (Phase 2) | Original names. |
| Recommended resolution | Adopt the mapping in `docs/PHASE_3_DELIVERABLE_MAPPING.md`: retain, rename, split, merge, or defer each original deliverable; the consolidated names become canonical for Phase 3. |
| Alternative options | (a) Keep original names and add the new documents; (b) use only original names. Both risk duplicate sources of truth. |
| Consequences | Without approval, teams may create duplicate documents or follow obsolete names. |
| Required approver | Product owner + Engineering lead |
| Approval date | — (pending) |
| Evidence / reference | `PHASE_3_ENTRY_GATE_REPORT.md` §5; `PHASE_3_DELIVERABLE_MAPPING.md` |

### DR-G03 — Phase 3 schema boundary

| Field | Value |
|---|---|
| Original question | — (entry-gate report §5.3) |
| Description | Decide which entities are implemented in Phase 3 and which are deferred to Phase 4. |
| Status | Recommended — not approved |
| Proposed default (Phase 2) | Full conceptual model (all modules) translated in Phase 3. |
| Recommended resolution | Implement categories A–C in `docs/PHASE_3_SCHEMA_BOUNDARY.md` (infrastructure, core platform, core HR) and defer category D (attendance, leave, tasks, documents, assets, notifications, analytics) to Phase 4, with an additive-change contract. |
| Alternative options | (a) Full schema now, no module APIs; (b) core HR only, including no recruitment; (c) defer all schema to each module phase. |
| Consequences | Boundary A–C avoids premature modules while supporting Phase 3 workflows. Deferring too much would force schema redesign; building everything now would contradict Rule 8. |
| Required approver | Engineering lead + Product owner |
| Approval date | — (pending) |
| Evidence / reference | `PHASE_3_SCHEMA_BOUNDARY.md`; `PHASE_3_ENTRY_GATE_REPORT.md` §5.3 |

### DR-G04 — Team and TeamMembership model gap

| Field | Value |
|---|---|
| Original question | — (new finding; Q-01/Q-15 related) |
| Description | The permission model uses Team scope and the Team Leader role, but `DOMAIN_MODEL.md` and `ERD.md` define no Team or TeamMembership entity. Team is only defined in the SRS glossary as "a subset of a department led by a team leader". |
| Status | Open — approval required |
| Proposed default (Phase 2) | No Team entity; RoleAssignment references a scope type "Team" that has no table. |
| Recommended resolution | Add `Team` (organisation, department, name, code, lead, effective dates, status) and `TeamMembership` (team, employment, effective dates, membership type) as core platform entities. Approve as a documented model extension, not a silent change. |
| Alternative options | (a) Derive "team" from Department and drop Team scope; (b) use ad-hoc manager assignments; (c) defer Team scope and restrict TL permissions to self only. |
| Consequences | Without Team, TL scoped permissions and Team-scope role assignments cannot be enforced correctly. This is a blocking schema gap. |
| Required approver | HR lead + Engineering lead |
| Approval date | — (pending) |
| Evidence / reference | `DOMAIN_MODEL.md` §3.13 RoleAssignment (scope includes Team); `ROLE_PERMISSION_MATRIX.md` §1.2, §4; `SOFTWARE_REQUIREMENTS_SPECIFICATION.md` §3 definitions; `ERD.md` (no Team entity) |

### DR-G05 — Identifier strategy

| Field | Value |
|---|---|
| Original question | — (ERD §7.2 open question 1) |
| Description | Choose UUID vs bigint keys and public vs internal identifiers. |
| Status | Open — approval required |
| Proposed default (Phase 2) | Not decided; ERD lists it as a Phase 3 open question. |
| Recommended resolution | Use UUIDv4 primary keys for all business entities exposed by the API; use database-generated bigint identity only for append-only high-volume tables if measurement later justifies it. Never expose sequential internal IDs. Store UUIDs as PostgreSQL `uuid`. Use `bigint` for `AuditEvent` only if audit volume proves it necessary. |
| Alternative options | (a) bigint everywhere with a public UUID; (b) UUIDv7 for time-ordered keys; (c) natural keys for reference data. |
| Consequences | UUIDs simplify external references and avoid enumeration; they are larger and slightly slower to index. Changing keys after data exists is expensive. |
| Required approver | Engineering lead |
| Approval date | — (pending) |
| Evidence / reference | `ERD.md` §7.2; `IMPLEMENTATION_ROADMAP.md` §6.2; `DOMAIN_MODEL.md` §6 EmployeeNumber |

### DR-G06 — Approval, delegation, and break-glass persistence

| Field | Value |
|---|---|
| Original question | — (new finding; Q-03, Q-15, Q-18 related) |
| Description | Phase 3 must enforce dual control, delegation bounds, and break-glass expiry, but the Phase 2 ERD has no generic approval record and no break-glass record. Delegation appears only in the relationship catalogue. |
| Status | Open — approval required |
| Proposed default (Phase 2) | "Module-specific records with shared approval semantics" (open modelling question); break-glass described as a workflow but not modelled. |
| Recommended resolution | Add cross-cutting `ApprovalRequest`/`ApprovalDecision` (resource type/id, requested by, approver, decision, reason, status, timestamps) and `BreakGlassGrant` (requester, approver, reason, starts/ends, review status, revoked at). Keep Delegation as a dated permission grant with scope bounds. Document these as model extensions. |
| Alternative options | (a) Add approval columns to each module table; (b) implement approvals only via audit events; (c) use Django permissions only (insufficient for dual control). |
| Consequences | Without a persistence model, separation-of-duties cannot be implemented or tested. A generic approval table must not become a bypass around module-specific state machines. |
| Required approver | Engineering lead + Security lead |
| Approval date | — (pending) |
| Evidence / reference | `SOFTWARE_REQUIREMENTS_SPECIFICATION.md` IAM-006, IAM-007, IAM-012; `ROLE_PERMISSION_MATRIX.md` §7–8; `ERD.md` §2 relationship catalogue; `DOMAIN_MODEL.md` §15.5 |

### DR-G07 — Toolchain baseline

| Field | Value |
|---|---|
| Original question | — (environment assessment) |
| Description | Select the supported Python/Django/DRF/PostgreSQL combination for Phase 3. |
| Status | Recommended — not approved |
| Proposed default (Phase 2) | Django + DRF + PostgreSQL; no version pins recorded. |
| Recommended resolution | Primary baseline: Python 3.12.x (installed 3.12.10, update to latest 3.12 patch at implementation) + Django 5.2.20 LTS + DRF 3.18.3 + psycopg 3.1.12+ + PostgreSQL 19.0. Alternative: Python 3.15.2 + Django 6.1.4 + DRF 3.18.3 if the newest runtime is mandated. Do not pair Python 3.15 with Django 5.2 or 6.0. |
| Alternative options | (a) Python 3.15 + Django 6.1; (b) Python 3.14 + Django 5.2 LTS; (c) containerised runtime later. |
| Consequences | Django 5.2 LTS is supported until April 2028; Django 6.1 mainstream support ends April 2027. Python 3.15 requires Django 6.1.3+. |
| Required approver | Engineering lead |
| Approval date | — (pending) |
| Evidence / reference | `DEVELOPMENT_ENVIRONMENT_ASSESSMENT.md`; Django 5.2/6.1 installation FAQ; Django download support table; DRF 3.18 release notes |

### DR-G08 — Version-control baseline

| Field | Value |
|---|---|
| Original question | — (environment assessment) |
| Description | The working directory is not a Git repository; there is no history or branch protection. |
| Status | Open — engineering action |
| Proposed default (Phase 2) | Not specified. |
| Recommended resolution | Initialise a Git repository before any implementation, add `.gitignore` for `.env`, `__pycache__`, virtual environments, media, and local database files, and require review before merging. Do not commit secrets. |
| Alternative options | (a) Use another VCS (not recommended); (b) remain unversioned (unsafe). |
| Consequences | Without version control, changes cannot be reviewed, reverted, or audited. |
| Required approver | Engineering lead |
| Approval date | — (pending) |
| Evidence / reference | `DEVELOPMENT_ENVIRONMENT_ASSESSMENT.md` §Git |

### DR-G09 — Phase 2 formal sign-off

| Field | Value |
|---|---|
| Original question | — (entry-gate report §1) |
| Description | Record formal approval of the Phase 2 document set by product, HR, IT/security, and engineering. |
| Status | Open — approval required |
| Proposed default (Phase 2) | None; the Phase 2 completion report records all sign-offs as Pending. |
| Recommended resolution | Complete `docs/PHASE_2_SIGNOFF_REGISTER.md` with named approvers, dates, and any conditions. Phase 3 implementation may not start until this is recorded. |
| Alternative options | (a) Conditional approval limited to Phase 3.1 design; (b) staged approval by domain. Any condition must be written and traceable. |
| Consequences | This is the hard entry-gate condition. |
| Required approver | Product owner, HR representative, IT/Security representative, Engineering lead |
| Approval date | — (pending) |
| Evidence / reference | `PHASE_2_COMPLETION_REPORT.md` §13; `PHASE_2_SIGNOFF_REGISTER.md`; each Phase 2 document's approval statement |

---

## 5. Decisions that are not blocking Phase 3

These can be resolved later without changing the Phase 3 schema or security model, provided the proposed defaults remain in force:

| Decision | Why it can wait | Target phase |
|---|---|---|
| DR-11 email provider | Interface only in Phase 3; reset can be explicitly unavailable | Phase 3 implementation / Phase 4 |
| DR-12 object storage | Documents/assets deferred | Phase 4 |
| DR-13 e-signature | Signatures unavailable | Phase 4 |
| DR-22 hosting region | Development uses local PostgreSQL | Phase 6 |
| DR-25 document size | No uploads in Phase 3 | Phase 4 |
| DR-28 browser matrix | API-only Phase 3 | Phase 5 |
| DR-29 access review | Governance feature deferred | Phase 5 |
| DR-30 avatars | No UI in Phase 3 | Phase 4 |
| DR-32 candidate purge job | Consent/retention metadata only in Phase 3; purge later | Phase 5 |

However, they remain **unapproved**, and no document may present them as approved policy.

---

## 6. Approval procedure

1. The responsible approver reviews the recommended resolution and alternatives.
2. The approver records **Approved**, **Rejected**, or **Approved with conditions** in this register, with a date and evidence reference (email, signed document, meeting minute, or ticket).
3. If approved with conditions, the condition is written in the Evidence column and linked to the affected requirement or document.
4. Approval of a default must explicitly state that the default is accepted; silence is not approval.
5. Changes to an approved decision require a new dated entry; prior approvals are retained.
6. The Phase 3 entry gate reopens only when:
   - DR-G09 (Phase 2 sign-off) is approved;
   - every decision marked **blocking** in `PHASE_3_SCHEMA_BOUNDARY.md` is resolved;
   - the roadmap and deliverable mapping are approved;
   - the toolchain decision is approved.

---

**End of decision register.**

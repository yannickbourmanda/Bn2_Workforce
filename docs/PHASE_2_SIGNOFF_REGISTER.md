# BN2 Workforce — Phase 2 Sign-Off Register

**Status:** Open — no approvals recorded  
**Date opened:** 2026-12-06  
**Purpose:** Provide a single, auditable record of formal Phase 2 approval by the four required authorities.  
**Rule:** Every approval remains **Pending** until a named individual records an explicit decision, date, and evidence reference. This register does not infer approval from document completion, verbal agreement, or the Phase 2 completion report.

---

## 1. Why this register exists

`docs/PHASE_2_COMPLETION_REPORT.md` states that Phase 2 is complete **as documentation** but is **not approved**. Its sign-off table records five Pending reviewers. The SRS §1.4 requires sign-off from:

- the product owner;
- the HR lead;
- the IT/security lead;
- the engineering lead.

Phase 3 implementation is blocked until those approvals are recorded. This register is the authoritative record. It must not be replaced by an email thread that is not linked here.

---

## 2. Register status

| Authority | Required signatory | Status | Approval date | Evidence reference |
|---|---|---|---|---|
| Product owner | Named product owner | **Pending** | — | — |
| HR representative | Named HR lead | **Pending** | — | — |
| IT/security representative | Named IT/security lead | **Pending** | — | — |
| Engineering / technical architecture | Named engineering lead | **Pending** | — | — |

**Approved authorities: 0 of 4. Phase 2 is not approved.**

---

## 3. Documents in scope

Approval covers the Phase 2 document set as a coherent baseline:

| # | Document | Version/status at review | Included in approval |
|---:|---|---|---|
| 1 | `docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md` | Proposed for review and approval | Yes |
| 2 | `docs/STAKEHOLDER_AND_USER_ROLES.md` | Phase 2 deliverable | Yes |
| 3 | `docs/ROLE_PERMISSION_MATRIX.md` | Proposed model | Yes |
| 4 | `docs/BUSINESS_WORKFLOWS.md` | Phase 2 deliverable | Yes |
| 5 | `docs/DOMAIN_MODEL.md` | Phase 2 deliverable | Yes |
| 6 | `docs/ERD.md` | Conceptual ERD | Yes |
| 7 | `docs/NON_FUNCTIONAL_REQUIREMENTS.md` | Proposed engineering targets | Yes |
| 8 | `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md` | Phase 2 deliverable | Yes |
| 9 | `docs/SCREEN_REQUIREMENTS_MAPPING.md` | Phase 2 deliverable | Yes |
| 10 | `docs/PHASE_2_COMPLETION_REPORT.md` | Complete; awaiting approval | Yes, as the completion statement |

Associated remediation documents that the approvers should read before signing:

- `docs/DECISION_REGISTER.md`
- `docs/IMPLEMENTATION_ROADMAP.md` (revised six-phase structure)
- `docs/PHASE_3_DELIVERABLE_MAPPING.md`
- `docs/PHASE_3_SCHEMA_BOUNDARY.md`
- `docs/DEVELOPMENT_ENVIRONMENT_ASSESSMENT.md`
- `docs/PHASE_3_GATE_REMEDIATION_REPORT.md`

> **Note on naming:** this file is `docs/PHASE_2_SIGNOFF_REGISTER.md`, the Phase 2 sign-off register. It is not a Phase 3 document.

---

## 4. Product owner approval

### 4.1 Scope of approval

The product owner confirms:

- [ ] The product scope and the 23-screen baseline are correct.
- [ ] The in-scope and out-of-scope (`Won't`) lists are accepted.
- [ ] The eight-role model (DR-01) is accepted or a decision is recorded.
- [ ] Compensation (DR-04), performance (DR-05), demo mode (DR-26), and navigation behaviour (DR-27) decisions are recorded.
- [ ] The six-phase roadmap consolidation (DR-G01) and deliverable mapping (DR-G02) are accepted.
- [ ] Open questions owned by Product are answered or explicitly defaulted.

### 4.2 Decision

| Field | Entry |
|---|---|
| Decision | **Pending** |
| Approver name | — |
| Role/title | Product owner |
| Date | — |
| Signature or written approval reference | — |
| Conditions | — |
| Decisions approved by reference | — |

### 4.3 Evidence required

A dated email, signed document, or meeting minute that explicitly states approval of the ten Phase 2 documents and lists any conditions. A verbal statement is not sufficient unless recorded and referenced.

---

## 5. HR representative approval

### 5.1 Scope of approval

The HR representative confirms:

- [ ] Employee lifecycle, onboarding, offboarding, and employment-history rules are acceptable.
- [ ] Role authority and separation-of-duties rules reflect HR policy.
- [ ] HR scope (DR-02) and approver model (DR-03) are accepted.
- [ ] Compensation (DR-04), emergency contacts (DR-14), Team Leader authority (DR-15), contractors (DR-19), concurrent employments (DR-20), and "active employee" (DR-31) decisions are recorded.
- [ ] Leave/retention approach is configurable and no statutory values have been invented (DR-07).
- [ ] Demo data policy and fictional-data rules are acceptable (DR-26, DR-30).
- [ ] No company policy has been fabricated in the documentation.

### 5.2 Decision

| Field | Entry |
|---|---|
| Decision | **Pending** |
| Approver name | — |
| Role/title | HR lead / authorised HR representative |
| Date | — |
| Signature or written approval reference | — |
| Conditions | — |
| Decisions approved by reference | — |

### 5.3 Evidence required

A dated approval that explicitly covers employment records, leave/retention assumptions, and sensitive-data access. If HR delegates, the delegate's authority must be stated.

---

## 6. IT/security representative approval

### 6.1 Scope of approval

The IT/security representative confirms:

- [ ] Session-cookie authentication with CSRF and no browser token storage is acceptable (DR-08).
- [ ] Application-managed accounts at launch and deferred SSO/SCIM are acceptable (DR-08, DR-10).
- [ ] MFA scope (DR-09), break-glass (DR-18), audit retention (DR-23), legal hold (DR-24), and access review (DR-29) decisions are recorded.
- [ ] The permission model, scopes, field groups, and separation-of-duties rules are implementable and auditable.
- [ ] Hosting/data-residency (DR-22), email (DR-11), object storage (DR-12), and integration claims are classified correctly.
- [ ] No integration, MFA, SSO, or security capability is claimed before it is configured and verified.
- [ ] Audit logging, secret management, and dependency-vulnerability expectations are accepted.

### 6.2 Decision

| Field | Entry |
|---|---|
| Decision | **Pending** |
| Approver name | — |
| Role/title | IT/security lead |
| Date | — |
| Signature or written approval reference | — |
| Conditions | — |
| Decisions approved by reference | — |

### 6.3 Evidence required

A dated approval that explicitly covers authentication, authorisation, audit, integrations, and hostile-environment assumptions. Security approval must not be inferred from the absence of objections.

---

## 7. Engineering / technical architecture approval

### 7.1 Scope of approval

The engineering lead confirms:

- [ ] The modular-monolith architecture (Django + DRF + PostgreSQL, `/api/v1`) is feasible.
- [ ] The domain model and ERD are implementable, subject to the documented additions (Team, approval records, break-glass, candidate stage history).
- [ ] The Phase 3 schema boundary (DR-G03) is accepted.
- [ ] The identifier strategy (DR-G05) and approval/break-glass persistence (DR-G06) are accepted.
- [ ] The toolchain baseline (DR-G07) is accepted.
- [ ] The NFR targets are measurable and testable.
- [ ] The deliverable mapping and roadmap consolidation are accepted.
- [ ] The environment assessment is accurate.
- [ ] No requirement is accepted that the architecture cannot enforce server-side.

### 7.2 Decision

| Field | Entry |
|---|---|
| Decision | **Pending** |
| Approver name | — |
| Role/title | Engineering lead / technical architect |
| Date | — |
| Signature or written approval reference | — |
| Conditions | — |
| Decisions approved by reference | — |

### 7.3 Evidence required

A dated architecture approval that explicitly covers the data model, permission enforcement, schema boundary, and toolchain. Approval of the architecture does not approve unresolved business decisions.

---

## 8. Conditions and exceptions log

Record any conditional approval here. A condition must name the affected requirement or document and the date by which it must be resolved.

| ID | Authority | Condition | Affected document/decision | Due date | Status |
|---|---|---|---|---|---|
| — | — | No conditions recorded | — | — | — |

---

## 9. Approval rules

1. **Named authority required.** A role title alone is not sufficient; the register records the individual and the basis of their authority.
2. **Explicit decision required.** Silence, document completion, meeting attendance, or "no objection" is not approval.
3. **Date required.** An approval without a date is treated as Pending.
4. **Evidence required.** The evidence reference must point to a retrievable record (email ID, signed PDF, ticket, or minute).
5. **Conditions are binding.** Conditional approval does not clear a blocking decision unless the condition is satisfied.
6. **No retroactive approvals.** A later approval cannot be backdated.
7. **Changes invalidate approval.** A material change to an approved document requires re-approval of the changed section; the prior approval remains in the history.
8. **Four authorities required.** Phase 2 is approved only when all four rows in §2 show Approved.

---

## 10. Gate effect

When all four approvals are recorded:

1. Update `docs/DECISION_REGISTER.md` DR-G09 with the approval date and evidence.
2. Update `docs/PHASE_3_GATE_REMEDIATION_REPORT.md` §Remaining blockers.
3. Re-run the Phase 3 entry gate.
4. Phase 3 implementation may begin only if the remaining blocking decisions are also approved or explicitly defaulted.

Until then, the entry gate remains **failed** and implementation remains stopped.

---

**End of Phase 2 sign-off register.**

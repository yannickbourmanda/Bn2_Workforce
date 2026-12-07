# BN2 Workforce — BN2 Stakeholder Decisions

**Status:** Open — every confirmation is Pending  
**Date:** 2026-12-06  
**Purpose:** Organise the decisions that require confirmation from an authorised BN2 stakeholder, and state exactly what each must confirm.  
**Rule:** No stakeholder name, signature, or date is invented here. A decision is recorded only when the named authority writes the confirmation, date, and evidence. Silence, meeting attendance, or "no objection" is not confirmation.

---

## 1. Scope and authority

This document covers decisions that the independent project owner cannot legitimately make because they depend on BN2 policy, employment law, privacy law, security governance, or BN2's legal structure.

The four Phase 2 sign-off authorities (`docs/PHASE_2_SIGNOFF_REGISTER.md`) are:

1. Product owner.
2. HR representative.
3. IT/security representative.
4. Engineering lead.

A legal/compliance representative is advisory and, where BN2 designates one, may also be a required reviewer. Legal confirmation feeds the HR and IT/security sign-offs; it does not replace them.

**Important:** these are confirmations for an independent software initiative. They do not create a BN2 employment contract, policy, or legal opinion. Where the answer is unknown, the correct record is "not configured / no decision", not an invented default.

---

## 2. Confirmation status summary

| Representative | Required BN2 decisions | Advisory cross-checks | Confirmed |
|---|---:|---:|---:|
| Product / business | 3 — DR-04, DR-06, DR-31 | DR-19 (business impact) | 0 |
| HR | 13 — DR-02, DR-03, DR-04, DR-06, DR-07, DR-14, DR-15, DR-16, DR-19, DR-20, DR-21, DR-31, DR-32 | — | 0 |
| IT / security | 5 — DR-13, DR-22, DR-23, DR-24, DR-29 | DR-08, DR-09, DR-10, DR-11, DR-12, DR-18, DR-25 | 0 |
| Legal / compliance | 7 — DR-07, DR-13, DR-21, DR-22, DR-23, DR-24, DR-32 | DR-04, DR-06, DR-14, DR-19, DR-20, DR-30 | 0 |
| All four (Phase 2 sign-off) | 1 — DR-G09 | Legal review as applied | 0 |

**Required union (19):** DR-02, DR-03, DR-04, DR-06, DR-07, DR-13, DR-14, DR-15, DR-16, DR-19, DR-20, DR-21, DR-22, DR-23, DR-24, DR-29, DR-31, DR-32, DR-G09.

Some decisions require more than one representative. Each section states the specific confirmation that representative owns; items marked advisory inform an owner decision but do not transfer approval authority.

---

## 3. Product / business representative

### 3.1 DR-04 — Compensation in the initial release

**Confirmation required:** State whether the product's initial release includes employee compensation records. If yes, confirm that:

- Compensation is a highly confidential field group.
- Payroll, payslips, tax, and payment execution are **out of scope**.
- Visibility is limited to HRM within scope, the subject's own record, and executives only by explicit grant or aggregate.
- Compensation changes require a second approver.

**Recommended position:** Include effective-dated compensation records, exclude payroll.

**Why BN2 must confirm:** Compensation is an HR/Finance policy matter, not a product-design choice.

**Status:** **Pending** — Product/business representative: ______  Date: ______  Evidence: ______

### 3.2 DR-06 — Legal entities and countries at launch

**Confirmation required:** State the intended launch legal entity and country scope. Confirm whether:

- One entity and one country is sufficient for launch.
- A clearly fictional development entity is acceptable until real data is authorised.
- Multi-entity or multi-country support is required later.

**Recommended position:** One entity, one country, clearly fictional development seed that is never presented as BN2 policy.

**Why BN2 must confirm:** The entity and country drive calendars, currency, leave, retention, and data residency. They are not product-design choices.

**Status:** **Pending** — Product/business representative: ______  Date: ______  Evidence: ______

### 3.3 DR-31 — "Active employee" definition

**Confirmation required:** Confirm the headcount definition used in reporting. Specifically, whether "active employee" means status `active` or `on_leave` by effective date, excluding `draft`, `onboarding`, `offboarding`, `archived`, and `cancelled`.

**Recommended position:** `active` + `on_leave` by effective date, with the definition displayed next to every headcount metric.

**Why BN2 must confirm:** Headcount is a business KPI; an engineering default would create inconsistent reporting.

**Status:** **Pending** — Product/business representative: ______  Date: ______  Evidence: ______

---

## 4. HR representative

### 4.1 DR-02 — HR authority scope

**Confirmation required:** Confirm whether HR Manager authority is organisation-wide or split by legal entity at launch. Confirm that the scope is stored as data (role assignment carries scope) and can be changed without a schema migration.

**Recommended position:** Organisation-wide for launch, with the scope model configurable.

**Why BN2 must confirm:** This is an HR access-policy decision with privacy consequences.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.2 DR-03 — Second approver for privileged changes

**Confirmation required:** Name the approval pool for compensation changes and privileged role assignments. Confirm that the second approver:

- Must not be the requester, the subject, or a direct beneficiary.
- Must hold the approval permission at the correct scope.
- Defaults to an Executive plus a separately authorised HR Manager or Super Administrator.

**Recommended position:** Configurable policy with the safe default above.

**Why BN2 must confirm:** Dual control is an HR/executive governance rule.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.3 DR-04 — Compensation (HR cross-check)

**Confirmation required:** Confirm the HR handling of compensation records: who may view, edit, approve, and export them, and that payroll is excluded. Coordinate with the product/business confirmation in §3.1.

**Recommended position:** HRM within scope manages; the subject reads their own; Executive sees aggregates unless explicitly granted; edits require a second approver.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.4 DR-06 — Legal entity and country (HR cross-check)

**Confirmation required:** Confirm the employing entity and the HR implications of the launch country (working calendar, employment types, leave categories, record retention). Do not supply statutory values here; that is DR-07/legal.

**Recommended position:** One entity and country; configurable calendars and types; no invented statutory values.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.5 DR-07 — Statutory leave and retention rules

**Confirmation required:** Confirm whether BN2 will supply statutory leave and retention values now, later, or never for this initiative. If no values are supplied, confirm that the system must display "not configured" and must not calculate statutory entitlements.

**Recommended position:** No invented values; configurable policy engine; "not configured" until Legal/HR supplies values.

**Why BN2 must confirm:** Statutory entitlements are a legal/HR matter; an engineering guess would be a false compliance claim.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.6 DR-14 — Manager access to emergency contacts

**Confirmation required:** Confirm whether managers have standing access to emergency contacts for their team, or only exceptional, reason-required, audited access.

**Recommended position:** No standing access; exceptional audited access only; HRM and the subject retain normal access.

**Why BN2 must confirm:** This is a privacy trade-off between emergency response and unnecessary exposure.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.7 DR-15 — Team Leader approval authority

**Confirmation required:** Confirm whether Team Leaders may approve leave or attendance by default, only by delegation from a Department Manager, or not at all.

**Recommended position:** Delegation only, date-bounded and capped by the delegator's authority.

**Why BN2 must confirm:** Approval authority is an HR delegation policy.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.8 DR-16 — Employee visibility of performance reviews

**Confirmation required:** Confirm that performance review authoring is out of scope and that the visibility question is deferred until a performance module exists.

**Recommended position:** Not applicable for the initial release; no performance data collected.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.9 DR-19 — Contractor engagement model

**Confirmation required:** Confirm whether contractors are recorded as an Employment with `employment_type = contractor`, or require a separate engagement entity (statement of work, agency, invoice handling).

**Recommended position:** Employment with type `contractor` for launch; no separate entity unless a legal/HR requirement exists.

**Why BN2 must confirm:** Contractor classification has employment-law consequences.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.10 DR-20 — Concurrent employments

**Confirmation required:** Confirm whether one person may hold multiple employments (across entities or over time) and whether more than one full-time employment is permitted.

**Recommended position:** Multiple employments allowed; at most one full-time at a time; HR approval required; enforced by constraint and validation.

**Why BN2 must confirm:** This is an employment-law and HR-policy decision.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.11 DR-21 — Works councils and employee representation

**Confirmation required:** Confirm whether works-council consultation or employee-representation agreement is required for attendance, leave, or monitoring features in the launch jurisdiction.

**Recommended position:** No monitoring; attendance is operational only; confirm before Phase 4 attendance work.

**Why BN2 must confirm:** Consultation obligations are legal and jurisdiction-specific.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.12 DR-31 — Active-employee definition (HR cross-check)

**Confirmation required:** Confirm the status vocabulary and which statuses count as headcount. Coordinate with §3.3.

**Recommended position:** `active` + `on_leave`; exclude the other statuses.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.13 DR-32 — Candidate retention and anonymisation

**Confirmation required:** Confirm whether BN2 will supply a candidate retention period and anonymisation rule, or whether the system must retain candidate records indefinitely with purge blocked until a policy is approved.

**Recommended position:** Configurable retention; no default statutory value; purge blocked until approved.

**Why BN2 must confirm:** Candidate data is highly confidential and retention is a privacy-law matter.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

### 4.14 DR-G09 — Phase 2 HR sign-off

**Confirmation required:** Confirm, as the HR authority, that the Phase 2 document set is acceptable, with any conditions recorded in `docs/PHASE_2_SIGNOFF_REGISTER.md`.

**Status:** **Pending** — HR representative: ______  Date: ______  Evidence: ______

---

## 5. IT / security representative

> **Required BN2 decisions:** DR-13, DR-22, DR-23, DR-24, DR-29.  
> **Advisory for the independent baseline:** DR-08, DR-09, DR-10, DR-11, DR-12, DR-18, DR-25. The project owner sets the product baseline; IT confirmation is required before any BN2 deployment, external capability claim, or use of real credentials/infrastructure.

### 5.1 DR-08 — Identity provider authorisation (advisory for independent baseline)

**Confirmation required:** Confirm whether any external identity provider (Google Workspace, Microsoft Entra ID, Okta, SAML, or SCIM) is authorised for this initiative. If none, confirm application-managed accounts for launch.

**Recommended position:** No external IdP; application-managed accounts behind a provider interface; SSO/SCIM disabled.

**Why BN2 must confirm:** External identity integration requires tenant access, consent, scopes, and security authorisation.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.2 DR-09 — MFA at launch (advisory for independent baseline)

**Confirmation required:** Confirm whether MFA is required at launch and, if so, for which roles. If not required, confirm that no MFA claim may be made.

**Recommended position:** Out of scope unless security mandates it; if mandated, TOTP for privileged roles only, with recovery designed.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.3 DR-10 — External provisioning (advisory for independent baseline)

**Confirmation required:** Confirm whether external account provisioning or deactivation is authorised. If not, confirm manual provisioning with recorded intent and no external API calls.

**Recommended position:** Manual only; no external deactivation claim.

**Why BN2 must confirm:** External provisioning requires API access, secrets, and revocation authority.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.4 DR-11 — Email delivery provider (advisory for independent baseline)

**Confirmation required:** Confirm whether a production email provider or SMTP relay is available for password reset and notifications. If none, confirm that password reset must be explicitly unavailable rather than faked.

**Recommended position:** Provider interface with a development adapter; no production provider until credentials and sending domain are approved.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.5 DR-12 — Private object storage (advisory for independent baseline)

**Confirmation required:** Confirm the approved private object-storage provider and region, or confirm that production storage is deferred and documents/assets remain out of scope.

**Recommended position:** Defer to Phase 4; local adapter only in development; no public file serving.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.6 DR-13 — E-signature provider

**Confirmation required:** Confirm whether a legally recognised e-signature provider is authorised. If not, confirm acknowledgement-only behaviour and that no legally binding signature claim is made.

**Recommended position:** Acknowledgement only; signatures unavailable.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.7 DR-18 — Break-glass duration and review (security cross-check)

**Confirmation required:** Confirm the security requirements for break-glass: maximum duration, no self-approval, alerting, automatic expiry, mandatory review, and revocation. The project owner approves the technical model; security confirms the policy constraints.

**Recommended position:** 60-minute maximum, no self-approval, alert on grant, review required, minimum permission set.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.8 DR-22 — Hosting region and data residency

**Confirmation required:** State the required hosting region and any data-residency constraint. If none is confirmed, confirm that no compliance claim (GDPR, ISO, SOC) may be made.

**Recommended position:** Local PostgreSQL for development; production region decided in Phase 6; no compliance claim.

**Why BN2 must confirm:** Residency is a legal/IT obligation, not a product choice.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.9 DR-23 — Audit retention period

**Confirmation required:** Confirm the audit retention period, or confirm that a configurable engineering default (12 months) applies and is explicitly **not** a legal retention statement. Confirm whether purge may run.

**Recommended position:** 12 months configurable, no purge until Legal approves.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.10 DR-24 — Legal hold at launch

**Confirmation required:** Confirm whether legal hold is operationally required at launch. If yes, confirm that a hold blocks any purge; if no, confirm that hold is modelled but not enabled.

**Recommended position:** Model now; enable only when required; purge disabled in Phase 3.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.11 DR-25 — Maximum document size (advisory for independent baseline)

**Confirmation required:** Confirm the server-enforced maximum document size (or confirm the 25 MB recommendation) and any storage quota.

**Recommended position:** 25 MB, configurable, enforced server-side; no uploads in Phase 3.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.12 DR-29 — Access review ownership

**Confirmation required:** Name the owner and cadence for periodic access review, and confirm that the feature is deferred to Phase 5.

**Recommended position:** SA + Executive quarterly; evidence retained; feature deferred.

**Why BN2 must confirm:** Access-review ownership is a security governance control.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

### 5.13 DR-G09 — Phase 2 IT/security sign-off

**Confirmation required:** Confirm, as the IT/security authority, that the Phase 2 document set is acceptable, with any conditions recorded in `docs/PHASE_2_SIGNOFF_REGISTER.md`.

**Status:** **Pending** — IT/security representative: ______  Date: ______  Evidence: ______

---

## 6. Legal / compliance representative

> Legal/compliance confirmation is advisory to the four sign-off authorities unless BN2 designates a legal representative as a required approver. No legal opinion is fabricated here.

### 6.1 DR-04 — Compensation data handling (advisory)

**Confirmation required:** Confirm any privacy or access constraints on storing compensation data, and that payroll is out of scope.

**Recommended position:** Highly confidential, least-privilege, audited access; payroll excluded.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.2 DR-06 — Legal entity, country, and residency

**Confirmation required:** Confirm the legal entity structure, country of employment, and any data-residency or transfer constraint for the launch scope.

**Recommended position:** One entity/country; no cross-border claim until confirmed.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.3 DR-07 — Statutory leave and retention

**Confirmation required:** State the applicable statutory leave rules and minimum retention periods, or confirm that no values are to be configured and that the system must display "not configured".

**Recommended position:** Do not invent values; configure only when supplied.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.4 DR-13 — E-signature validity

**Confirmation required:** Confirm whether any e-signature capability is legally required or authorised, and what acknowledgement-only means in the launch jurisdiction.

**Recommended position:** Acknowledgement only; no legal signature claim.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.5 DR-14 — Emergency-contact access basis

**Confirmation required:** Confirm the lawful basis and limits for managers or HR accessing emergency contacts, and whether consent is required.

**Recommended position:** Exceptional, reason-required, audited access; no standing manager access.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.6 DR-19 — Contractor classification

**Confirmation required:** Confirm the employment-law treatment of contractors and whether a separate engagement entity is required.

**Recommended position:** Employment with type `contractor`, subject to legal confirmation.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.7 DR-20 — Concurrent employment

**Confirmation required:** Confirm whether concurrent employments are lawful in the launch jurisdiction and any restriction (e.g., working-time limits).

**Recommended position:** Multiple allowed, at most one full-time, HR approval.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.8 DR-21 — Works councils

**Confirmation required:** Confirm whether consultation or employee-representation agreement is required for attendance, leave, or monitoring.

**Recommended position:** No monitoring; confirm before attendance implementation.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.9 DR-22 — Data residency

**Confirmation required:** Confirm any legal requirement on where personal data is stored or transferred.

**Recommended position:** No claim until confirmed; production region deferred.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.10 DR-23 — Audit retention

**Confirmation required:** Confirm the legal retention requirement for audit records, if any, distinct from the engineering default.

**Recommended position:** Configurable default; no legal claim; purge only when approved.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.11 DR-24 — Legal hold

**Confirmation required:** Confirm whether legal hold is required and what triggers it.

**Recommended position:** Model it; enable only when required.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.12 DR-30 — Image licensing and likeness (advisory)

**Confirmation required:** Confirm that generated fictional avatars are acceptable and that no real employee photos or unlicensed likenesses may be used.

**Recommended position:** Generated fictional avatars only.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

### 6.13 DR-32 — Candidate retention and anonymisation

**Confirmation required:** State the retention period and anonymisation rule for candidate data, or confirm that no purge may run until a policy is approved.

**Recommended position:** Configurable, no default statutory value, purge blocked until approved.

**Status:** **Pending** — Legal/compliance: ______  Date: ______  Evidence: ______

---

## 7. Phase 2 sign-off (all four authorities)

### 7.1 DR-G09 — Phase 2 formal sign-off

**Confirmation required:** Each authority confirms the Phase 2 document set and records any conditions. This is the hard entry gate; no Phase 3 milestone may start before all four rows are Approved.

| Authority | Confirmation required | Status |
|---|---|---|
| Product owner | Product scope, roles, in/out-of-scope, demo policy | **Pending** |
| HR representative | Employment lifecycle, HR authority, privacy, leave/retention assumptions | **Pending** |
| IT/security representative | Authentication, authorisation, audit, integrations, hosting | **Pending** |
| Engineering lead | Architecture, domain model, schema boundary, toolchain | **Pending** |

Full fields are in `docs/PHASE_2_SIGNOFF_REGISTER.md`.

---

## 8. Cross-confirmation matrix

`R` = required confirmation; `A` = advisory/cross-check.

| Decision | Product | HR | IT/Security | Legal |
|---|:---:|:---:|:---:|:---:|
| DR-04 Compensation | R | R | — | A |
| DR-06 Entity/country | R | R | A | R |
| DR-07 Statutory leave/retention | — | R | — | R |
| DR-08 Identity provider | A | — | R | — |
| DR-09 MFA | A | — | R | — |
| DR-10 External provisioning | A | — | R | — |
| DR-11 Email | A | — | R | — |
| DR-12 Object storage | A | — | R | — |
| DR-13 E-signature | — | — | R | R |
| DR-14 Emergency contacts | — | R | — | R |
| DR-15 TL authority | — | R | — | — |
| DR-16 Performance visibility | — | R | — | — |
| DR-18 Break-glass | A | — | R | — |
| DR-19 Contractor model | A | R | — | R |
| DR-20 Concurrent employment | — | R | — | R |
| DR-21 Works councils | — | R | — | R |
| DR-22 Hosting/residency | — | — | R | R |
| DR-23 Audit retention | — | A | R | R |
| DR-24 Legal hold | — | A | R | R |
| DR-25 Document size | A | A | R | — |
| DR-29 Access review | — | — | R | — |
| DR-30 Demo images | A | — | — | A |
| DR-31 Active employee | R | R | — | — |
| DR-32 Candidate retention | — | R | — | R |
| DR-G09 Sign-off | R | R | R | A |

---

## 9. Confirmation record

All entries Pending. Do not pre-fill names, dates, or outcomes.

| Ref | Decision | Representative | Confirmation recorded | Decision | Date | Evidence |
|---|---|---|---|---|---|---|
| SH-01 | DR-02 | HR | — | **Pending** | — | — |
| SH-02 | DR-03 | HR | — | **Pending** | — | — |
| SH-03 | DR-04 | Product | — | **Pending** | — | — |
| SH-04 | DR-04 | HR | — | **Pending** | — | — |
| SH-05 | DR-04 | Legal (advisory) | — | **Pending** | — | — |
| SH-06 | DR-06 | Product | — | **Pending** | — | — |
| SH-07 | DR-06 | HR | — | **Pending** | — | — |
| SH-08 | DR-06 | Legal | — | **Pending** | — | — |
| SH-09 | DR-07 | HR | — | **Pending** | — | — |
| SH-10 | DR-07 | Legal | — | **Pending** | — | — |
| SH-11 | DR-08 | IT/Security | — | **Pending** | — | — |
| SH-12 | DR-09 | IT/Security | — | **Pending** | — | — |
| SH-13 | DR-10 | IT/Security | — | **Pending** | — | — |
| SH-14 | DR-11 | IT/Security | — | **Pending** | — | — |
| SH-15 | DR-12 | IT/Security | — | **Pending** | — | — |
| SH-16 | DR-13 | IT/Security | — | **Pending** | — | — |
| SH-17 | DR-13 | Legal | — | **Pending** | — | — |
| SH-18 | DR-14 | HR | — | **Pending** | — | — |
| SH-19 | DR-14 | Legal | — | **Pending** | — | — |
| SH-20 | DR-15 | HR | — | **Pending** | — | — |
| SH-21 | DR-16 | HR | — | **Pending** | — | — |
| SH-22 | DR-18 | IT/Security | — | **Pending** | — | — |
| SH-23 | DR-19 | HR | — | **Pending** | — | — |
| SH-24 | DR-19 | Legal | — | **Pending** | — | — |
| SH-25 | DR-20 | HR | — | **Pending** | — | — |
| SH-26 | DR-20 | Legal | — | **Pending** | — | — |
| SH-27 | DR-21 | HR | — | **Pending** | — | — |
| SH-28 | DR-21 | Legal | — | **Pending** | — | — |
| SH-29 | DR-22 | IT/Security | — | **Pending** | — | — |
| SH-30 | DR-22 | Legal | — | **Pending** | — | — |
| SH-31 | DR-23 | IT/Security | — | **Pending** | — | — |
| SH-32 | DR-23 | Legal | — | **Pending** | — | — |
| SH-33 | DR-24 | IT/Security | — | **Pending** | — | — |
| SH-34 | DR-24 | Legal | — | **Pending** | — | — |
| SH-35 | DR-25 | IT/Security | — | **Pending** | — | — |
| SH-36 | DR-29 | IT/Security | — | **Pending** | — | — |
| SH-37 | DR-30 | Legal (advisory) | — | **Pending** | — | — |
| SH-38 | DR-31 | Product | — | **Pending** | — | — |
| SH-39 | DR-31 | HR | — | **Pending** | — | — |
| SH-40 | DR-32 | HR | — | **Pending** | — | — |
| SH-41 | DR-32 | Legal | — | **Pending** | — | — |
| SH-42 | DR-G09 | Product owner | — | **Pending** | — | — |
| SH-43 | DR-G09 | HR | — | **Pending** | — | — |
| SH-44 | DR-G09 | IT/Security | — | **Pending** | — | — |
| SH-45 | DR-G09 | Engineering | — | **Pending** | — | — |

**Recorded confirmations: 0 of 45.**

---

## 10. Evidence requirements

A valid confirmation must include:

1. The **decision ID** (DR-xx) and the exact option confirmed.
2. The **name and role** of the confirming authority and the basis of their authority (e.g., delegated HR authority).
3. The **date**.
4. A retrievable **evidence reference** (email ID, signed document, ticket, or meeting minute).
5. Any **condition**, linked to the affected requirement or document.
6. An explicit statement that the option is accepted. Silence is not acceptance.

If a representative cannot confirm, record "unable to confirm" with the reason; do not substitute a default.

---

## 11. What these confirmations do not do

- They do not create a BN2 employment policy, contract, or legal opinion.
- They do not authorise use of real employee data.
- They do not authorise a live integration.
- They do not replace the four Phase 2 sign-offs.
- They do not permit Phase 3 implementation until DR-G09 is fully recorded.

---

**End of BN2 stakeholder decisions.**

# BN2 Workforce — Project Owner Decisions

**Status:** Open — every approval field is Pending  
**Date:** 2026-12-06  
**Purpose:** List the decisions that the independent project owner can legitimately make for this software initiative, with a recommended option and a record field for the decision.  
**Milestone note:** Phase 3 was consolidated to three milestones on 2026-12-06. References to `M3.2` cover the integrated backend, security, and core HR milestone; `M3.3` is quality assurance and acceptance. No decision status changed.  
**Rule:** A recommendation is not an approval. A decision is recorded only when the project owner writes the chosen option, date, and evidence reference.

---

## 1. Authority boundary

The independent project owner may decide:

- Product scope and which features are built for this independent initiative.
- Documentation and delivery structure.
- Technical architecture and toolchain, on engineering advice.
- Demo, sample-data, and presentation choices that use fictional data.
- Which capabilities are deferred, provided the limitation is recorded and no claim is made that they exist.

The independent project owner may **not** decide, and must not be recorded as approving:

- BN2 employment policy, leave entitlements, or statutory rules.
- BN2 compensation philosophy or pay decisions.
- BN2 legal-entity structure, country of operation, or data-residency obligations.
- BN2 security policy, identity-provider authorisation, or access-review ownership.
- BN2 consent, retention, or legal-hold obligations.
- Any real employee data or real integration.

Those items are in `docs/BN2_STAKEHOLDER_DECISIONS.md`. Where a decision has both a product and a BN2 dimension, this document records only the product/technical part and explicitly defers the BN2 part.

---

## 2. Summary

| # | Decision | Register ID | Type | Blocks |
|---:|---|---|---|---|
| PO-01 | Role catalogue | DR-01 | Product | M3.2 |
| PO-02 | Performance module deferral | DR-05 | Product scope | No (deferral) |
| PO-03 | Identity provider baseline | DR-08 | Product/technical | M3.2 |
| PO-04 | MFA scope | DR-09 | Product/security | M3.2 |
| PO-05 | External provisioning | DR-10 | Product/technical | M3.2 |
| PO-06 | Email provider deferral | DR-11 | Technical deferral | Conditional |
| PO-07 | Object storage deferral | DR-12 | Technical deferral | No (Phase 4) |
| PO-08 | Auditor role | DR-17 | Product/security | M3.2 |
| PO-09 | Break-glass terms | DR-18 | Technical/security | M3.2 |
| PO-10 | Document size deferral | DR-25 | Technical deferral | No (Phase 4) |
| PO-11 | Demo environment and banner | DR-26 | Product | No (Phase 4) |
| PO-12 | Unavailable navigation | DR-27 | Product/UX | No (Phase 4) |
| PO-13 | Browser/device matrix | DR-28 | Product/QA | No (Phase 5) |
| PO-14 | Demo avatars | DR-30 | Product/licensing | No (Phase 4) |
| PO-15 | Six-phase structure | DR-G01 | Documentation | Recorded direction |
| PO-16 | Deliverable naming | DR-G02 | Documentation | Documentation |
| PO-17 | Schema boundary | DR-G03 | Technical | M3.1 |
| PO-18 | Team / TeamMembership | DR-G04 | Technical | M3.1 |
| PO-19 | Identifier strategy | DR-G05 | Technical | M3.1 |
| PO-20 | Approval / break-glass persistence | DR-G06 | Technical/security | M3.1 |
| PO-21 | Toolchain baseline | DR-G07 | Technical | M3.2 |
| PO-22 | Version control | DR-G08 | Technical/action | M3.2 |

**22 owner decisions. None is approved; every approval field is Pending.** (Two of them — DR-05 and DR-16 — are deferral confirmations rather than feature choices.)

---

## 3. Product and scope decisions

### PO-01 · DR-01 — Role catalogue sufficiency

- **Recommended option:** Adopt the eight roles as the product catalogue: Super Administrator, Executive, HR Manager, IT Administrator, Department Manager, Team Leader, Employee, Intern. Add Recruiter, Finance, or Auditor only with a named use case and permission set.
- **Alternatives:** (a) Add a scoped Recruiter role; (b) add a read-only Auditor role; (c) add a Finance role for compensation approval.
- **Consequences:** A small catalogue keeps least-privilege and test coverage manageable; recruitment and compensation work concentrate in HRM/Executive. Adding roles later means new permission seeds and matrix tests, not a schema redesign.
- **BN2 limit:** The project owner may define the product's role model. BN2 HR must confirm that any role mapped to real HR duties reflects its policy.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-02 · DR-05 — Performance reviews in scope

- **Recommended option:** Defer performance-review authoring entirely. Record it as `Won't` for the initial release. No performance tables.
- **Alternatives:** (a) Read-only imported summaries; (b) a full performance module.
- **Consequences:** No performance data in profile or analytics. A future module needs its own requirements and legal review. The profile tab shows an explicit unavailable state if referenced.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-11 · DR-26 — Demo environment and banner

- **Recommended option:** Approve an environment-gated demo mode with fictional data and a persistent banner, which cannot be enabled in production. No demo seed is required in Phase 3.
- **Alternatives:** (a) No demo environment; (b) a separate demonstration instance only.
- **Consequences:** Demo data must never be mistaken for real employee data; gating prevents production contamination. If a demo environment is built, it needs its own configuration and seed review.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-12 · DR-27 — Unavailable navigation behaviour

- **Recommended option:** Hide destinations that are not implemented. Where a route exists but the capability is unconfigured, show an explicit "not configured" state — never a fake success.
- **Alternatives:** (a) Show disabled with explanation; (b) show a roadmap label; (c) hide entirely.
- **Consequences:** Hiding reduces confusion but can obscure planned scope; disabled items need accessible explanations. This affects Phase 4 UI, not Phase 3 APIs.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-13 · DR-28 — Browser and device support matrix

- **Recommended option:** Set the product test matrix to the latest two major browser versions plus iOS Safari 16+; confirm during Phase 5.
- **Alternatives:** (a) Latest one major; (b) desktop-only; (c) wider legacy support.
- **Consequences:** A wider matrix increases test effort; a narrower one may exclude users. Phase 3 is API-only and does not depend on the matrix.
- **BN2 limit:** BN2 IT may require a different matrix for its device fleet; that is an IT confirmation, not a product decision.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-14 · DR-30 — Demo avatars and photos

- **Recommended option:** Use generated fictional avatars only. Do not use real employee photos or unlicensed stock likenesses.
- **Alternatives:** (a) Licensed stock photos; (b) initials-based avatars; (c) no avatars.
- **Consequences:** Generated avatars remove privacy and licensing risk. Any stock imagery needs a licence record. No UI exists in Phase 3.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

---

## 4. Authentication and security product decisions

### PO-03 · DR-08 — Identity provider baseline

- **Recommended option:** Application-managed accounts with Django session authentication for launch. Keep authentication behind a provider interface. Do not configure Google, Microsoft, Okta, SAML, or SCIM without written authorisation.
- **Alternatives:** (a) OIDC with an authorised provider; (b) SAML; (c) staged hybrid.
- **Consequences:** App accounts add password-support burden but remove external dependencies. Any SSO claim before configuration would be false.
- **BN2 limit:** Enabling a real IdP requires BN2 IT authorisation, tenant access, and consent — see `BN2_STAKEHOLDER_DECISIONS.md`.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-04 · DR-09 — MFA at launch

- **Recommended option:** Treat MFA as out of scope for the Phase 3 baseline unless the security review requires it. If required, implement TOTP only after a written policy decision; never claim MFA enforcement without it.
- **Alternatives:** (a) Mandatory TOTP for privileged roles; (b) optional for all; (c) defer.
- **Consequences:** Mandatory MFA adds enrolment, recovery, and support flows. An unconfigured optional MFA is not a control and must not be presented as one.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-05 · DR-10 — External provisioning

- **Recommended option:** Manual provisioning with recorded intent and manual confirmation references. No external calls.
- **Alternatives:** (a) SCIM with an authorised IdP; (b) provider-specific APIs; (c) manual with evidence.
- **Consequences:** Manual provisioning depends on IT discipline and cannot prove external revocation. Future integration needs secrets management and audit.
- **BN2 limit:** External account deactivation requires BN2 IT authorisation and API access.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-08 · DR-17 — Read-only Auditor role

- **Recommended option:** Do not add a separate Auditor role at launch. Grant scoped audit-read permissions to SA, ITA, and HRM, with Executive summary access as defined in the matrix.
- **Alternatives:** (a) Add an Auditor role; (b) time-bound external auditor grants; (c) export-only evidence packs.
- **Consequences:** External auditors would need a privileged account or an export. Adding the role later is a catalogue change with tests.
- **BN2 limit:** An external audit or compliance requirement may mandate an independent auditor identity; that is a BN2 legal/security confirmation.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-09 · DR-18 — Break-glass duration and review

- **Recommended option:** Maximum 60 minutes, reason required, no self-approval, alert on grant, automatic expiry, mandatory post-use review, and revocation. Break-glass grants the minimum required permission set only.
- **Alternatives:** (a) 15/30 minutes; (b) duration by incident severity; (c) no break-glass at launch.
- **Consequences:** Break-glass is a high-risk path; it needs persistence, an expiry job, alerting, and review evidence. If no second administrator is available, it must be unavailable rather than self-approved.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-06 · DR-11 — Email delivery provider (deferral)

- **Recommended option:** Confirm a provider-agnostic interface with a console/file adapter in development and tests. Do not select or claim a production provider yet.
- **Alternatives:** (a) Transactional provider; (b) organisation SMTP; (c) no email.
- **Consequences:** If no provider is configured, password reset must be explicitly unavailable, never faked. Notification email is deferred.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-07 · DR-12 — Private object storage (deferral)

- **Recommended option:** Confirm a private-storage abstraction with a local filesystem adapter for development and tests. Select production storage only after IT confirms region, encryption, retention, and access policy.
- **Alternatives:** (a) S3-compatible storage; (b) Azure Blob; (c) database file storage (not recommended).
- **Consequences:** Documents and assets cannot be production-ready without private storage; both are Phase 4. Phase 3 creates no upload or file-serving path.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-10 · DR-25 — Maximum document size (deferral)

- **Recommended option:** Confirm 25 MB as a configurable, server-enforced limit. No upload is implemented in Phase 3.
- **Alternatives:** (a) 10 MB; (b) 50 MB; (c) per-category limits.
- **Consequences:** Larger limits increase storage and abuse risk; the limit must be enforced server-side in Phase 4.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

---

## 5. Technical architecture decisions

> These are engineering recommendations. The project owner approves them for the independent product. HR or security input is advisory and does not convert them into BN2 policy.

### PO-15 · DR-G01 — Six-phase structure

- **Recommended option:** Retain the six-phase structure already used in `docs/IMPLEMENTATION_ROADMAP.md`, with the original twelve phases preserved in Annex A.
- **Alternatives:** (a) Return to twelve phases; (b) renumber without preserving the original.
- **Consequences:** The six-phase model makes Phase 3 a large backend phase; the annex preserves traceability.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-16 · DR-G02 — Deliverable naming

- **Recommended option:** Adopt `docs/PHASE_3_DELIVERABLE_MAPPING.md` as canonical. Original names remain historical references only.
- **Alternatives:** (a) Keep original names and add new documents; (b) use only original names.
- **Consequences:** Without a single naming rule, duplicate documents or obsolete names will reappear.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-17 · DR-G03 — Phase 3 schema boundary

- **Recommended option:** Implement categories A–C (infrastructure, core platform, core HR) and defer category D (attendance, leave, tasks, documents, assets, notifications, analytics) to Phase 4, with an additive-change contract.
- **Alternatives:** (a) Full schema now; (b) core HR only without recruitment; (c) defer all schema to each module.
- **Consequences:** A–C supports the Phase 3 workflows without premature modules; deferring too much forces schema redesign; building everything now contradicts the phase's scope rule.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-18 · DR-G04 — Team and TeamMembership

- **Recommended option:** Add `Team` and `TeamMembership` as core platform entities, with the lead modelled as an active lead membership (single source of truth). See `PHASE_3_BLOCKING_DECISIONS.md` Appendix A.
- **Alternatives:** (a) Derive teams from Department and drop Team scope; (b) ad-hoc manager assignments; (c) restrict TL permissions to self only.
- **Consequences:** Without Team, Team-scope role assignments and Team Leader permissions cannot be enforced. The addition is additive and does not change existing entities.
- **BN2 limit:** Team names and reporting lines are BN2 organisational data; the model approval is technical, the data is stakeholder-owned.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-19 · DR-G05 — Identifier strategy

- **Recommended option:** UUIDv4 primary keys for all API-facing business entities; never expose sequential internal IDs. Use database bigint identity only for append-only high-volume tables if measurement later justifies it.
- **Alternatives:** (a) bigint with a public UUID; (b) UUIDv7 for time ordering; (c) natural keys for reference data.
- **Consequences:** UUIDs avoid enumeration and simplify external references; they are larger and slightly slower to index. Changing keys after data exists is expensive.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-20 · DR-G06 — Approval and break-glass persistence

- **Recommended option:** Add `ApprovalRequest`, `ApprovalDecision`, `BreakGlassGrant`, and (if break-glass is offered) `BreakGlassReview`. Keep `Delegation` as a date-bounded permission grant. See Appendix A of the blocking-decisions document.
- **Alternatives:** (a) Approval columns on each module table; (b) approvals only via audit events; (c) Django permissions only.
- **Consequences:** Without persistence, separation of duties and break-glass expiry cannot be implemented or tested. A generic approval record must not bypass module state machines.
- **BN2 limit:** The approval *policy* (who approves what) is a BN2 decision; the persistence model is technical.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-21 · DR-G07 — Toolchain baseline

- **Recommended option:** Python 3.12.x (use the installed 3.12.10, update within 3.12), Django 5.2 LTS, DRF 3.18.3, psycopg 3, PostgreSQL 19.0. Alternative: Python 3.15.2 + Django 6.1.4.
- **Alternatives:** (a) Python 3.15 + Django 6.1; (b) Python 3.14 + Django 5.2; (c) containerised runtime later.
- **Consequences:** Django 5.2 LTS is supported to April 2028; Django 6.1 mainstream support ends April 2027. Python 3.15 is unsupported by Django 5.2 and 6.0. PostgreSQL 19 + Django 5.2 needs an empirical smoke test.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

### PO-22 · DR-G08 — Version control

- **Recommended option:** Initialise a Git repository before implementation, add a `.gitignore` for secrets, virtual environments, caches, media, and local databases, and require review before merge.
- **Alternatives:** (a) Another VCS; (b) remain unversioned (unsafe).
- **Consequences:** Without version control, changes cannot be reviewed, reverted, or audited.
- **Approval:** **Pending** — Project owner: ______  Date: ______  Evidence: ______

---

## 6. Decisions explicitly **not** delegated to the project owner

| Decision | Why the owner cannot approve it | Where it is tracked |
|---|---|---|
| DR-02 HR authority scope | BN2 HR policy | `BN2_STAKEHOLDER_DECISIONS.md` |
| DR-03 Second approver | BN2 executive/HR governance | Same |
| DR-04 Compensation scope | BN2 HR/Finance policy | Same |
| DR-06 Legal entities/countries | BN2 legal structure | Same |
| DR-07 Statutory leave/retention | Legal/regulatory | Same |
| DR-13 E-signature authority | Legal validity | Same |
| DR-14 Emergency-contact access | Privacy policy | Same |
| DR-15 Team Leader authority | BN2 HR delegation policy | Same |
| DR-16 Performance visibility | BN2 HR policy | Same |
| DR-19 Contractor classification | Employment law | Same |
| DR-20 Concurrent employment | Employment law | Same |
| DR-21 Works councils | Legal/regulatory | Same |
| DR-22 Hosting/data residency | Legal/compliance | Same |
| DR-23 Audit retention | Legal/compliance | Same |
| DR-24 Legal hold | Legal | Same |
| DR-29 Access review ownership | BN2 security governance | Same |
| DR-31 "Active employee" definition | BN2 HR analytics policy | Same |
| DR-32 Candidate retention | Privacy law | Same |
| DR-G09 Phase 2 sign-off | Requires four BN2 authorities | `PHASE_2_SIGNOFF_REGISTER.md` |

---

## 7. Owner approval record

All entries are Pending. Do not pre-fill names, dates, or decisions.

| Ref | Decision | Chosen option | Decision | Date | Evidence | Signature/reference |
|---|---|---|---|---|---|---|
| PO-01 | DR-01 | — | **Pending** | — | — | — |
| PO-02 | DR-05 | — | **Pending** | — | — | — |
| PO-03 | DR-08 | — | **Pending** | — | — | — |
| PO-04 | DR-09 | — | **Pending** | — | — | — |
| PO-05 | DR-10 | — | **Pending** | — | — | — |
| PO-06 | DR-11 | — | **Pending** | — | — | — |
| PO-07 | DR-12 | — | **Pending** | — | — | — |
| PO-08 | DR-17 | — | **Pending** | — | — | — |
| PO-09 | DR-18 | — | **Pending** | — | — | — |
| PO-10 | DR-25 | — | **Pending** | — | — | — |
| PO-11 | DR-26 | — | **Pending** | — | — | — |
| PO-12 | DR-27 | — | **Pending** | — | — | — |
| PO-13 | DR-28 | — | **Pending** | — | — | — |
| PO-14 | DR-30 | — | **Pending** | — | — | — |
| PO-15 | DR-G01 | — | **Pending** | — | — | — |
| PO-16 | DR-G02 | — | **Pending** | — | — | — |
| PO-17 | DR-G03 | — | **Pending** | — | — | — |
| PO-18 | DR-G04 | — | **Pending** | — | — | — |
| PO-19 | DR-G05 | — | **Pending** | — | — | — |
| PO-20 | DR-G06 | — | **Pending** | — | — | — |
| PO-21 | DR-G07 | — | **Pending** | — | — | — |
| PO-22 | DR-G08 | — | **Pending** | — | — | — |

**Recorded approvals: 0 of 22.**

---

## 8. Effect of owner approval

When an owner decision is recorded:

1. Update the matching DR in `docs/DECISION_REGISTER.md` with the chosen option, date, and evidence (status becomes Approved only if the decision is fully within owner authority).
2. Keep any BN2-dependent part explicitly Pending.
3. If the decision changes the domain model (DR-G04, DR-G06), update `docs/ERD.md` in the same change record.
4. If the decision changes a milestone gate, update `docs/PHASE_3_BLOCKING_DECISIONS.md`.
5. Re-run the Phase 3 entry gate only after DR-G09 is also recorded.

---

**End of project-owner decisions.**

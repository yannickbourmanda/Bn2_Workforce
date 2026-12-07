# BN2 Workforce — Phase 3 Decision Preparation Report

**Status:** Preparation complete; no decision approved; Phase 3 still blocked  
**Date:** 2026-12-06  
**Scope:** Documentation and decision analysis only. No Django project, model, migration, dependency, database, or application code was created.  
**Purpose:** Make every outstanding decision understandable, traceable, and ready for legitimate approval.

---

## 1. Executive summary

- **41 decisions** were reviewed: 32 business decisions (DR-01 to DR-32) and 9 governance/architecture decisions (DR-G01 to DR-G09).
- **0 decisions are approved.** No status was changed from Pending.
- **22 decisions** fall within the independent project owner's legitimate authority.
- **19 decisions** require BN2 stakeholder confirmation (business, HR, IT/security, legal). Some require more than one representative.
- **7 decisions** can be safely deferred if the architecture records the limitation and the listed safeguards exist.
- **The Phase 3 entry gate remains failed.** DR-G09 (four-authority Phase 2 sign-off) is unresolved, and the schema-critical decisions (DR-G03, DR-G04, DR-G05, DR-G06) remain unapproved.

**Conclusion:** the decisions are now classified, prioritised, and assigned to the correct authority. What remains is human approval, not more analysis.

> **Correction to the preparation brief.** The brief labels "DR-G09" as "Schema boundary/toolchain". In the register, **DR-G09 is Phase 2 formal sign-off**; the schema boundary is **DR-G03** and the toolchain is **DR-G07**. This report tracks all three separately so none is missed.

> **Milestone consolidation (2026-12-06).** Phase 3 now has three milestones: 3.1 database architecture, 3.2 integrated backend/security/core HR, and 3.3 quality assurance and acceptance. Former 3.2, 3.3, and 3.4 are merged into 3.2; former 3.5 is now 3.3. All `M3.x` references in this report use the consolidated numbering. The change is structural and does not approve any decision. See `docs/PHASE_3_CONSOLIDATION_REPORT.md`.

---

## 2. Classification model

| Class | Meaning | Can the independent project owner decide? |
|---|---|---|
| **A — Project owner** | Product scope, documentation structure, or technical choice within the independent initiative. | Yes, for the initiative; not as BN2 policy. |
| **B — Technical architecture** | Engineering recommendation that needs explicit project-owner approval. | Yes, with engineering advice. |
| **C — BN2 business** | Depends on BN2 product, HR, security, or organisational policy. | No. |
| **D — Legal / regulatory** | Depends on law, regulation, or a legal/HR determination. | No. Do not invent an answer. |
| **E — Deferred** | Safe to postpone if the limitation is recorded and no claim depends on it. | Deferral may be confirmed by the owner or the relevant stakeholder, depending on the subject. |

Classification is by **authority**, not by urgency. A deferred decision can still have a legal owner.

---

## 3. Totals

| Measure | Count |
|---|---:|
| Decisions reviewed | 41 |
| Business decisions (DR-01 to DR-32) | 32 |
| Governance decisions (DR-G01 to DR-G09) | 9 |
| **Class A — Project owner** | **10** |
| **Class B — Technical architecture** | **7** |
| **Class C — BN2 business** | **10** |
| **Class D — Legal / regulatory** | **7** |
| **Class E — Safely deferred** | **7** |
| Approved | 0 |
| Open — decision required | 35 |
| Deferred — deferral itself pending confirmation | 2 |
| Recommended — architect proposal, not approved | 3 |
| Owner-directed — documentation direction only | 1 |

The 35 open = 30 business decisions + DR-G04, DR-G05, DR-G06, DR-G08, DR-G09. The 2 deferred are DR-05 and DR-16. The 3 recommended are DR-G02, DR-G03, DR-G07. The 1 owner-directed is DR-G01. **None of the 41 is approved, and the approval fields in both approval documents say Pending regardless of the status label above.**

Class A (10): DR-01, DR-08, DR-09, DR-10, DR-17, DR-26, DR-27, DR-30, DR-G01, DR-G02.  
Class B (7): DR-18, DR-G03, DR-G04, DR-G05, DR-G06, DR-G07, DR-G08.  
Class C (10): DR-02, DR-03, DR-04, DR-06, DR-14, DR-15, DR-19, DR-20, DR-31, DR-G09.  
Class D (7): DR-07, DR-13, DR-21, DR-22, DR-23, DR-24, DR-32.  
Class E (7): DR-05, DR-11, DR-12, DR-16, DR-25, DR-28, DR-29.

---

## 4. Master decision analysis

> **Status key:** "Open" = open, approval required; "Deferred" = deferral itself pending; "Recommended" = architect recommendation, not approved; "Owner-directed" = documentation direction only.
> **Blocks:** the earliest Phase 3 milestone that cannot start/complete without the decision. "—" means not a Phase 3 blocker.

### 4.1 Class A — Project owner decisions

#### DR-01 · Q-01 — Role catalogue sufficiency
- **Status:** Open · **Class:** A
- **Recommended default:** Eight roles: SA, Executive, HR Manager, IT Administrator, Department Manager, Team Leader, Employee, Intern.
- **Reason:** A small least-privilege catalogue is testable; extra roles should follow a named use case.
- **Alternatives:** Add Recruiter; add Auditor; add Finance.
- **Technical consequence:** Each role multiplies role × scope × field test cases; adding later needs seed and tests, not schema changes.
- **Business consequence:** Recruitment/compensation concentrate in HRM/Executive.
- **Approver:** Project owner (HR advisory) · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Dated owner decision naming the accepted role list; HR advisory recorded.

#### DR-08 · Q-08 — Identity provider authorisation
- **Status:** Open · **Class:** A
- **Recommended default:** Application-managed accounts; Django session auth; SSO behind a disabled provider interface.
- **Reason:** No external tenant or consent is assumed; this is implementable and honest.
- **Alternatives:** OIDC; SAML; staged hybrid.
- **Technical consequence:** Provider abstraction is required so SSO can be added without rewriting auth.
- **Business consequence:** Password support burden; no SSO claim until configured.
- **Approver:** Project owner (IT advisory) · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Owner decision; explicit statement that no IdP is configured.

#### DR-09 · Q-09 — MFA at launch
- **Status:** Open · **Class:** A
- **Recommended default:** Out of scope for launch unless security mandates it; if required, TOTP for privileged roles.
- **Reason:** Unconfigured MFA is not a control and must not be claimed.
- **Alternatives:** Mandatory for privileged; optional for all; defer.
- **Technical consequence:** Adds enrolment/recovery flows only if adopted.
- **Business consequence:** No MFA claim; support impact avoided.
- **Approver:** Project owner (security advisory) · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Owner decision; security note if BN2 requires MFA.

#### DR-10 · Q-10 — External provisioning
- **Status:** Open · **Class:** A
- **Recommended default:** Manual provisioning with recorded intent; no external calls.
- **Reason:** External deactivation requires authorisation and secrets that do not exist.
- **Alternatives:** SCIM; provider APIs; manual with evidence.
- **Technical consequence:** Provisioning records store intent/confirmation, not external state.
- **Business consequence:** External revocation cannot be proven automatically.
- **Approver:** Project owner (IT advisory) · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Owner decision; IT note on external authorisation.

#### DR-17 · Q-17 — Read-only Auditor role
- **Status:** Open · **Class:** A
- **Recommended default:** No separate Auditor role; scoped audit-read for SA/ITA/HRM.
- **Reason:** Avoids a broad read role without a named external-audit requirement.
- **Alternatives:** Add Auditor; time-bound auditor grants; export packs.
- **Technical consequence:** Audit-read permissions instead of a role.
- **Business consequence:** External auditors need a scoped grant or export.
- **Approver:** Project owner (security/legal advisory) · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Owner decision; legal/security note if external audit is required.

#### DR-26 · Q-26 — Demo environment and banner
- **Status:** Open · **Class:** A
- **Recommended default:** Environment-gated demo mode, fictional data, persistent banner, impossible in production.
- **Reason:** Prevents fictional data being mistaken for real employee data.
- **Alternatives:** No demo; separate instance only.
- **Technical consequence:** Environment flag and seed guard; no Phase 3 seed.
- **Business consequence:** Demo cannot contaminate production.
- **Approver:** Project owner · **Blocks:** — · **Later:** Phase 4 demo
- **Evidence:** Owner decision; gating design recorded.

#### DR-27 · Q-27 — Unavailable navigation
- **Status:** Open · **Class:** A
- **Recommended default:** Hide unimplemented destinations; show explicit "not configured" where a route exists.
- **Reason:** Avoids dead links and fake success.
- **Alternatives:** Disabled with explanation; roadmap label; hide entirely.
- **Technical consequence:** Route map marks availability; no inert controls.
- **Business consequence:** Scope is honest but partly invisible.
- **Approver:** Project owner · **Blocks:** — · **Later:** Phase 4 UI
- **Evidence:** Owner decision; route-map convention.

#### DR-30 · Q-30 — Demo avatars/photos
- **Status:** Open · **Class:** A
- **Recommended default:** Generated fictional avatars only.
- **Reason:** Avoids privacy and licensing risk.
- **Alternatives:** Licensed stock; initials; none.
- **Technical consequence:** No dependency on image licensing.
- **Business consequence:** Neutral, obviously fictional presentation.
- **Approver:** Project owner (legal advisory) · **Blocks:** — · **Later:** Phase 4 UI
- **Evidence:** Owner decision; licence record if any asset is used.

#### DR-G01 — Six-phase roadmap consolidation
- **Status:** Owner-directed (documentation only) · **Class:** A
- **Recommended default:** Retain six phases; original twelve in Annex A.
- **Reason:** Already directed; preserves traceability.
- **Alternatives:** Return to twelve; renumber without annex.
- **Technical consequence:** Phase 3 is a large backend phase.
- **Business consequence:** None.
- **Approver:** Project owner · **Blocks:** — · **Later:** —
- **Evidence:** Direction dated 2026-12-06 in `IMPLEMENTATION_ROADMAP.md` §2A.

#### DR-G02 — Deliverable naming and mapping
- **Status:** Recommended — not approved · **Class:** A
- **Recommended default:** Adopt `PHASE_3_DELIVERABLE_MAPPING.md` as canonical.
- **Reason:** One source of truth prevents duplicate documents.
- **Alternatives:** Keep original names and add new; original only.
- **Technical consequence:** Documentation deliverables follow canonical names.
- **Business consequence:** No delivery impact.
- **Approver:** Project owner (engineering advisory) · **Blocks:** — · **Later:** —
- **Evidence:** Owner approval of the mapping.

### 4.2 Class B — Technical architecture decisions

#### DR-18 · Q-18 — Break-glass duration and review
- **Status:** Open · **Class:** B
- **Recommended default:** 60-minute max, reason, no self-approval, alert, auto-expiry, mandatory review.
- **Reason:** Matches IAM-012; limits blast radius.
- **Alternatives:** 15/30 minutes; severity-based; no break-glass.
- **Technical consequence:** Needs grant persistence, expiry job, alerting, review record.
- **Business consequence:** Emergency access is possible but controlled; unavailable if no second approver.
- **Approver:** Project owner + security · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Owner approval; security note.

#### DR-G03 — Phase 3 schema boundary
- **Status:** Recommended — not approved · **Class:** B
- **Recommended default:** Implement categories A–C; defer D to Phase 4 with additive contract.
- **Reason:** Supports Phase 3 workflows without premature modules.
- **Alternatives:** Full schema now; core HR only; defer all.
- **Technical consequence:** Determines tables, migrations, and test scope.
- **Business consequence:** Phase 4 scope remains available but not built.
- **Approver:** Project owner + engineering · **Blocks:** M3.1 · **Later:** —
- **Evidence:** Approval of `PHASE_3_SCHEMA_BOUNDARY.md`.

#### DR-G04 — Team and TeamMembership gap
- **Status:** Open · **Class:** B
- **Recommended default:** Add `Team` + `TeamMembership`; lead as active lead membership (single source of truth).
- **Reason:** Team scope is otherwise unenforceable.
- **Alternatives:** Derive from Department; ad-hoc managers; restrict TL to self.
- **Technical consequence:** Two new tables; TeamMembership constraints; ERD update.
- **Business consequence:** Enables real team visibility and TL delegation.
- **Approver:** Engineering + HR advisory · **Blocks:** M3.1 · **Later:** —
- **Evidence:** Owner/engineering approval; HR note on team semantics; ERD updated.

#### DR-G05 — Identifier strategy
- **Status:** Open · **Class:** B
- **Recommended default:** UUIDv4 for API-facing entities; no sequential exposure.
- **Reason:** Prevents enumeration; stable external references.
- **Alternatives:** bigint + public UUID; UUIDv7; natural keys.
- **Technical consequence:** Key type for every table; index size trade-off.
- **Business consequence:** Safer external links; negligible user impact.
- **Approver:** Project owner/engineering · **Blocks:** M3.1 · **Later:** —
- **Evidence:** Engineering decision recorded in `DATABASE_DESIGN.md`.

#### DR-G06 — Approval and break-glass persistence
- **Status:** Open · **Class:** B
- **Recommended default:** Add `ApprovalRequest`, `ApprovalDecision`, `BreakGlassGrant`, `BreakGlassReview`; keep Delegation.
- **Reason:** SoD and expiry cannot be enforced with audit events alone.
- **Alternatives:** Per-table approval columns; audit-only; Django permissions only.
- **Technical consequence:** Three new tables (`ApprovalRequest`, `ApprovalDecision`, `BreakGlassGrant`), or four if `BreakGlassReview` is included; service-layer integration; ERD update.
- **Business consequence:** Dual control becomes testable and auditable.
- **Approver:** Engineering + security · **Blocks:** M3.1/M3.2 · **Later:** —
- **Evidence:** Owner/engineering + security approval; Appendix A accepted.

#### DR-G07 — Toolchain baseline
- **Status:** Recommended — not approved · **Class:** B
- **Recommended default:** Python 3.12.10 + Django 5.2 LTS + DRF 3.18.3 + psycopg 3 + PostgreSQL 19.
- **Reason:** LTS support to 2028; Python 3.15 is unsupported by Django 5.2/6.0.
- **Alternatives:** Python 3.15 + Django 6.1; Python 3.14 + 5.2; container later.
- **Technical consequence:** Pins and lockfile; PG19 smoke test.
- **Business consequence:** Predictable maintenance window.
- **Approver:** Project owner/engineering · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Approval of `DEVELOPMENT_ENVIRONMENT_ASSESSMENT.md` baseline.

#### DR-G08 — Version-control baseline
- **Status:** Open (engineering action) · **Class:** B
- **Recommended default:** Initialise Git, `.gitignore`, review before merge.
- **Reason:** No history means no review or rollback.
- **Alternatives:** Another VCS; unversioned (unsafe).
- **Technical consequence:** Repository and CI foundation.
- **Business consequence:** Auditability and recoverability.
- **Approver:** Engineering · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Repository exists; first reviewed commit.

### 4.3 Class C — BN2 business decisions

#### DR-02 · Q-02 — HR authority scope
- **Status:** Open · **Class:** C
- **Recommended default:** Organisation-wide HRM for launch; scope stored as data.
- **Reason:** Simplest launch; configurable later without migration.
- **Alternatives:** Entity-scoped; mixed; org-wide only.
- **Technical consequence:** RoleAssignment scope must be data-driven.
- **Business consequence:** Broader HR access; needs strong audit.
- **Approver:** HR + Executive · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Written HR/executive confirmation of scope model.

#### DR-03 · Q-03 — Second approver
- **Status:** Open · **Class:** C
- **Recommended default:** Executive + separately authorised HRM/SA; never requester/subject/beneficiary.
- **Reason:** Dual control without blocking operations.
- **Alternatives:** Executive only; any two admins; board approval.
- **Technical consequence:** Approver pool configuration; ApprovalDecision enforcement.
- **Business consequence:** Slower but safer privileged changes.
- **Approver:** Executive + HR · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Named pool/policy confirmation.

#### DR-04 · Q-04 — Compensation in initial release
- **Status:** Open · **Class:** C
- **Recommended default:** Include effective-dated compensation; no payroll; highly confidential.
- **Reason:** Needed for HR administration; payroll is out of scope.
- **Alternatives:** Defer; base salary only; components.
- **Technical consequence:** `CompensationRecord` + field group + second approver.
- **Business consequence:** Sensitive data increases privacy obligations.
- **Approver:** Product + HR (+ Finance) · **Blocks:** M3.1 (conditional) · **Later:** —
- **Evidence:** Written product/HR confirmation; payroll exclusion explicit.

#### DR-06 · Q-06 — Legal entities and countries
- **Status:** Open · **Class:** C
- **Recommended default:** One entity/country; fictional labelled development seed; no invented rules.
- **Reason:** Avoids false statutory assumptions.
- **Alternatives:** Multiple entities; multiple countries; defer.
- **Technical consequence:** Seeds/calendars; schema supports multiple entities.
- **Business consequence:** Launch scope and compliance depend on it.
- **Approver:** HR + Legal + Executive · **Blocks:** M3.2 (seed) · **Later:** —
- **Evidence:** Written confirmation of entity/country or explicit "not configured".

#### DR-14 · Q-14 — Manager access to emergency contacts
- **Status:** Open · **Class:** C
- **Recommended default:** No standing access; exceptional, reason-required, audited.
- **Reason:** Minimises privacy exposure while allowing emergencies.
- **Alternatives:** Standing team access; HR-only; subject-initiated.
- **Technical consequence:** Field-level exception path + audit.
- **Business consequence:** Managers may need a workflow in an emergency.
- **Approver:** HR + Legal · **Blocks:** M3.2 · **Later:** —
- **Evidence:** Written HR/legal privacy confirmation.

#### DR-15 · Q-15 — Team Leader approval authority
- **Status:** Open · **Class:** C
- **Recommended default:** Delegation only, date-bounded, capped by delegator.
- **Reason:** Preserves approval hierarchy.
- **Alternatives:** Default team approval; selected types; none.
- **Technical consequence:** Delegation persistence and enforcement.
- **Business consequence:** TLs cannot approve until delegated.
- **Approver:** HR · **Blocks:** M3.2 · **Later:** —
- **Evidence:** HR confirmation of delegation policy.

#### DR-19 · Q-19 — Contractor engagement model
- **Status:** Open · **Class:** C
- **Recommended default:** Employment with `employment_type = contractor`.
- **Reason:** One lifecycle model; avoids premature entity.
- **Alternatives:** Separate engagement entity; agency entity; exclude.
- **Technical consequence:** Employment type field; no new table.
- **Business consequence:** Contractor invoicing/agency needs are out of scope.
- **Approver:** HR + Legal · **Blocks:** M3.1 (conditional) · **Later:** —
- **Evidence:** HR/legal confirmation of classification.

#### DR-20 · Q-20 — Concurrent employments
- **Status:** Open · **Class:** C
- **Recommended default:** Multiple allowed; at most one full-time; HR approval.
- **Reason:** Supports rehire and part-time combinations.
- **Alternatives:** One per person; unlimited; cross-entity only.
- **Technical consequence:** Partial unique constraint + validation.
- **Business consequence:** More complex employment records.
- **Approver:** HR + Legal · **Blocks:** M3.1 (constraint) · **Later:** —
- **Evidence:** HR/legal confirmation of the rule.

#### DR-31 · Q-31 — "Active employee" definition
- **Status:** Open · **Class:** C
- **Recommended default:** `active` + `on_leave` by effective date; exclude other statuses.
- **Reason:** Consistent headcount.
- **Alternatives:** Include onboarding; exclude on-leave; FTE-weighted.
- **Technical consequence:** Query/definition only; no schema change.
- **Business consequence:** KPI consistency.
- **Approver:** HR · **Blocks:** — · **Later:** Phase 4 analytics
- **Evidence:** HR confirmation of the definition.

#### DR-G09 — Phase 2 formal sign-off
- **Status:** Open · **Class:** C
- **Recommended default:** Record all four authorities with dates/evidence; no implementation before.
- **Reason:** Hard entry gate.
- **Alternatives:** Conditional approval for M3.1 design; staged by domain.
- **Technical consequence:** None directly; unlocks all milestones.
- **Business consequence:** Legitimate approval of scope and policy.
- **Approver:** Product, HR, IT/security, Engineering · **Blocks:** all · **Later:** —
- **Evidence:** Completed `PHASE_2_SIGNOFF_REGISTER.md`.

### 4.4 Class D — Legal / regulatory decisions

#### DR-07 · Q-07 — Statutory leave and retention
- **Status:** Open · **Class:** D
- **Recommended default:** Configurable; no invented values; display "not configured".
- **Reason:** Inventing statutory values would be a false compliance claim.
- **Alternatives:** Hard-code one jurisdiction; no leave module; import approved policy.
- **Technical consequence:** Config tables only; leave engine Phase 4.
- **Business consequence:** Leave cannot be calculated until values exist.
- **Approver:** Legal + HR · **Blocks:** — · **Later:** Phase 4
- **Evidence:** Legal/HR written values or explicit "none configured".

#### DR-13 · Q-13 — E-signature provider
- **Status:** Open · **Class:** D
- **Recommended default:** Acknowledgement only; signatures unavailable.
- **Reason:** Legal validity cannot be assumed.
- **Alternatives:** Authorised provider; wet-signature upload.
- **Technical consequence:** No signature integration; acknowledgement record only.
- **Business consequence:** Documents cannot be legally signed in the product.
- **Approver:** Legal + IT · **Blocks:** — · **Later:** Phase 4/5
- **Evidence:** Legal confirmation or explicit deferral.

#### DR-21 · Q-21 — Works councils / representation
- **Status:** Open · **Class:** D
- **Recommended default:** No monitoring; attendance operational only; confirm consultation.
- **Reason:** Consultation obligations are jurisdiction-specific.
- **Alternatives:** Consult before Phase 4; exclude attendance; no-objection record.
- **Technical consequence:** No monitoring fields; attendance deferred.
- **Business consequence:** Attendance may be blocked by consultation.
- **Approver:** Legal + HR · **Blocks:** — · **Later:** Phase 4 attendance
- **Evidence:** Legal/HR confirmation of consultation status.

#### DR-22 · Q-22 — Hosting region and residency
- **Status:** Open · **Class:** D
- **Recommended default:** Local PostgreSQL for development; production region deferred; no compliance claim.
- **Reason:** Residency is a legal/IT obligation.
- **Alternatives:** Single approved region; per-entity region; on-prem.
- **Technical consequence:** Deployment region and backup design (Phase 6).
- **Business consequence:** Affects legal exposure and latency.
- **Approver:** Legal + IT · **Blocks:** — · **Later:** Phase 6
- **Evidence:** Legal/IT confirmation of region or deferral.

#### DR-23 · Q-23 — Audit retention period
- **Status:** Open · **Class:** D
- **Recommended default:** 12-month configurable engineering default; explicitly not a legal statement; purge disabled.
- **Reason:** Audit write path does not need a final period.
- **Alternatives:** 24/36 months; jurisdiction-specific; indefinite.
- **Technical consequence:** RetentionPolicy config; purge job Phase 5.
- **Business consequence:** Storage and investigation trade-off.
- **Approver:** Legal + Security · **Blocks:** — · **Later:** Phase 5 purge
- **Evidence:** Legal/security confirmation or explicit "default not legal".

#### DR-24 · Q-24 — Legal hold at launch
- **Status:** Open · **Class:** D
- **Recommended default:** Model `LegalHold`; enable only if required; no purge in Phase 3.
- **Reason:** Retrofitting a hold after purge exists is risky.
- **Alternatives:** Required with workflow; model only; exclude.
- **Technical consequence:** LegalHold table; purge check.
- **Business consequence:** Compliance readiness.
- **Approver:** Legal · **Blocks:** M3.1 (optional table) · **Later:** Phase 5 purge
- **Evidence:** Legal confirmation of requirement.

#### DR-32 · Q-32 — Candidate retention/anonymisation
- **Status:** Open · **Class:** D
- **Recommended default:** Configurable retention; no default statutory value; purge blocked until approved.
- **Reason:** Candidate data is highly confidential.
- **Alternatives:** 6/12/24 months; delete on request; jurisdiction-specific.
- **Technical consequence:** Consent/retention metadata; purge Phase 5.
- **Business consequence:** Over-retention increases privacy risk.
- **Approver:** Legal + HR · **Blocks:** — · **Later:** Phase 5 purge
- **Evidence:** Legal/HR written retention rule or explicit "blocked".

### 4.5 Class E — Safely deferred decisions

#### DR-05 · Q-05 — Performance reviews
- **Status:** Deferred · **Class:** E
- **Recommended default:** Defer; record `Won't`; no tables.
- **Reason:** No module requirements; high legal sensitivity.
- **Alternatives:** Read-only summaries; full module.
- **Technical consequence:** No performance schema.
- **Business consequence:** No performance data in profile/analytics.
- **Approver:** Project owner + HR · **Blocks:** — · **Later:** future module
- **Evidence:** Confirmation of deferral.

#### DR-11 · Q-11 — Email delivery provider
- **Status:** Open · **Class:** E
- **Recommended default:** Provider interface; dev adapter; reset unavailable unless configured.
- **Reason:** No provider credentials; faking delivery is unsafe.
- **Alternatives:** Transactional provider; SMTP; no email.
- **Technical consequence:** Adapter; conditional reset path.
- **Business consequence:** Password reset may be unavailable.
- **Approver:** Project owner + IT · **Blocks:** M3.2 only if reset enabled · **Later:** Phase 4 notifications
- **Evidence:** Decision or explicit "unavailable".

#### DR-12 · Q-12 — Private object storage
- **Status:** Open · **Class:** E
- **Recommended default:** Storage abstraction; local adapter; production deferred.
- **Reason:** Documents/assets are Phase 4.
- **Alternatives:** S3; Azure Blob; DB storage.
- **Technical consequence:** No upload path in Phase 3.
- **Business consequence:** Documents not production-ready yet.
- **Approver:** Project owner + IT · **Blocks:** — · **Later:** Phase 4
- **Evidence:** Deferral confirmation; no public serving.

#### DR-16 · Q-16 — Performance review visibility
- **Status:** Deferred · **Class:** E
- **Recommended default:** Not applicable; close until a module exists.
- **Reason:** No performance data.
- **Alternatives:** Immediate; after sign-off; never.
- **Technical consequence:** None.
- **Business consequence:** None in current scope.
- **Approver:** HR · **Blocks:** — · **Later:** future module
- **Evidence:** HR confirmation of deferral.

#### DR-25 · Q-25 — Maximum document size
- **Status:** Open · **Class:** E
- **Recommended default:** 25 MB configurable, server-enforced; no uploads in Phase 3.
- **Reason:** Safe default; uploads are Phase 4.
- **Alternatives:** 10 MB; 50 MB; per-category.
- **Technical consequence:** Request-size limit in Phase 4.
- **Business consequence:** Storage/abuse trade-off.
- **Approver:** Project owner + IT · **Blocks:** — · **Later:** Phase 4
- **Evidence:** Deferral/limit confirmation.

#### DR-28 · Q-28 — Browser/device matrix
- **Status:** Open · **Class:** E
- **Recommended default:** Latest two majors + iOS Safari 16+; confirm in Phase 5.
- **Reason:** Phase 3 is API-only.
- **Alternatives:** One major; desktop-only; wider legacy.
- **Technical consequence:** Test matrix only.
- **Business consequence:** Device coverage.
- **Approver:** Project owner + IT · **Blocks:** — · **Later:** Phase 5
- **Evidence:** Matrix confirmation.

#### DR-29 · Q-29 — Access review ownership
- **Status:** Open · **Class:** E
- **Recommended default:** SA + Executive quarterly; evidence retained; feature deferred.
- **Reason:** Governance feature, not Phase 3.
- **Alternatives:** Security only; HR+IT; annual.
- **Technical consequence:** No review feature in Phase 3.
- **Business consequence:** Governance control must exist eventually.
- **Approver:** Security + Executive · **Blocks:** — · **Later:** Phase 5
- **Evidence:** Named owner/cadence or explicit deferral.

---

## 5. Decisions the project owner can resolve

**22 decisions** are within the independent owner's authority (full text and record fields in `docs/PROJECT_OWNER_DECISIONS.md`):

DR-01, DR-05, DR-08, DR-09, DR-10, DR-11, DR-12, DR-17, DR-18, DR-25, DR-26, DR-27, DR-28, DR-30, DR-G01, DR-G02, DR-G03, DR-G04, DR-G05, DR-G06, DR-G07, DR-G08.

These cover product scope, demo/UI, authentication baseline, toolchain, schema boundary, identifier strategy, Team model, and approval/break-glass persistence. For DR-G04 and DR-G06, HR/security input is advisory; the owner approves the technical model, not BN2 organisational policy.

---

## 6. Decisions requiring BN2 stakeholders

**19 decisions** cannot be approved by the project owner. Exact confirmation questions are in `docs/BN2_STAKEHOLDER_DECISIONS.md`.

| Representative | Decisions requiring BN2 decision |
|---|---|
| Product / business | DR-04, DR-06, DR-31 |
| HR | DR-02, DR-03, DR-04, DR-06, DR-07, DR-14, DR-15, DR-16, DR-19, DR-20, DR-21, DR-31, DR-32 |
| IT / security | DR-13, DR-22, DR-23, DR-24, DR-29 |
| Legal / compliance | DR-07, DR-13, DR-21, DR-22, DR-23, DR-24, DR-32 |
| All four sign-off authorities | DR-G09 |

Union (19): DR-02, DR-03, DR-04, DR-06, DR-07, DR-13, DR-14, DR-15, DR-16, DR-19, DR-20, DR-21, DR-22, DR-23, DR-24, DR-29, DR-31, DR-32, DR-G09.

**Advisory cross-checks (not approvals):** BN2 product/IT may also be consulted on owner decisions DR-08, DR-09, DR-10, DR-11, DR-12, DR-18, DR-25, DR-30. Their input informs the owner's decision but does not transfer approval authority. `docs/BN2_STAKEHOLDER_DECISIONS.md` records both required confirmations and advisory cross-checks.

---

## 7. Decisions requiring legal/HR confirmation

**Legal (7 primary):** DR-07 (statutory leave/retention), DR-13 (e-signature validity), DR-21 (works councils), DR-22 (residency), DR-23 (audit retention), DR-24 (legal hold), DR-32 (candidate retention). Legal is also advisory on DR-04, DR-06, DR-14, DR-19, DR-20, DR-30.

**HR (13):** DR-02, DR-03, DR-04, DR-06, DR-07, DR-14, DR-15, DR-16, DR-19, DR-20, DR-21, DR-31, DR-32.

No legal answer may be invented. Where BN2 has no position, the only valid record is "not configured / no decision", with the corresponding limitation.

---

## 8. Decisions safely deferred

**7 decisions** can be postponed without blocking Phase 3, provided the safeguards exist:

| Decision | Target | Safeguard |
|---|---|---|
| DR-05 Performance reviews | Future module | No performance tables; `Won't` recorded |
| DR-11 Email provider | Phase 4 (or M3.2 if reset enabled) | Console adapter; reset explicitly unavailable |
| DR-12 Object storage | Phase 4 | Local adapter; no public file serving |
| DR-16 Performance visibility | Future module | No performance data |
| DR-25 Document size | Phase 4 | No upload endpoints |
| DR-28 Browser matrix | Phase 5 | API-only Phase 3 |
| DR-29 Access review | Phase 5 | No review feature; no claim |

Additionally, these decisions are not Phase 3 blockers even though they are not "deferred" by classification: DR-07, DR-13, DR-21, DR-22, DR-23, DR-24, DR-31, DR-32. They are recorded as limitations until their milestone.

---

## 9. Critical Phase 3 blockers

Ordered by dependency:

| # | Decision | Class | Blocks | Why critical |
|---:|---|---|---|---|
| 1 | DR-G09 Phase 2 sign-off | C | All | Hard entry gate; four authorities |
| 2 | DR-G03 Schema boundary | B | M3.1 | Which tables exist |
| 3 | DR-G04 Team/TeamMembership | B | M3.1 | Team scope otherwise unenforceable |
| 4 | DR-G05 Identifier strategy | B | M3.1 | Every primary key |
| 5 | DR-G06 Approval/break-glass persistence | B | M3.1/M3.2 | SoD and expiry unenforceable |
| 6 | DR-04 Compensation scope | C | M3.1 (conditional) | Determines compensation table |
| 7 | DR-19 Contractor model | C | M3.1 (conditional) | Determines employment entity/type |
| 8 | DR-20 Concurrent employments | C | M3.1 (constraint) | Determines uniqueness rule |
| 9 | DR-G07 Toolchain | B | M3.2 | Project cannot be scaffolded |
| 10 | DR-G08 Version control | B | M3.2 | No review/rollback |
| 11 | DR-01 Role catalogue | A | M3.2 | Permission seed and tests |
| 12 | DR-02 HR scope | C | M3.2 | HR access policy |
| 13 | DR-03 Second approver | C | M3.2 | Dual control policy |
| 14 | DR-08/09/10 Auth baseline | A | M3.2 | Auth path and claims |
| 15 | DR-15 TL authority | C | M3.2 | Delegation policy |
| 16 | DR-18 Break-glass terms | B | M3.2 | Expiry/review rules |
| 17 | DR-14 Emergency contacts | C | M3.2 | Field-level privacy |
| 18 | DR-06 Legal entity/country | C | M3.2 seed | Onboarding/calendar scope |

**Conditional, not Phase 3 blockers:** DR-23 (audit retention) and DR-24 (legal hold) affect the Phase 5 purge design; the audit write path and the optional `LegalHold` model can proceed with the safeguards in `PHASE_3_BLOCKING_DECISIONS.md` §3.1.3.

**Minimum to start M3.1:** DR-G09 + DR-G03 + DR-G04 + DR-G05 + DR-G06 + DR-04 + DR-19 + DR-20.

---

## 10. Milestone readiness snapshot

| Milestone | Ready to start? | Required decisions still open |
|---|---|---|
| 3.1 Database architecture | **No** | DR-G09, DR-G03, DR-G04, DR-G05, DR-G06, DR-04, DR-19, DR-20 (DR-24 optional) |
| 3.2 Integrated backend, security and core HR | **No** | DR-G09, DR-G07, DR-G08, DR-G03, DR-01, DR-02, DR-03, DR-08, DR-09, DR-10, DR-14, DR-15, DR-17, DR-18, DR-G04, DR-G06, DR-04, DR-06, DR-19, DR-20 (DR-11 if reset) |
| 3.3 Quality assurance, security verification and acceptance | **No** | Depends on 3.1 and 3.2 evidence; no new policy decision |

**Consolidation note:** on 2026-12-06, former Milestones 3.2, 3.3, and 3.4 were merged into the single Milestone 3.2, and former 3.5 became Milestone 3.3. The table above reflects the consolidated structure. The approvals required did not decrease; they now gate one integrated milestone.

---

## 11. Recommended approval sequence

### Stage 0 — Project-owner governance (no BN2 dependency)

1. DR-G01 (already owner-directed), DR-G02.
2. DR-G03 schema boundary, DR-G05 identifiers.
3. DR-G07 toolchain, DR-G08 Git.
4. DR-01 roles, DR-08/09/10 auth baseline, DR-17 no-Auditor.
5. DR-18 break-glass, DR-26/27 demo/UI, DR-28 matrix, DR-30 avatars.
6. Confirm deferrals: DR-05, DR-11, DR-12, DR-25.

### Stage 1 — Joint engineering + HR model decisions

7. DR-G04 Team/TeamMembership (HR advisory on team semantics).
8. DR-G06 Approval/break-glass persistence (security advisory).
9. Update `docs/ERD.md` with the accepted additions.

### Stage 2 — BN2 business/HR/legal decisions (before M3.1 or M3.2 as noted)

10. DR-04 compensation scope (product + HR + finance) — before M3.1.
11. DR-19 contractor model (HR + legal) — before M3.1.
12. DR-20 concurrent employment (HR + legal) — before M3.1.
13. DR-02 HR scope, DR-03 second approver — before M3.2.
14. DR-06 legal entity/country (HR + legal + executive) — before M3.2.

### Stage 3 — BN2 IT/security/legal decisions (before M3.2 completion)

15. DR-13, DR-22, DR-23, DR-24, DR-29.
16. DR-14, DR-15, DR-31, DR-32 (HR/legal).
17. DR-21 works councils before Phase 4 attendance.
18. DR-07 statutory leave before Phase 4 leave.
19. DR-16 deferral confirmation.

### Stage 4 — Formal sign-off and gate

20. Update `docs/DECISION_REGISTER.md` with each recorded decision, date, and evidence.
21. Update `docs/PHASE_3_SCHEMA_BOUNDARY.md` and `docs/ERD.md` for approved model changes.
22. Complete `docs/PHASE_2_SIGNOFF_REGISTER.md` (four authorities) = DR-G09.
23. Re-run the Phase 3 entry gate and record the result.

---

## 12. Remaining entry-gate requirements

The gate reopens only when all of the following are recorded:

- [ ] DR-G09: four Phase 2 sign-offs with names, dates, evidence.
- [ ] DR-G03, DR-G04, DR-G05, DR-G06 approved; ERD updated.
- [ ] DR-04, DR-19, DR-20 decided.
- [ ] DR-G07 toolchain and DR-G08 repository actioned.
- [ ] DR-01, DR-02, DR-03, DR-08/09/10, DR-15, DR-18 approved for M3.2.
- [ ] DR-06 approved (or a fictional development seed explicitly authorised) for M3.2.
- [ ] The roadmap, deliverable mapping, and schema boundary approved.
- [ ] No blocking decision marked "assumed" or "silently defaulted".
- [ ] The gate checklist in `docs/PHASE_3_ENTRY_GATE_REPORT.md` re-run and recorded as passed.

**Not required before M3.1:** DR-07, DR-11 (unless reset), DR-12, DR-13, DR-21, DR-22, DR-23 (purge), DR-25, DR-28, DR-29, DR-31, DR-32 — provided the safeguards in `docs/PHASE_3_BLOCKING_DECISIONS.md` §7 are implemented.

---

## 13. Integrity statement

- **No decision status was changed.** No Pending decision became Approved.
- **No approval, signature, or date was fabricated.**
- **No BN2 policy, statutory value, or legal answer was invented.**
- **No employee data or integration was created.**
- **No application code, Django project, model, migration, dependency, or database was created.**
- **No Phase 3 implementation was started.**

The classification is an analytical judgement, not an authority. If a representative disagrees with a classification, the correct action is to record the disagreement and reclassify; do not override the authority boundary.

---

## 14. Document index

| Document | Purpose |
|---|---|
| `docs/DECISION_REGISTER.md` | Authoritative decision status and fields |
| `docs/PHASE_3_BLOCKING_DECISIONS.md` | Milestone blockers, safeguards, and proposed domain changes |
| `docs/PROJECT_OWNER_DECISIONS.md` | 22 owner-resolvable decisions with approval fields |
| `docs/BN2_STAKEHOLDER_DECISIONS.md` | 19 decisions requiring BN2 confirmation |
| `docs/PHASE_2_SIGNOFF_REGISTER.md` | Four-authority Phase 2 sign-off |
| `docs/PHASE_3_SCHEMA_BOUNDARY.md` | Entity boundary and migration order |
| `docs/PHASE_3_GATE_REMEDIATION_REPORT.md` | Prior gate disposition |
| `docs/PHASE_3_CONSOLIDATION_REPORT.md` | Three-milestone consolidation record |
| `docs/PHASE_3_GATE_STATUS_REPORT.md` | Current gate status and remaining approvals |

---

**Prepared by:** Engineering (decision preparation)  
**Implementation status:** Not started — no code, models, migrations, dependencies, database, or tests were created.  
**Approval status:** 0 of 41 decisions approved.

**End of Phase 3 decision preparation report.**

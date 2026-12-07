# BN2 Workforce — Phase 3 Blocking Decisions

**Status:** Decision-preparation document; no decision in this file is approved  
**Date:** 2026-12-06  
**Purpose:** Identify the minimum decisions required before each Phase 3 milestone, so implementation is not blocked by avoidable ambiguity or held up by decisions that can safely wait.  
**Rule:** A decision is only "resolved" when the responsible authority records an explicit decision, date, and evidence reference. A recommendation in this document is not an approval.

---

## 1. How to read this document

Phase 3 has three milestones after the 2026-12-06 consolidation (`docs/IMPLEMENTATION_ROADMAP.md` §3A.3):

| Milestone | Name | What it produces |
|---|---|---|
| 3.1 | Database architecture | PostgreSQL schema, constraints, indexes, migrations, status vocabularies, demo-data strategy, integrity tests |
| 3.2 | Integrated backend, security and core HR development | Django/DRF project, `/api/v1`, sessions/CSRF, RBAC and scopes, field access, SoD, break-glass, organisation, employees, recruitment foundations, onboarding, offboarding |
| 3.3 | Quality assurance, security verification and phase acceptance | Test strategy, executed test report, security verification report, completion report |

> **Consolidation note.** Former Milestones 3.2 (backend foundation), 3.3 (authentication/authorisation) and 3.4 (core HR) were merged into the single Milestone 3.2 on 2026-12-06. Former Milestone 3.5 became Milestone 3.3. The merged milestone is one integrated increment and must not be split back. The consolidation changes structure only; it approves no decision and does not pass the entry gate.

For each milestone, decisions are split into:

- **Hard blockers** — starting the milestone without the decision produces rework, an unenforceable rule, or a data-integrity defect.
- **Conditional blockers** — only block if a particular option is chosen; the default path is safe.
- **Safe to defer** — the milestone can proceed if the limitation is recorded and the correct architectural safeguard exists.

> **Terminology correction.** The preparation brief refers to "DR-G09 — Schema boundary/toolchain". In `docs/DECISION_REGISTER.md`, **DR-G09 is Phase 2 formal sign-off**; the **schema boundary is DR-G03** and the **toolchain is DR-G07**. This document treats all three explicitly so the real gate is not missed.

---

## 2. The single hard gate

**DR-G09 — Phase 2 formal sign-off** blocks *all* Phase 3 work, not one milestone. It is satisfied only by four recorded approvals in `docs/PHASE_2_SIGNOFF_REGISTER.md`:

1. Product owner.
2. HR representative.
3. IT/security representative.
4. Engineering lead.

Until then, no milestone may start. The milestone tables below assume DR-G09 is satisfied and show what else each milestone needs.

---

## 3. Milestone 3.1 — Database architecture

### 3.1.1 Hard blockers

| Decision | Class | Why it blocks 3.1 | Minimum resolution needed | Evidence |
|---|---|---|---|---|
| DR-G03 — Phase 3 schema boundary | B | Determines which tables exist. Without it, migrations encode the wrong scope. | Approve categories A–C and defer category D, or record a different boundary. | Dated project-owner approval of `PHASE_3_SCHEMA_BOUNDARY.md`. |
| DR-G04 — Team / TeamMembership gap | B | `RoleAssignment` allows a Team scope that has no table; Team Leader permissions cannot be enforced. | Approve adding `Team` + `TeamMembership`, or remove Team scope and restrict TL to delegation/self. | Engineering lead + HR lead written decision; ERD updated. |
| DR-G05 - Identifier strategy | B | Every primary key type depends on it; changing later is expensive. | Approve UUIDv4 for API-facing entities (recommended) or an alternative. | Engineering lead decision recorded in `DATABASE_DESIGN.md`. |
| DR-G06 — Approval / delegation / break-glass persistence | B | Mandatory dual control and break-glass expiry need persistent records; audit events alone cannot enforce SoD. | Approve `ApprovalRequest`/`ApprovalDecision`/`BreakGlassGrant` (and optional `BreakGlassReview`) as model extensions. | Engineering lead + security lead written decision; ERD updated. |
| DR-04 — Compensation in initial release | C | Determines whether `CompensationRecord` and its field group exist. | Include (recommended) or defer. If deferred, EMP-007 is reported unimplemented. | Product owner + HR (+ Finance if available) decision. |
| DR-19 — Contractor engagement model | C | Determines whether contractors are `employment_type` values or a separate entity. | Approve `employment_type = contractor` (recommended) or a separate engagement entity. | HR + legal confirmation. |
| DR-20 — Concurrent employments | C | Determines uniqueness constraints (e.g., one full-time employment per person). | Approve "multiple allowed, at most one full-time" or an alternative; constraint is then testable. | HR + legal confirmation. |

### 3.1.2 Conditional blocker

| Decision | Class | Condition | Recommended handling |
|---|---|---|---|
| DR-24 — Legal hold at launch | D | If the project wants a `LegalHold` table in Phase 3 vs adding it additively in Phase 5. | Model the table now with purge disabled (recommended, avoids retrofit). If deferred, record that no purge job exists in Phase 3, which removes the immediate risk. |

### 3.1.3 Safe to defer in 3.1 (with safeguards)

| Decision | Why schema work can proceed | Required safeguard |
|---|---|---|
| DR-01 — Role catalogue | Role/permission tables are generic; the catalogue is seed data at 3.3. | Tables must not hard-code role names; seed is idempotent and versioned. |
| DR-06 — Legal entities / countries | The schema supports multiple entities by design. | No hard-coded country, currency, or statutory rule; seeds are configuration and may be fictional/labelled in development. |
| DR-07 — Statutory leave and retention | No leave tables exist in Phase 3. | Do not create leave-related columns or enums; record "not configured". |
| DR-21 — Works councils | No attendance or monitoring tables exist in Phase 3. | Do not add monitoring fields; attendance remains a Phase 4 decision. |
| DR-23 — Audit retention period | `AuditEvent` and a generic `RetentionPolicy` can exist without a value. | Retention value is nullable/configured; purge is disabled; audit writes are unaffected. |
| DR-32 — Candidate retention period | Candidate consent/retention metadata is nullable. | Do not implement purge; store retention metadata as "not configured". |
| DR-25 — Maximum document size | No file upload in Phase 3. | No upload endpoints; limit configuration deferred. |
| DR-11 - Email provider | No email needed for schema. | No reset/notification tables beyond what Phase 3 requires; adapter chosen in Milestone 3.2. |

**Architectural safeguards that must exist even while these are deferred:**

1. **Closed vocabularies, no free text for status** — so a later decision changes configuration, not the schema.
2. **Nullable/optional decision columns** — retention dates, legal-hold references, country/currency on seeds.
3. **Feature flags disabled by default** — purge, email, SSO, MFA, uploads, break-glass, demo seed.
4. **Additive-change contract** — Phase 4 may add tables/columns but may not rename or drop Phase 3 columns (`PHASE_3_SCHEMA_BOUNDARY.md` §12).
5. **No fake values** — unconfigured policy is stored as null/absent and surfaced as "not configured", never as a guessed statutory value.

---

## 4. Milestone 3.2 — Integrated backend, security and core HR

> This milestone merges the former 3.2 (backend foundation), 3.3 (authentication/authorisation) and 3.4 (core HR). It is one integrated increment and must not be split back. All hard blockers below must be resolved before it starts.

### 4.1.1 Hard blockers

| Decision | Class | Why it blocks 3.2 | Minimum resolution needed | Evidence |
|---|---|---|---|---|
| DR-G07 — Toolchain baseline | B | The project cannot be scaffolded without a supported Python/Django/DRF/PostgreSQL combination. | Approve Python 3.12.10 + Django 5.2 LTS + DRF 3.18.3 + psycopg 3 + PostgreSQL 19 (recommended), or the Python 3.15 + Django 6.1 alternative. | Engineering lead decision; versions pinned in a lockfile before first commit. |
| DR-G08 — Version-control baseline | B / action | No repository means no reviewable history or rollback. | Initialise Git, add `.gitignore`, require review. This is an engineering action, not a policy approval. | Repository exists; first commit reviewed. |
| DR-G03 — Schema boundary | B | Module/app structure and migration order follow the boundary. | Same approval as 3.1. | See §3.1.1. |
| DR-01 — Role catalogue | A | The permission seed and test matrix are built from the role list. | Approve the eight roles (recommended) or add named roles with permission sets. | Project-owner decision; HR advisory recorded. |
| DR-02 — HR authority scope | C | Determines whether HRM is seeded organisation-wide or entity-scoped. | Approve organisation-wide for launch with scope stored as data (recommended). | HR + executive confirmation. |
| DR-03 — Second approver | C | Dual-control rules need an approver pool. | Approve configurable policy with Executive + second authorised HRM/SA, excluding requester/subject (recommended). | Executive + HR confirmation. |
| DR-08 — Identity provider | A | Determines the authentication path and settings. | Approve application-managed accounts and session auth (recommended); SSO deferred behind a flag. | Project-owner decision; IT advisory. |
| DR-09 — MFA at launch | A | Determines auth screens, enrolment, recovery, and claims. | Approve MFA out of scope for launch unless security requires it (recommended). | Project-owner decision with security input. |
| DR-10 — External provisioning | A | Determines whether joiner/leaver flows claim external deactivation. | Approve manual provisioning with recorded intent (recommended). | Project-owner decision; IT advisory. |
| DR-15 — Team Leader authority | C | Determines whether delegation is required at launch and how TL approvals work. | Approve delegation-only authority (recommended). | HR confirmation. |
| DR-17 — Read-only Auditor role | A | Determines the role catalogue and audit-read permissions. | Approve no separate Auditor role; grant scoped audit-read to SA/ITA/HRM (recommended). | Project-owner decision; security/legal advisory. |
| DR-18 — Break-glass duration and review | B | Break-glass enforcement needs duration, reason, approval, expiry, and review rules. | Approve 60-minute maximum, no self-approval, alert, mandatory review (recommended). | Project-owner + security approval. |
| DR-14 — Manager access to emergency contacts | C | Determines field-level access and audit behaviour. | Approve exceptional, reason-required, audited access only (recommended). | HR + legal confirmation. |
| DR-G04 — Team scope | B | Team-scoped role assignment cannot be enforced without it. | Same approval as 3.1. | See §3.1.1. |
| DR-G06 — Approval / break-glass persistence | B | SoD and break-glass cannot be tested without records. | Same approval as 3.1. | See §3.1.1. |
| DR-04 — Compensation scope | C | Determines whether the compensation field group is enforced. | Include as highly confidential (recommended) or defer explicitly with EMP-007 reported unimplemented. | Product + HR (+ Finance) decision. |
| DR-06 — Legal entities / countries at launch | C | Onboarding, calendars, and currency need at least one configured entity. | Approve the launch entity and country, or approve a clearly fictional development entity that is never presented as BN2 policy. | HR + legal (+ executive) confirmation. |
| DR-19 — Contractor model | C | Employee creation must support the approved engagement types. | Same as 3.1. | HR + legal. |
| DR-20 — Concurrent employments | C | Employee lifecycle and rehire tests depend on the rule. | Same as 3.1. | HR + legal. |

### 4.1.2 Conditional blockers

| Decision | Class | Condition | Recommended handling |
|---|---|---|---|
| DR-11 — Email delivery provider | E / C | If password reset or notification email is enabled. | Use a console/file adapter in development and mark reset unavailable unless a provider is approved. Do not fake delivery. |
| DR-24 — Legal hold | D | Only if `LegalHold` is modelled now rather than added additively. | Model now with enforcement disabled (recommended), or defer additively. |
| DR-31 — "Active employee" definition | C | Only if headcount analytics are built in Phase 3. | Phase 3 does not build analytics; record the definition before Phase 4. |
| DR-G02 — Deliverable naming | A | Documentation deliverables must use canonical names. | Adopt `PHASE_3_DELIVERABLE_MAPPING.md`; otherwise the same names apply as working titles. |

### 4.1.3 Safe to defer in 3.2

| Decision | Why implementation can proceed | Required safeguard |
|---|---|---|
| DR-05 — Performance reviews | No performance module in scope. | No performance tables; record `Won't` for the initial release. |
| DR-07 — Statutory leave | Leave engine is Phase 4. | No leave tables; status vocabulary closed; no invented entitlements. |
| DR-12 — Object storage | Documents/assets are Phase 4. | Storage abstraction only; no upload or public serving path. |
| DR-13 — E-signature | Signatures are Phase 4/5. | Acknowledgement only; no signature claim. |
| DR-16 — Performance review visibility | No performance data exists. | No visibility rule implemented; close until a module exists. |
| DR-21 — Works councils | Attendance is Phase 4. | No monitoring fields; consultation confirmed before Phase 4 attendance. |
| DR-22 — Hosting region | Production is Phase 6. | Local PostgreSQL only; no compliance claim. |
| DR-23 — Audit retention | Audit write path does not depend on the retention period. | Append-only audit; purge disabled; configurable value null/"not configured". |
| DR-25 — Document size | No upload in Phase 3. | No upload endpoints; limit deferred to Phase 4. |
| DR-26 — Demo environment | Phase 3 uses development/test settings only. | No production demo mode; any seed is environment-gated. |
| DR-27 — Unavailable navigation | No frontend in Phase 3. | No UI routes; explicit "not configured" for any referenced capability. |
| DR-28 — Browser matrix | API-only Phase 3. | Test matrix deferred to Phase 5. |
| DR-29 — Access review | Governance feature is Phase 5. | No review feature; no claim. |
| DR-30 — Demo avatars | No UI in Phase 3. | No image assets in Phase 3. |
| DR-32 — Candidate retention | Purge is Phase 5. | Consent/retention metadata stored as "not configured"; no purge. |

---

## 5. Milestone 3.3 — Quality assurance, security verification and phase acceptance

This milestone introduces no new policy decision. It cannot start until Milestones 3.1 and 3.2 are complete with evidence.

### 5.1.1 Hard prerequisites

| Prerequisite | Why it blocks 3.3 | Evidence |
|---|---|---|
| Milestone 3.1 complete | There is no schema to test, and migration/integrity evidence is missing. | Approved 3.1 deliverables and executed migration tests. |
| Milestone 3.2 complete | There is no API, authentication, authorisation, or HR workflow to verify. | Working build, OpenAPI schema, and 3.2 test evidence. |
| DR-G09 recorded | Phase 3 cannot be accepted while the phase entry gate is failed. | Completed `PHASE_2_SIGNOFF_REGISTER.md`. |
| No unresolved critical defect | Acceptance must not conceal a known security or data-integrity defect. | Defect log with dispositions. |

### 5.1.2 Conditional

| Decision | Condition | Handling |
|---|---|---|
| DR-28 — Browser matrix | Only if any browser-based verification is attempted in Phase 3. | Phase 3 is API-only; defer the matrix to Phase 5 and state so. |

### 5.1.3 Required evidence

- `docs/TEST_STRATEGY.md`
- `docs/TEST_REPORT.md` (executed results, environment, commands, defects)
- `docs/SECURITY_VERIFICATION_REPORT.md`
- `docs/PHASE_3_COMPLETION_REPORT.md`

A passing statement without executed evidence is not acceptance.

---

## 6. Critical path

The shortest legitimate path to starting Milestone 3.1:

```text
DR-G09 (Phase 2 sign-off, four authorities)
        │
        ▼
DR-G03  schema boundary ─┐
DR-G04  Team gap         ├─ engineering + project owner
DR-G05  identifiers      │
DR-G06  approval/break-glass
        │
        ▼
DR-04  compensation scope ─┐
DR-19  contractor model    ├─ HR (+ legal/finance)
DR-20  concurrent employment
        │
        ▼
Milestone 3.1 may start
```

Milestone 3.2 adds its own decisions (toolchain/Git; role catalogue/HR scope/identity; legal entity/contractor), but none of them require re-opening the schema if the safeguards in §3.1.3 are implemented. Milestone 3.3 adds no policy decision; it requires evidence.

**Decisions that must never be silently defaulted:** DR-G09, DR-G04, DR-G05, DR-G06, DR-04, DR-19, DR-20, and (if break-glass is offered) DR-18.

---

## 7. Safeguards for deferred decisions (cross-milestone)

| Safeguard | Implementation expectation | Applies to |
|---|---|---|
| Explicit "not configured" state | A capability that has no approved configuration returns a documented unavailable response; never a fake success. | Email, SSO, MFA, uploads, purge, break-glass, analytics |
| Nullable policy fields | Statutory/retention values stored as null until approved; no invented values. | DR-07, DR-23, DR-32 |
| Closed enums with configuration table | Status and type vocabularies are code-level closed lists; configurable values live in settings/seed. | All status workflows |
| Feature flags default-off | Every unapproved capability is disabled by default and cannot be enabled in production without the decision reference. | Integrations, demo mode |
| Additive-only Phase 4 contract | New nullable FKs and new tables only; no rename/drop of Phase 3 columns. | Document/asset linkage, attendance, leave |
| Audit of deferral | The limitation is recorded in `PHASE_3_COMPLETION_REPORT.md` as "not implemented — decision deferred". | All deferred decisions |

---

## 8. Appendix A — Proposed domain-model changes for DR-G04 and DR-G06

> These are documentation-level proposals. No Django model, migration, or application code is created. They become part of the model only when DR-G04 and DR-G06 are approved and `docs/ERD.md` is updated in the same change record.

### A.1 Why these entities are needed

- `RoleAssignment.scope_type` already permits `Team`, and the Team Leader role depends on a team boundary. Without a `Team` table the scope cannot be resolved.
- Phase 3 must enforce dual control (compensation, privileged roles, offboarding archive, highly confidential grants) and break-glass expiry/review. Audit events record that something happened; they cannot hold pending approval state or enforce expiry.

### A.2 Team

| Aspect | Proposal |
|---|---|
| Responsibility | An operational grouping inside one Department, used for Team-scope permissions and team visibility. |
| Key attributes | `id`, `organisation_id`, `department_id`, `name`, `code`, `description`, `effective_from`, `effective_to`, `status` (`draft` / `active` / `archived`). |
| Relationships | N—1 Organisation; N—1 Department; 1—N TeamMembership; referenced by RoleAssignment when `scope_type = team`. |
| Ownership | HRM creates/renames/archives; Department Manager manages teams within their department; SA configures. |
| Lifecycle | `draft` → `active` → `archived`. Archive requires no active memberships and no active team-scoped role assignments. |
| Invariants | `code` unique within department; department must be active; `effective_to` null or > `effective_from`; a team cannot span legal entities (inherited from department); archived team cannot receive new memberships. |
| Permissions | `team.view@department`, `team.manage@department`, `team.view@team` (member), `team.manage@organisation` (HRM/SA). |

**Design note — single source of truth for the team lead.** Do **not** add a `lead_employment_id` column to `Team`. Model the lead as a `TeamMembership` with `membership_role = lead` and a partial unique constraint (one active lead per team). A denormalised lead column would create two sources of truth that can disagree.

### A.3 TeamMembership

| Aspect | Proposal |
|---|---|
| Responsibility | Effective-dated membership of an Employment in a Team, including the lead role. |
| Key attributes | `id`, `team_id`, `employment_id`, `membership_role` (`member` / `lead` / `deputy`), `effective_from`, `effective_to`, `status` (`scheduled` / `active` / `ended`), `created_by_user_id`. |
| Relationships | N—1 Team; N—1 Employment; optional N—1 UserAccount (creator). |
| Ownership | Department Manager or HRM within department scope; employee may read own memberships. |
| Lifecycle | `scheduled` → `active` → `ended`. Ended rows are retained; no hard delete. |
| Invariants | No overlapping active membership for the same `(team_id, employment_id)`; employment must be `active` or `on_leave` when membership starts; at most one active `lead` per team; membership cannot cross legal entities; ending a membership does not delete history. |
| Permissions | `team.membership.view@team`, `team.membership.manage@department`, self-read for own record. |

**Foreign-key behaviour:** `Team.department_id` uses `PROTECT`; `TeamMembership.team_id` and `employment_id` use `PROTECT`; ending is a status/date change, not deletion.

### A.4 ApprovalRequest

| Aspect | Proposal |
|---|---|
| Responsibility | A cross-cutting request for a decision that requires one or more approvers. It does **not** replace the module's own state machine; it records the authorisation gate. |
| Key attributes | `id`, `organisation_id`, `resource_type`, `resource_id`, `action_code` (e.g. `compensation.change`, `role.assign.privileged`, `offboarding.archive`, `document.grant.highly_confidential`), `requested_by_user_id`, `subject_employment_id` (nullable), `payload_summary` (redacted JSON), `required_approvals` (int), `status` (`pending` / `approved` / `rejected` / `cancelled` / `expired`), `created_at`, `expires_at`. |
| Relationships | N—1 Organisation; N—1 UserAccount (requester); optional N—1 Employment (subject); 1—N ApprovalDecision. |
| Ownership | Created by the actor performing the underlying action, through the service layer only. |
| Lifecycle | `pending` → `approved` / `rejected` / `cancelled` / `expired`. Terminal requests are immutable; a reversal is a new request. |
| Invariants | `required_approvals ≥ 1`; privileged actions require 2; requester cannot be the sole approver; subject cannot approve; `payload_summary` contains no secrets, full ID numbers, compensation values, or document contents; an approved request does not by itself mutate the resource — the service must re-check the module state machine. |
| Permissions | Creation governed by the underlying action permission; decide requires `approval.decide@scope`; view limited to requester, eligible approvers, and HRM/SA per policy. |

### A.5 ApprovalDecision

| Aspect | Proposal |
|---|---|
| Responsibility | An immutable record of one approver's decision on one request. |
| Key attributes | `id`, `approval_request_id`, `approver_user_id`, `decision` (`approved` / `rejected` / `abstained`), `reason`, `decided_at`, `authority_scope_type`, `authority_scope_id`, `delegation_id` (nullable), `request_id` (correlation ID). |
| Relationships | N—1 ApprovalRequest; N—1 UserAccount; optional N—1 Delegation. |
| Ownership | Written only by the approver through the approval service. |
| Lifecycle | Created in a terminal state; never updated. A changed decision is a new request/decision. |
| Invariants | Approver ≠ requester; approver ≠ subject where the rule applies; approver must hold the permission at the correct scope at decision time; one decision per approver per request; delegation recorded when used; rejection requires a reason. |
| Permissions | `approval.decide@scope`; `approval.view@scope`. |

### A.6 BreakGlassGrant

| Aspect | Proposal |
|---|---|
| Responsibility | Time-bound emergency elevation with a mandatory reason, alert, automatic expiry, and mandatory review. |
| Key attributes | `id`, `organisation_id`, `requester_user_id`, `granted_user_id`, `permission_set` (explicit codes or role/field-group set), `scope_type`, `scope_id`, `reason`, `status` (`requested` / `active` / `expired` / `revoked` / `reviewed`), `starts_at`, `expires_at`, `approved_by_user_id` (nullable), `alert_sent_at`, `revoked_at`, `created_at`. |
| Relationships | N—1 Organisation; N—1 UserAccount (requester and grantee); optional N—1 UserAccount (approver); 1—0..1 BreakGlassReview. |
| Ownership | Requested by a privileged administrator; approved by a different privileged administrator; reviewed by security/leadership. |
| Lifecycle | `requested` → `active` → `expired` / `revoked` → `reviewed`. A scheduled job expires grants and raises an alert. |
| Invariants | `expires_at − starts_at` ≤ approved maximum (recommended 60 minutes); reason mandatory; requester cannot self-approve; the grant cannot exceed the requested minimum permission set; role-catalogue administration cannot be obtained through break-glass; every use is audited; a review is required before the grant is closed. |
| Permissions | `breakglass.request@organisation` (privileged admins), `breakglass.approve@organisation` (separate), `breakglass.review@organisation` (security/executive). |

**Failure mode:** if no second privileged administrator is available to approve, break-glass must be unavailable. The system must not fall back to self-approval.

### A.7 BreakGlassReview — is it justified?

**Yes, if break-glass is offered at launch.** IAM-012 and SOD-10 require post-use review. Without a review record, "reviewed" is only an audit comment that cannot be queried, counted, or used to block closure. Keep it as a separate table:

| Aspect | Proposal |
|---|---|
| Responsibility | Records the mandatory post-use review outcome for one break-glass grant. |
| Key attributes | `id`, `break_glass_grant_id`, `reviewer_user_id`, `outcome` (`justified` / `not_justified` / `needs_follow_up`), `findings`, `reviewed_at`, `follow_up_actions`. |
| Relationships | N—1 BreakGlassGrant; N—1 UserAccount (reviewer). |
| Invariants | Reviewer ≠ requester and ≠ grantee; exactly one review per grant; grant cannot reach `reviewed` without a review; `not_justified` triggers an incident follow-up record. |
| Permissions | `breakglass.review@organisation`. |

If break-glass is deferred entirely, neither `BreakGlassGrant` nor `BreakGlassReview` is created; privileged recovery is handled by two administrators with normal audited grants.

### A.8 Delegation (existing, to be made explicit)

The matrix already defines the fields; Phase 3 should persist them:

`delegator_user_id`, `delegate_user_id`, `permission_set` (subset), `scope_type`, `scope_id` (subset), `starts_at`, `ends_at`, `reason`, `status`, `created_by_user_id`.

Invariants: delegate ≠ delegator; delegated permissions and scope are subsets of the delegator's effective authority; date-bounded; no re-delegation by default; delegation never transfers compensation, identity-document, or medical field access; delegated approvals record both identities.

### A.9 Relationships summary

```text
Organisation 1─N Team N─1 Department
Team 1─N TeamMembership N─1 Employment
UserAccount 1─N ApprovalRequest 1─N ApprovalDecision
UserAccount 1─N BreakGlassGrant 1─0..1 BreakGlassReview
UserAccount 1─N Delegation (delegator) / 1─N Delegation (delegate)
RoleAssignment ── scope reference → Organisation | LegalEntity | Department | Team | Self
```

### A.10 Permission additions

| Permission | Applies to | Default holders |
|---|---|---|
| `team.view@team` | Read team and own membership | Team members |
| `team.manage@department` | Create/rename/archive teams, manage membership | DM, HRM |
| `team.manage@organisation` | Configure teams across entities | HRM, SA (dual control for privileged changes) |
| `approval.view@scope` | Read approval requests/decisions | Requester, approvers, HRM/SA per policy |
| `approval.decide@scope` | Record a decision | Roles with the underlying approval authority |
| `breakglass.request@organisation` | Request emergency access | SA, ITA (policy-bound) |
| `breakglass.approve@organisation` | Approve emergency access | A different SA/EX |
| `breakglass.review@organisation` | Review emergency use | Security lead, Executive |

These permissions follow the matrix naming convention and must be added to the catalogue only when the corresponding decision is approved.

### A.11 Effect on the migration order

The additions fit the existing order in `PHASE_3_SCHEMA_BOUNDARY.md`:

1. Team joins group 2 (organisation/department).
2. ApprovalRequest/ApprovalDecision/BreakGlassGrant/BreakGlassReview join group 5 (after UserAccount/Role/RoleAssignment).
3. TeamMembership joins group 2 or group 3 depending on the Employment FK; if Employment does not yet exist, create TeamMembership in group 6 after Employment and backfill nothing.
4. Delegation is already in group 4.

No existing table must be renamed or dropped.

---

## 9. Approval checklist for this document

This document is a plan, not an approval. It is complete when:

- [ ] DR-G09 approvals are recorded.
- [ ] The hard blockers for Milestone 3.1 are approved with evidence.
- [ ] DR-G04 and DR-G06 are approved and `docs/ERD.md` is updated.
- [ ] The conditional blockers for 3.1 are decided (include/defer).
- [ ] The hard blockers for integrated Milestone 3.2 are approved with evidence.
- [ ] The safe deferrals are recorded in `PHASE_3_COMPLETION_REPORT.md` when Phase 3 is reported.
- [ ] The Phase 3 entry gate is re-run and recorded as passed.

---

**End of Phase 3 blocking decisions.**

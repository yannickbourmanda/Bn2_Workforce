# BN2 Workforce — Phase 3 Entry-Gate Report

**Date:** 2026-12-06  
**Gate:** Phase 3 — Core System Architecture & Backend Development  
**Verdict:** **FAILED — implementation is blocked.** Phase 2 is complete as documentation but is **not approved**, and a majority of the decisions it identifies as Phase 3 blockers remain unresolved. Per the Phase 3 entry-gate stop condition and `docs/IMPLEMENTATION_ROADMAP.md` §20, no models, migrations, project scaffolding, or API code were created.  
**Historical note (2026-12-06):** Phase 3 was later reduced from five milestones to three. This report is retained as the original gate record; see `docs/PHASE_3_GATE_STATUS_REPORT.md` for current status and `docs/PHASE_3_CONSOLIDATION_REPORT.md` for the milestone mapping.

---

## 1. Gate checks

| # | Check | Result | Evidence |
|---:|---|---|---|
| 1 | Six Phase 1 documents inspected | Pass | `FRONTEND_AUDIT.md`, `DESIGN_TOKENS.md`, `COMPONENT_ARCHITECTURE.md`, `FRONTEND_ARCHITECTURE.md`, `TECHNICAL_DEBT.md`, `IMPLEMENTATION_ROADMAP.md` all present (status: Phase 1 deliverable) |
| 2 | Ten Phase 2 documents inspected | Pass | All ten required documents present |
| 3 | Updated `IMPLEMENTATION_ROADMAP.md` read | Pass, but **the roadmap has not been updated** | Status is still "Phase 1 deliverable"; §6 defines Phase 3 as data model only; §20 says Phase 2 awaits approval |
| 4 | Phase 2 formally approved | **Fail** | `PHASE_2_COMPLETION_REPORT.md` §13: all five sign-offs **Pending**; closing line: "It is not approved, and Phase 3 has not started." SRS §1.4 requires product, HR, IT/security, and engineering sign-off. `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` §9 approval checklist is entirely unchecked. |
| 5 | Blocking decisions resolved | **Fail** | See §3 and §4 below |
| 6 | Approved requirements consistent with proposed architecture | Not assessable (nothing approved); two scope conflicts identified | See §5 |

**Conclusion:** the entry gate is not satisfied. Implementation must not begin.

---

## 2. Documents reviewed

| Phase | Documents |
|---|---|
| Phase 1 (6) | `FRONTEND_AUDIT.md`, `DESIGN_TOKENS.md`, `COMPONENT_ARCHITECTURE.md`, `FRONTEND_ARCHITECTURE.md`, `TECHNICAL_DEBT.md`, `IMPLEMENTATION_ROADMAP.md` |
| Phase 2 (10) | `SOFTWARE_REQUIREMENTS_SPECIFICATION.md`, `STAKEHOLDER_AND_USER_ROLES.md`, `ROLE_PERMISSION_MATRIX.md`, `BUSINESS_WORKFLOWS.md`, `DOMAIN_MODEL.md`, `ERD.md`, `NON_FUNCTIONAL_REQUIREMENTS.md`, `ASSUMPTIONS_AND_OPEN_QUESTIONS.md`, `SCREEN_REQUIREMENTS_MAPPING.md`, `PHASE_2_COMPLETION_REPORT.md` |

Document status observed:

- SRS: **Proposed for review and approval** (208 requirements; 140 Must).
- Role permission matrix: **Proposed model** — "must be approved before implementation."
- ERD: **Conceptual** — §7.2 states its ten open questions "must be resolved in Phase 3 before migrations are written."
- Domain model: **Phase 2 deliverable**, with 12 open modelling questions (§15).
- Assumptions register: 32 open questions, each with a proposed default but no recorded approval.
- Phase 2 completion report: **Complete; awaiting review and approval.**

---

## 3. Blocking business decisions requiring approval

These are the decisions the Phase 2 documents explicitly mark as blocking Phase 3. The "proposed default" column reproduces the Phase 2 proposal; it is **not** an approved decision.

| ID | Decision required | Why it blocks Phase 3 | Proposed default (not approved) |
|---|---|---|---|
| Q-01 | Is the eight-role model sufficient, or is Recruiter/Finance/Auditor needed? | Role, permission, and seed data model | Eight roles |
| Q-02 | Is HR authority organisation-wide or legal-entity-scoped? | Scope model and row-level access | Organisation-wide; entity scope supported |
| Q-04 | Is compensation in the initial release? | Employee schema, field groups, sensitive-data controls | Included, highly restricted |
| Q-05 | Are performance reviews in scope? | Employee/profile schema and field groups | Deferred |
| Q-06 | Which countries/legal entities are in scope at launch? | Entity seeds, time zones, calendars, retention | One entity/country |
| Q-07 | Statutory leave and retention rules | Leave schema and purge policy | Configurable; no invented values |
| Q-15 | Do Team Leaders have default approval authority? | Approval model and permission matrix | Delegation only |
| Q-17 | Is a read-only Auditor role required? | Role catalogue and audit access | No |
| Q-19 | Are contractors a separate engagement type? | Employment model | Employment type `contractor` |
| Q-20 | Can one person hold concurrent employments? | Person/Employment cardinality and constraints | Allowed with approval; not concurrent full-time |
| Q-21 | Are works councils/employee representatives involved? | Attendance/monitoring data model | No monitoring; confirm |
| Q-23 | Audit retention period | Audit schema and purge job | 12 months, configurable |
| Q-24 | Is legal hold required at launch? | Deletion/archival constraints | Model it; enable if required |
| Q-26 | Is a demo environment with visible banner required? | Seed/fixture and environment policy | Yes; gated seed |
| Q-31 | Definition of "active employee" for analytics | Status vocabulary and reporting queries | Status active/on leave, effective date |
| Q-32 | Candidate retention/anonymisation period | Candidate schema and purge rules | Configurable; no legal claim |

### 3.1 Decisions that become blocking under the proposed consolidated Phase 3 scope

The Phase 3 prompt folds authentication, authorisation, and core HR into this phase (roadmap Phases 5–6). That pulls the following forward from "Phase 5" to **blocking now**:

| ID | Decision required | Impact |
|---|---|---|
| D-04 / Q-08 | Session-cookie auth with CSRF; app-managed accounts at launch; SSO deferred | Authentication implementation |
| Q-03 | Who is the second approver for compensation and privileged roles? | Dual-control enforcement (Milestone 3.3 E) |
| Q-09 | Is MFA required at launch? | Auth scope and UX |
| Q-10 | Is external provisioning authorised? | Offboarding/access-revocation records |
| Q-18 | Break-glass duration and review process | Time-limited grant mechanism |
| D-07 | One organisation, multiple legal entities, no multi-tenancy | Organisation schema |

Without explicit answers or formally recorded approved defaults, Milestones 3.1 and 3.3 cannot be built to a defensible standard.

---

## 4. Additional approval items from the Phase 2 checklist

`ASSUMPTIONS_AND_OPEN_QUESTIONS.md` §9 requires all of the following before Phase 3:

- [ ] Roles and scopes approved (`STAKEHOLDER_AND_USER_ROLES.md`, `ROLE_PERMISSION_MATRIX.md`)
- [ ] Legal entity/country scope confirmed or explicitly defaulted
- [ ] Compensation/performance scope confirmed
- [ ] Identity provider decision recorded
- [ ] Retention and leave policy approach approved as configurable
- [ ] Demo-data policy approved
- [ ] Q-01 to Q-10 answered or assigned an approved default
- [ ] Risk register reviewed by product/security
- [ ] SRS and workflows signed off by product, HR, IT/security, and engineering

None is recorded as complete.

---

## 5. Scope and architecture conflicts requiring a change-control decision

These are not technical defects; they are governance conflicts between the Phase 3 prompt and the Phase 1/2 baseline.

1. **Phase numbering / consolidation conflict.**  
   The approved roadmap defines:
   - Phase 3 = data model, permissions, API contract;
   - Phase 4 = Django/DRF foundation;
   - Phase 5 = authentication and authorisation;
   - Phase 6 = domain APIs.  
   The Phase 3 prompt consolidates all of these into one phase. `IMPLEMENTATION_ROADMAP.md` explicitly says "Do not begin implementation work out of order" and "No backend or frontend implementation should begin before Phase 2 is approved." Adopting the consolidated definition requires a recorded change-control decision under `ASSUMPTIONS_AND_OPEN_QUESTIONS.md` §8, and an update to the roadmap.

2. **Deliverable naming conflict.**  
   Roadmap Phase 3 requires `docs/DATABASE_DESIGN.md`, `docs/PERMISSION_ENFORCEMENT.md`, `docs/STATUS_VOCABULARIES.md`, and `docs/DEMO_DATA.md`. The Phase 3 prompt requires `DATABASE_ARCHITECTURE.md`, `BACKEND_ARCHITECTURE.md`, `API_STANDARDS.md`, `AUTHENTICATION_AND_SESSION_SECURITY.md`, `AUTHORIZATION_IMPLEMENTATION.md`, `CORE_HR_IMPLEMENTATION.md`, `SECURITY_IMPLEMENTATION.md`, `TESTING_STRATEGY.md`, plus a completion report. One naming scheme must be approved; otherwise evidence will be split across duplicate documents.

3. **Schema scope ambiguity.**  
   Milestone 3.1 says to translate the approved domain model (which covers attendance, leave, tasks, documents, assets, recruitment, notifications). Rule 8 says not to fully implement those modules in Phase 3. This needs an explicit boundary: either (a) create full foundational tables now with no business APIs, or (b) create only organisation/identity/employee/onboarding/offboarding tables and defer the rest to Phase 4.

4. **"Approved eight roles" vs "proposed eight roles."**  
   The prompt states eight roles are approved. Phase 2 states they are proposed and Q-01 is open. The implementation must not record them as approved without sign-off.

5. **Architecture consistency otherwise confirmed.**  
   Django + DRF + PostgreSQL + `/api/v1`, session auth, UTC storage, archive-not-delete, and no multi-tenancy all align with D-03, D-04, D-07, D-11, D-12. No contradiction was found there.

---

## 6. Repository and environment readiness

| Item | Finding |
|---|---|
| Product code | None. Repository contains only `docs/`, `Design/` (23 Stitch HTML screens + design-system sheet), and `.playwright-cli/`. |
| Django project | Does not exist |
| Dependency manifests | None (`requirements.txt`, `pyproject.toml`, `package.json` absent) |
| Version control | Not a git repository |
| Python | 3.15.2 available |
| PostgreSQL client | `psql` not on `PATH`; no PostgreSQL server verified |
| Migration baseline | None |

Because no backend exists, the "inspect existing code" step of each milestone has no code to inspect. Milestone 3.1 would create the first Django project, which the roadmap assigns to Phase 4. This reinforces that the consolidated scope needs explicit approval rather than assumption.

Environment risks for later execution:

- Python 3.15 is newer than the versions supported by current stable Django releases; a supported interpreter (e.g. 3.12/3.13) will likely be required.
- A running PostgreSQL instance (local, container, or managed) must be available before migrations can be verified.
- Docker is not confirmed as available.

---

## 7. What may and may not proceed

**Permitted without further approval (non-implementation):**

- Read-only review and correction of Phase 2 documentation.
- Drafting ADRs for decisions already recorded as proposed defaults.
- Preparing a decision log for sign-off.

**Not permitted until the gate passes:**

- Creating the Django project or applications.
- Writing models or migrations.
- Creating database schemas or seed fixtures.
- Implementing authentication, permissions, or API endpoints.
- Claiming any milestone complete.

This follows the prompt's stop condition and the roadmap's hard dependency: *Phase 3 requires approved Phase 2 requirements.*

---

## 8. Required actions to clear the gate

1. **Record Phase 2 approval.** Product owner, HR lead, IT/security lead, and engineering lead sign the Phase 2 completion report (or provide a written approval referencing the document set).
2. **Resolve the 16 Phase 3 blocking decisions** in §3 — either accept the proposed default explicitly per item, or record a different decision — and update the decision log in `ASSUMPTIONS_AND_OPEN_QUESTIONS.md`.
3. **Resolve the five consolidated-scope decisions** in §3.1 if the consolidated Phase 3 definition is retained.
4. **Approve the phase consolidation and deliverable naming** via change control, and update `IMPLEMENTATION_ROADMAP.md`.
5. **Decide the Phase 3 schema boundary** (full foundational schema vs core HR only).
6. **Confirm the technical environment**: supported Python version, PostgreSQL availability, and whether containerisation is permitted.

Once items 1–3 are recorded, Milestone 3.1 can begin with a stable basis: PostgreSQL schema design, Django models, migrations, constraints, indexes, and database integrity tests, with every decision traceable to an approved requirement or an explicitly approved default.

---

**Prepared by:** Engineering (Phase 3 entry review)  
**Implementation status:** Not started — no code, models, migrations, dependencies, or tests were created.

# BN2 Workforce — Phase 3 Deliverable Mapping

**Status:** Consolidation reference; no deliverable or decision is approved by this document  
**Date:** 2026-12-06  
**Purpose:** Map every Phase 3 deliverable to the consolidated three-milestone structure. No deliverable is silently discarded.  
**Authority:** The three-milestone structure is recorded in `docs/IMPLEMENTATION_ROADMAP.md` §2A.4 and `docs/PHASE_3_CONSOLIDATION_REPORT.md`. Deliverable naming remains **DR-G02** in `docs/DECISION_REGISTER.md` and is still Pending.

---

## 1. Naming authority

The consolidated names in this document are canonical for Phase 3. Original names remain valid only as historical references in Annex A of `docs/IMPLEMENTATION_ROADMAP.md` and in the historical table in §5 below. Teams must not create a second document under an old name.

The user-directed consolidation replaced the earlier naming split. In particular:

- `DATABASE_DESIGN.md` is a single canonical document again; it absorbs the former `DATABASE_ARCHITECTURE.md` + `DATABASE_SCHEMA.md` split.
- `STATUS_VOCABULARIES.md` and `DEMO_DATA.md` are required Phase 3 deliverables again.
- `TEST_STRATEGY.md` replaces `TESTING_STRATEGY.md`.
- `TEST_REPORT.md` and `SECURITY_VERIFICATION_REPORT.md` are new required Phase 3 deliverables.

---

## 2. Milestone 3.1 — Database Architecture

| # | Deliverable | Required content | Relationship to existing documents |
|---:|---|---|---|
| 1 | `docs/DATABASE_DESIGN.md` | PostgreSQL design principles; entity/table design; keys and identifier strategy; constraints; indexes; archival/deactivation behaviour; UTC conventions; migration strategy; integrity-test plan | Absorbs the former `DATABASE_ARCHITECTURE.md` + `DATABASE_SCHEMA.md` split. Derives from `DOMAIN_MODEL.md`, `ERD.md`, and `PHASE_3_SCHEMA_BOUNDARY.md` |
| 2 | `docs/ERD.md` | Entity-relationship model updated only for approved model changes (for example the Team gap, DR-G04) | Existing Phase 2 document; retained as the relationship source. Any change must be recorded, not silent |
| 3 | `docs/DOMAIN_MODEL.md` | Entity responsibilities, attributes, relationships, lifecycle, invariants, ownership | Existing Phase 2 document; retained as the conceptual source of truth |
| 4 | `docs/STATUS_VOCABULARIES.md` | Closed status/type vocabularies for every Phase 3 entity and workflow state | Reinstated as a separate deliverable. `DOMAIN_MODEL.md` §9 remains conceptual authority; the implementation list must match it |
| 5 | `docs/DEMO_DATA.md` | Fictional development/demo data strategy; environment gating; labelling; no real employee data; no production seeding | Reinstated. A strategy is required in Phase 3; no demo seed is executed unless separately approved (DR-26) |
| 6 | Migration documentation | Migration order, dependencies, rollback/forward policy, additive-change contract, and integrity-test mapping | Lives in `DATABASE_DESIGN.md` and beside the migrations; the plan and executable migrations must not diverge |

**Boundary:** categories A–C of `docs/PHASE_3_SCHEMA_BOUNDARY.md` only. Workforce-module entities remain in Phase 4.

---

## 3. Milestone 3.2 — Integrated Backend, Security and Core HR Development

This milestone replaces former Milestones 3.2, 3.3 and 3.4. The deliverables below are one integrated set; they must not be split back into separate milestones.

| # | Deliverable | Required content | Relationship to existing documents |
|---:|---|---|---|
| 7 | `docs/BACKEND_ARCHITECTURE.md` | Modular-monolith boundaries; layering; settings; logging; `/api/v1`; health; request IDs; audit foundations | Expands the original `BACKEND_SETUP.md` and Phase 4 §7.3 |
| 8 | `docs/API_STANDARDS.md` | Versioning, response envelope, errors, pagination, filtering, ordering, OpenAPI, auth contract | Consolidates SRS GEN-005/GEN-008 and roadmap Phase 4 |
| 9 | `docs/AUTHENTICATION_AND_SESSION_SECURITY.md` | Sessions, cookies, CSRF, password hashing/reset, expiry, revocation, deactivation, provider abstraction, threat notes | Expands the original `AUTH.md` and AUTH-001 to AUTH-014 |
| 10 | `docs/AUTHORIZATION_IMPLEMENTATION.md` | RBAC, scopes, ownership, field groups, workflow-state rules, SoD, break-glass, privileged-access controls, enforcement tests | Implements `ROLE_PERMISSION_MATRIX.md`; replaces `PERMISSION_ENFORCEMENT.md` |
| 11 | `docs/CORE_HR_IMPLEMENTATION.md` | Organisation, departments, teams, employees, employment, profiles, recruitment foundations, candidates, onboarding, offboarding, status management, history, approvals, access lifecycle | Covers ORG, EMP, REC, ONB, OFF, AUD requirements implemented in Phase 3 |
| 12 | `docs/SECURITY_IMPLEMENTATION.md` | Implemented controls, threat model, secret management, logging rules, privileged operations, review evidence | Expands the original `SECURITY.md`; does not replace Phase 5 hardening |
| 13 | Working implementation | Django project, models, migrations, OpenAPI schema, service layer, seed/configuration scaffolding, and executed test evidence | Must not exist until the Phase 3 entry gate passes |

---

## 4. Milestone 3.3 — Quality Assurance, Security Verification and Phase Acceptance

| # | Deliverable | Required content | Relationship to existing documents |
|---:|---|---|---|
| 14 | `docs/TEST_STRATEGY.md` | Unit, integration, API, authentication, authorisation, scope-isolation, workflow, database-integrity, security, regression, documentation, and acceptance testing approach; environments; data policy | Replaces `TESTING_STRATEGY.md`; consolidates NFR-TEST and former Milestone 3.5 obligations |
| 15 | `docs/TEST_REPORT.md` | Executed results only: pass/fail counts, environment, date, commands, evidence references, defects, and limitations | New required deliverable. Must distinguish verified, partially verified, not implemented, and deferred |
| 16 | `docs/SECURITY_VERIFICATION_REPORT.md` | Session/CSRF/IDOR/exposure/injection/input/privilege/dependency review results; unresolved risks; sign-off conditions | New required deliverable. No penetration test may be claimed unless actually commissioned |
| 17 | `docs/PHASE_3_COMPLETION_REPORT.md` | Milestone-by-milestone completion status, evidence index, deferred items, residual risks, and phase-acceptance recommendation | Existing requirement; now records the three-milestone structure |

**Rule:** A milestone is not complete because code or documents exist. Completion requires executed evidence and recorded approval.

---

## 5. Historical deliverable mapping

Read old references through this table.

| Original deliverable | Original source | Consolidated treatment |
|---|---|---|
| `DATABASE_DESIGN.md` | Roadmap Phase 3 §6.3 | **Canonical in 3.1**; single document covering architecture and schema |
| `DATABASE_ARCHITECTURE.md` + `DATABASE_SCHEMA.md` | Earlier consolidation | **Retired as separate names**; merged into `DATABASE_DESIGN.md` |
| `STATUS_VOCABULARIES.md` | Roadmap Phase 3 §6.3 | **Canonical in 3.1**; no longer merged into other documents |
| `DEMO_DATA.md` | Roadmap Phase 3 §6.3 | **Canonical in 3.1** as a strategy; no demo seed without DR-26 approval |
| `PERMISSION_ENFORCEMENT.md` | Roadmap Phase 3 §6.3 | Renamed/expanded to `AUTHORIZATION_IMPLEMENTATION.md` |
| `BACKEND_SETUP.md` | Roadmap Phase 4 §7.3 | Renamed/expanded to `BACKEND_ARCHITECTURE.md` + repository README |
| `AUTH.md` | Roadmap Phase 5 §8.3 | Renamed/expanded to `AUTHENTICATION_AND_SESSION_SECURITY.md` |
| `SECURITY.md` (initial) | Roadmap Phase 5 §8.3 | Renamed/expanded to `SECURITY_IMPLEMENTATION.md` |
| `TESTING_STRATEGY.md` | Earlier consolidation | **Renamed to `TEST_STRATEGY.md`** |
| `TEST_REPORT.md` | New in consolidation | Required in 3.3 |
| `SECURITY_VERIFICATION_REPORT.md` | New in consolidation | Required in 3.3 |
| OpenAPI schema v0 | Roadmap Phase 4 §7.3 | Generated artifact + `API_STANDARDS.md` |
| Per-module API docs | Roadmap Phase 6 §9.3 | 3.2 modules documented in `CORE_HR_IMPLEMENTATION.md` + OpenAPI; Phase 4 modules documented in Phase 4 |
| Module test suites | Roadmap Phase 6 §9.3 | `TEST_STRATEGY.md` + executed tests recorded in `TEST_REPORT.md` |
| Phase 3/4/5/6 exit gates | Annex A | Consolidated into the Phase 3 gate in `IMPLEMENTATION_ROADMAP.md` §3A.3 |

---

## 6. Documents retained unchanged

These Phase 1/2 documents remain authoritative and are **not** overwritten by Phase 3:

- `docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md`
- `docs/STAKEHOLDER_AND_USER_ROLES.md`
- `docs/ROLE_PERMISSION_MATRIX.md` (requirements source; implementation document is separate)
- `docs/BUSINESS_WORKFLOWS.md`
- `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md` (decision register tracks approval state)
- `docs/NON_FUNCTIONAL_REQUIREMENTS.md`
- `docs/SCREEN_REQUIREMENTS_MAPPING.md`
- `docs/PHASE_2_COMPLETION_REPORT.md`
- All six Phase 1 documents

`docs/ERD.md` and `docs/DOMAIN_MODEL.md` may be updated only when an approved implementation decision requires a model change. The update must be recorded in the same change as the decision.

---

## 7. Deliverables deliberately deferred

| Deliverable | Deferred to | Reason | Re-entry condition |
|---|---|---|---|
| Demo seed/fixtures for workforce modules | Phase 4 | Modules are not implemented in Phase 3; fixtures would be speculative | Phase 4 implementation and DR-26 approval |
| Per-module docs for attendance, leave, tasks, documents, assets, notifications, analytics | Phase 4 | Modules not implemented in Phase 3 | Module implementation |
| Frontend-generated API types | Phase 4 | No frontend in Phase 3 | Stable OpenAPI v1 and Phase 4 start |
| Retention/purge runbook | Phase 5 | Purge jobs are a hardening activity | DR-23/DR-24 approval and Phase 5 |
| Penetration-test report | Phase 5 (only if commissioned) | No test has been performed | Authorised engagement; must not be claimed earlier |

`DEMO_DATA.md` itself is **not** deferred: the strategy is a 3.1 deliverable. Only the execution of demo seeding is deferred.

---

## 8. Cross-reference rule

When a Phase 1/2 or historical Phase 3 document refers to an old name, read it as:

| Original reference | Read as |
|---|---|
| `DATABASE_ARCHITECTURE.md` | `DATABASE_DESIGN.md` (architecture sections) |
| `DATABASE_SCHEMA.md` | `DATABASE_DESIGN.md` (schema sections) |
| `PERMISSION_ENFORCEMENT.md` | `AUTHORIZATION_IMPLEMENTATION.md` |
| `STATUS_VOCABULARIES.md` | `STATUS_VOCABULARIES.md` (canonical again) |
| `DEMO_DATA.md` | `DEMO_DATA.md` (strategy; seed deferred) |
| `BACKEND_SETUP.md` | `BACKEND_ARCHITECTURE.md` + repository README |
| `AUTH.md` | `AUTHENTICATION_AND_SESSION_SECURITY.md` |
| `SECURITY.md` | `SECURITY_IMPLEMENTATION.md` |
| `TESTING_STRATEGY.md` | `TEST_STRATEGY.md` |

---

## 9. Consistency statement

- No decision status changed.
- No deliverable is marked complete.
- No document was created under an old and a new name in parallel.
- The three-milestone structure is the current plan; the twelve-phase roadmap remains preserved in Annex A of `docs/IMPLEMENTATION_ROADMAP.md`.

---

**End of deliverable mapping.**

# BN2 Workforce — Implementation Roadmap

**Status:** Phase 1 deliverable; revised 2026-12-06 during Phase 3 entry-gate remediation  
**Scope:** Ordered delivery plan from this audit to a production workforce platform  
**Current structure:** Six consolidated phases (see §2A and §3). The original twelve-phase definitions are retained verbatim in Annex A for traceability.  
**Rule:** Complete each phase's exit gate before starting the next. Do not begin implementation work out of order. Where Annex A conflicts with §3A, §3A governs.

---

## 1. Purpose

This roadmap converts the Phase 1 findings into a sequenced delivery plan. It exists because the export cannot be "converted" safely in one step:

- Every navigation link is dead.
- Auth and data layers do not exist.
- The domain model is not yet defined.
- Several screens claim integrations and legal rules that are unverified.

The plan therefore builds **requirements → data → backend → auth → modules → frontend foundation → screen migration → hardening**, with explicit gates.

---

## 2. Guiding principles

1. **Requirements before code.** Do not build a screen whose domain rules are unknown.
2. **Backend authority.** The API enforces authentication, authorization, validation, and audit. The frontend presents and requests.
3. **Design freeze.** The extracted token system is the visual contract. No new palette, typography, or component language.
4. **No fake behaviour.** Every control either works, or is explicitly unavailable with an explanation.
5. **Incremental, testable slices.** Each phase produces something verifiable.
6. **Evidence-based completion.** A phase is done only when its gate is met and results are recorded.
7. **Demo data is labelled.** Fictional data is never presented as real company data.

---

## 2A. Document control and six-phase consolidation

### 2A.1 Approved structure

The project is organised into **six major phases**:

1. Frontend Audit & Architecture.
2. Requirements & Domain Modelling.
3. Core System Architecture & Backend.
4. Workforce Modules & Frontend Development.
5. Integration, Testing & Quality Assurance.
6. Deployment & Production Readiness.

This structure was directed by the project owner in the Phase 3 remediation instruction dated 2026-12-06 and is recorded as **DR-G01** in `docs/DECISION_REGISTER.md`. The direction covers the documentation and sequencing structure only. It does **not** approve the Phase 2 requirements, roles, policies, or any open decision.

### 2A.2 Consolidation map

| Original phase | Original name | Consolidated into | Treatment |
|---:|---|---|---|
| 1 | Frontend audit and architecture | Phase 1 | Unchanged; complete |
| 2 | Requirements and domain model (SRS) | Phase 2 | Unchanged; sign-off still pending |
| 3 | Data model and domain design | Phase 3 | Merged; deliverables renamed/mapped |
| 4 | Backend foundation | Phase 3 | Merged |
| 5 | Authentication and authorization | Phase 3 | Merged |
| 6 | Core domain modules (API) | Phase 3 (organisation, employees, recruitment foundations, onboarding, offboarding, audit) + Phase 4 (attendance, tasks, leave, documents, assets, notifications, analytics, audit read API) | Split |
| 7 | Frontend foundation | Phase 4 | Merged |
| 8 | Screen migration and integration | Phase 4 | Merged |
| 9 | Security and privacy hardening | Phase 5 | Merged |
| 10 | Testing and accessibility | Phase 5 | Merged |
| 11 | Performance and resilience | Phase 5 | Merged |
| 12 | Documentation and deployment | Phase 6 | Renamed |

### 2A.3 Supersession rules

1. **Sections 4–15 of this document are retained as Annex A** for traceability. They describe the superseded twelve-phase sequence and must not be used to plan work.
2. **Section 3A is the current execution sequence.** Where Annex A and §3A differ, §3A governs.
3. All original workstream coverage, deliverables, and exit criteria are preserved: Annex A retains the full original text, and §3A maps each superseded phase to its new home.
4. Old phase numbers must not appear in new project plans, tickets, or reports without the consolidated mapping.
5. Deliverable names are resolved by `docs/PHASE_3_DELIVERABLE_MAPPING.md`; the original names must not be recreated as parallel documents.
6. Phase 3 implementation remains blocked until the Phase 2 sign-off register is complete and the blocking decisions in `docs/DECISION_REGISTER.md` are approved or explicitly defaulted.

### 2A.4 Phase 3 milestone consolidation (2026-12-06)

Phase 3 was reduced from **five** milestones to **three** by project-owner direction, recorded in `docs/PHASE_3_CONSOLIDATION_REPORT.md`:

| Former milestone | Former name | New milestone | Treatment |
|---:|---|---|---|
| 3.1 | Database architecture | 3.1 | Unchanged in intent; deliverables now named `DATABASE_DESIGN.md`, `ERD.md`, `DOMAIN_MODEL.md`, `STATUS_VOCABULARIES.md`, `DEMO_DATA.md`, plus migration documentation |
| 3.2 | Backend foundation | 3.2 | **Merged** into the integrated milestone |
| 3.3 | Authentication and authorisation | 3.2 | **Merged** into the integrated milestone |
| 3.4 | Core HR implementation | 3.2 | **Merged** into the integrated milestone |
| 3.5 | Quality and acceptance | 3.3 | Renumbered; now the phase-acceptance milestone |

Rules for the consolidated structure:

1. **Milestone 3.2 is one integrated increment.** It must not be split back into the former 3.2/3.3/3.4 milestones in plans, tickets, or reports.
2. **No scope was removed by consolidation.** The merged scope, security rules, and exit criteria are preserved in §3A.3.
3. **This is a structure change only.** It does not approve any decision, sign-off, schema boundary, toolchain, or implementation start. The Phase 3 entry gate remains failed until the approvals in `docs/PHASE_3_GATE_STATUS_REPORT.md` are recorded.
4. **Historical references remain valid for traceability** when read through this table and `docs/PHASE_3_DELIVERABLE_MAPPING.md`.

---

## 3. Phase overview (current)

| Phase | Name | Primary outcome | Gate type |
|---:|---|---|---|
| 1 | Frontend Audit & Architecture | Six evidence-based documents; no application code | Documentation review |
| 2 | Requirements & Domain Modelling | Approved scope, roles, workflows, domain model, ERD, NFRs, decisions | Stakeholder sign-off |
| 3 | Core System Architecture & Backend | PostgreSQL schema; integrated Django/DRF, authentication/authorisation, core HR lifecycle, audit; test and security evidence | Data + security + API gate (Milestones 3.1–3.3) |
| 4 | Workforce Modules & Frontend Development | Attendance, leave, tasks, documents, assets, notifications, analytics; Next.js foundation; all 23 screens on real APIs | Module + per-screen gate |
| 5 | Integration, Testing & Quality Assurance | Security/privacy hardening, E2E and permission testing, accessibility, performance, integration verification | Quality gate |
| 6 | Deployment & Production Readiness | CI/CD, backups, monitoring, runbooks, go-live | Release gate |

Phase 1 and Phase 2 are definition. Phase 3 is the consolidated backend foundation and core HR phase, delivered in three milestones (database; integrated backend/security/core HR; quality and acceptance). Phase 4 delivers the remaining workforce modules and the entire frontend product surface. Phase 5 proves quality and security. Phase 6 makes the system operable.

---

## 3A. Consolidated phase definitions

> **Execution rule.** Phase 3 may not start until the Phase 2 sign-off register is complete and the blocking decisions are resolved. Each later phase may not start until the preceding phase gate is recorded with evidence. Gates are cumulative.

### 3A.1 Phase 1 — Frontend Audit & Architecture (complete)

Unchanged from Annex A §4. Delivered the six Phase 1 documents and the design-token/component baseline. No application code was produced.

**Exit gate:** as Annex A §4.4 (all items checked).

### 3A.2 Phase 2 — Requirements & Domain Modelling (documents complete; approval pending)

Unchanged in content from Annex A §5 and the ten Phase 2 documents. Formal sign-off is recorded in `docs/PHASE_2_SIGNOFF_REGISTER.md`.

**Exit gate (not yet met):**

- Product owner, HR representative, IT/security representative, and engineering/technical architecture sign-off recorded with dates.
- All blocking decisions in `docs/DECISION_REGISTER.md` approved or explicitly defaulted.
- Roadmap consolidation, deliverable mapping, and schema boundary approved (DR-G01 to DR-G03).
- No screen or module planned whose rules remain undefined.

### 3A.3 Phase 3 — Core System Architecture & Backend

**Objective:** Build the secure, maintainable backend foundation and the core HR lifecycle on PostgreSQL, with server-enforced authentication, scoped authorisation, field-level protection, separation of duties, and audit.

**Scope:**

1. **Database architecture (Milestone 3.1).**
   - PostgreSQL relational design derived from the Phase 2 domain model and ERD.
   - Entities, keys, relationships, cardinalities, unique/check constraints, indexes, archival/deactivation behaviour, UTC conventions.
   - UUID identifier strategy, organisation/department/team structures, and employee/employment foundations.
   - Approval and break-glass persistence where approved.
   - Migration strategy and database-integrity tests.
   - Fictional development/demo data strategy.
   - Boundary limited to infrastructure, core platform, and core HR entities per `docs/PHASE_3_SCHEMA_BOUNDARY.md`; workforce-module entities deferred to Phase 4.

2. **Integrated backend, security and core HR development (Milestone 3.2).**
   This milestone merges the former Backend Foundation, Authentication/Authorisation, and Core HR milestones. It is delivered as one integrated increment and must not be split back into separate milestones.

   **A. Backend foundation.**
   - Modular monolith organised by business domain; no empty applications.
   - Thin views, service layer, explicit serializers and validation, central exception handling, transaction management.
   - `/api/v1` routing, pagination/filtering/ordering, consistent response envelope, OpenAPI schema.
   - Development/test/production settings, `.env.example`, secret-management guidance, static/media configuration, structured logging.
   - Health/readiness endpoints, request ID middleware, and audit foundations.

   **B. Authentication and security.**
   - Application-managed accounts; Django sessions with HttpOnly, Secure-in-production, SameSite cookies; CSRF; secure password hashing; reset; expiry and revocation; deactivation.
   - Authentication-provider abstraction; no fake SSO/MFA/SAML/SCIM. No external IdP integration unless it is approved and the required environment exists.
   - Exactly the eight roles in DR-01 (subject to approval), scopes (self/team/department/entity/organisation), field groups, ownership/explicit grants, workflow state, and SoD subtraction.
   - Mandatory authority separation: SA without automatic HR/compensation access; ITA without HR edit or leave approval; HRM without role-catalogue administration; DM/TL limited to scope; employees/interns restricted.
   - Dual control for compensation, privileged roles, offboarding archive, and highly confidential grants; break-glass time-limited and reviewed.
   - Server-side enforcement at API, object, field, workflow, and ownership levels; negative tests.

   **C. Core HR.**
   - Organisation: organisation, legal entities, departments, teams, locations, job titles, reporting relationships, effective-dated assignments.
   - Employees: profiles, identifiers, contact details, employment details, department/title/type/status, manager relationships, employment history, permanent/part-time/intern/contractor support.
   - Recruitment foundations: requisitions, candidate records, approved stages, interviews/offers where approved, conversion to onboarding.
   - Onboarding: processes, templates, checklist tasks, owners, progress, required-document tracking, completion, exceptions, cancellation.
   - Offboarding: requests, approval, responsibilities, equipment-return tracking foundations, access-revocation records, final status, archival.
   - Workflow consistency: state validation, actor authority, permitted transitions, event recording, historical preservation, safe invalid-transition handling.
   - Audit events for critical operations; no destructive deletion of employment or audit history.
   - Conditional functionality (compensation, concurrent employment, legal hold, and similar) is not implemented until its decision is approved.

3. **Quality assurance, security verification and phase acceptance (Milestone 3.3).**
   - Model, constraint, service, API, authentication, permission, scope-isolation, field-access, workflow, audit, negative-security, and migration tests.
   - Security review of sessions, CSRF, IDOR, data exposure, injection, input validation, file-handling foundations, secrets, logging, privileged operations, and dependencies.
   - Performance review of expensive queries, N+1 patterns, justified indexes, pagination, and measured response times under documented local conditions.
   - Documentation verification and acceptance-criteria verification.
   - No milestone is complete from code generation alone; executed evidence is required.

**Deliverables:**

*Milestone 3.1:*
- `docs/DATABASE_DESIGN.md`
- `docs/ERD.md`
- `docs/DOMAIN_MODEL.md`
- `docs/STATUS_VOCABULARIES.md`
- `docs/DEMO_DATA.md`
- Database migration documentation

*Milestone 3.2:*
- `docs/BACKEND_ARCHITECTURE.md`
- `docs/API_STANDARDS.md`
- `docs/AUTHENTICATION_AND_SESSION_SECURITY.md`
- `docs/AUTHORIZATION_IMPLEMENTATION.md`
- `docs/CORE_HR_IMPLEMENTATION.md`
- `docs/SECURITY_IMPLEMENTATION.md`
- Working Django project, models, migrations, OpenAPI schema, and executed test evidence

*Milestone 3.3:*
- `docs/TEST_STRATEGY.md`
- `docs/TEST_REPORT.md`
- `docs/SECURITY_VERIFICATION_REPORT.md`
- `docs/PHASE_3_COMPLETION_REPORT.md`

**Carried-forward criteria from the superseded phases:**

| Original phase | Criteria preserved |
|---:|---|
| 3 | ERD/domain model represented accurately; permission matrix covers every sensitive field and role; status vocabularies are closed lists; retention/purge rules approved or explicitly deferred; fixtures fictional and consistent |
| 4 | Fresh clone → documented setup → migrations → tests pass; CI green; OpenAPI published; no secrets committed; health endpoint works |
| 5 | Unauthenticated → 401; unauthorized → 403 proven by tests; restricted fields absent; reset/login enumeration-safe; no fake success; security review sign-off |
| 6 (included modules) | Each included module's API tested and documented; permission and audit coverage verified; no endpoint returns excess data; contract stable enough for frontend integration |

**Exit gate:**

- [ ] Phase 2 sign-off register complete; blocking decisions resolved.
- [ ] Milestone 3.1 deliverables complete and approved; schema-boundary categories A–C migrated.
- [ ] The integrated Django/DRF project runs from a clean environment.
- [ ] Session authentication, CSRF, password reset, expiry, and revocation work.
- [ ] Eight roles represented; scoped RBAC, field access, SoD, and break-glass enforced server-side.
- [ ] Organisation, employees, recruitment foundations, onboarding, and offboarding workflows pass transition tests.
- [ ] Historical records preserved; audit events written for critical operations.
- [ ] Milestone 3.3 test plan executed with recorded results; negative security tests pass.
- [ ] `TEST_REPORT.md` and `SECURITY_VERIFICATION_REPORT.md` record evidence; no unresolved critical security or data-integrity defect.
- [ ] API documentation and OpenAPI schema available.
- [ ] All Phase 3 documents complete per `docs/PHASE_3_DELIVERABLE_MAPPING.md`.
- [ ] No attendance, leave, task, document, asset, analytics, notification, or frontend implementation has leaked into Phase 3 beyond the approved boundary.

### 3A.4 Phase 4 — Workforce Modules & Frontend Development

**Objective:** Deliver the remaining workforce modules and the complete frontend product surface on real APIs, preserving the Stitch design system.

**Scope:**

1. **Remaining domain APIs (from the original Phase 6):** attendance and corrections; tasks and daily reports; leave types, policies, balances, requests, approvals; documents, versions, classification, grants, acknowledgements; assets, assignments, returns, maintenance; notifications and preferences; settings; analytics aggregates; audit read API.
2. **Frontend foundation (original Phase 7):** Next.js App Router, strict TypeScript, tokens, primitives, shell, typed API client with CSRF/credentials, generated OpenAPI types, permission-aware navigation, auth screens.
3. **Screen migration (original Phase 8):** all 23 designed screens with real data, real states, permissions, validation, and accessibility.

**Deliverables:** module APIs and per-module documentation; OpenAPI v1; Next.js application; component and integration tests; per-screen evidence.

**Carried-forward criteria:** original Phase 6 §9.4 (for remaining modules), Phase 7 §10.3, and Phase 8 §11.4 in Annex A.

**Exit gate:**

- [ ] Every remaining module API tested, documented, permission-checked, and audited.
- [ ] All 23 screens pass the per-screen checklist in Annex A §11.3.
- [ ] No `href="#"`, inert primary action, or fake data in production mode.
- [ ] Auth screens work against the real API.
- [ ] Design tokens match `DESIGN_TOKENS.md`; no Tailwind CDN or remote assets.
- [ ] Link checker and axe checks pass on critical routes.
- [ ] Demo data, if any, is labelled and environment-gated.

### 3A.5 Phase 5 — Integration, Testing & Quality Assurance

**Objective:** Prove security, privacy, correctness, accessibility, and performance with executed evidence; verify integrations only where they are genuinely configured.

**Scope (consolidates original Phases 9–11):**

- Strict CSP and security headers; CSRF/session hardening verification.
- Upload/download security, malware scanning, private storage, signed URLs, sandboxed preview (documents/assets now exist).
- Field-level privacy re-tested end to end; audit-log integrity and access restrictions.
- Retention/purge jobs with dry-run, approval, legal hold, and audit.
- Dependency and secret scanning; rate limiting on auth and sensitive endpoints.
- Remove or flag every unverified integration claim.
- Backend unit/API/permission/audit tests; frontend component/integration tests; E2E for critical workflows.
- Accessibility to WCAG 2.2 AA; responsive and cross-browser verification.
- Performance measurement, N+1 elimination, index review, pagination, caching consistent with privacy, load testing, failure-mode behaviour.

**Carried-forward criteria:** Annex A §12.3, §13.3, §14.3 in full.

**Exit gate:**

- [ ] Security checklist signed off; no `unsafe-inline` in production CSP.
- [ ] Upload/download abuse tests pass; unauthorized field access impossible via API.
- [ ] Critical workflows covered by E2E; CI enforces all suites.
- [ ] No critical/serious axe violations on critical pages; manual accessibility sign-off recorded.
- [ ] Performance targets met or documented with an approved exception.
- [ ] No unverified integration, security, or legal claim displayed.
- [ ] Secrets scan clean; backup/restore and failure modes verified where in scope.

### 3A.6 Phase 6 — Deployment & Production Readiness

**Objective:** Make the system operable and release it safely.

**Scope (original Phase 12):** CI/CD for frontend and backend; environment configuration and secret management; database backup/restore and drills; monitoring, alerting, log retention; runbooks (deploy, rollback, incident, backup restore, provisioning, integration outage); documentation set; go-live checklist and rollback plan; post-launch review.

**Carried-forward criteria:** Annex A §15.3 in full.

**Exit gate:**

- [ ] Clean-environment deployment verified.
- [ ] Rollback tested.
- [ ] Backup restore tested.
- [ ] Monitoring and alerts active.
- [ ] Documentation matches implementation.
- [ ] Go-live sign-off recorded.

---

# Annex A — Superseded phase definitions (reference only)

> **Superseded on 2026-12-06.** Sections 4–15 below are the original twelve-phase definitions. They are retained **for traceability only** and are not the current execution sequence. Use §2A, §3, and §3A above. Where this annex conflicts with §3A, §3A governs. Deliverable names are resolved by `docs/PHASE_3_DELIVERABLE_MAPPING.md`.

---

## 4. Phase 1 — Frontend audit and architecture (complete)

### 4.1 Objective

Produce a complete, evidence-based understanding of the Stitch export and a justified architecture for the rebuild, without starting the rebuild.

### 4.2 Deliverables

- `docs/FRONTEND_AUDIT.md`
- `docs/DESIGN_TOKENS.md`
- `docs/COMPONENT_ARCHITECTURE.md`
- `docs/FRONTEND_ARCHITECTURE.md`
- `docs/TECHNICAL_DEBT.md`
- `docs/IMPLEMENTATION_ROADMAP.md` (this document)

### 4.3 Evidence produced

- 23/23 screens mapped; none missing.
- 23 identical Tailwind configs; tokens extracted.
- 221 anchors; 142 local links; 0 resolve; 79 `href="#"`.
- 5 forms with no submission or validation.
- 15 tables; 0 captions; 0 row scopes.
- 4 working JavaScript behaviours only.
- 24 component annotations across 7 screens.
- 6 design-system component files referenced but absent.
- 0 network calls.
- 73 images using 6 remote URLs.
- 44 `min-h-[1024px]` artifacts.

### 4.4 Exit gate

- [x] All available source inspected.
- [x] All 23 screens accounted for.
- [x] Tokens documented from source.
- [x] Component architecture proposed.
- [x] Navigation and interaction findings documented.
- [x] Technical debt registered with severity.
- [x] Migration risks documented.
- [x] No application rewrite started.

### 4.5 Open items carried forward

These do not block Phase 1 but must be resolved in Phase 2:

- Identity provider (real IdP vs local auth).
- Jurisdictions and legal retention.
- Demo-data policy.
- Handling of navigation destinations with no screen.
- Missing component sticker sheets.
- Avatar licensing.

---

## 5. Phase 2 — Requirements and domain model (SRS)

### 5.1 Objective

Define what the product must do, for whom, under which rules, before modelling data or building APIs.

### 5.2 Work

1. **Scope definition**
   - Confirm the 23 screens as the initial product surface.
   - Confirm which sidebar destinations are in scope, deferred, or removed.
   - Confirm user roles: Super Administrator, CEO/Executive, HR Manager, IT Administrator, Department Manager, Team Leader, Employee, Intern.
   - Confirm countries/entities and employment types.

2. **Workflow specifications**
   - Employee lifecycle: create → onboard → active → change → offboard → archive.
   - Attendance: check-in/out, breaks, corrections, approvals, time zones.
   - Tasks and daily reports: assignment, submission, review.
   - Leave and administrative requests: request, approval, balance, calendar.
   - Documents: upload, version, acknowledge, access, retention, signatures.
   - Assets: allocate, return, maintain.
   - Identity/access: provisioning intent, role assignment, revocation requests.
   - Recruitment: requisition, candidates, stages, decisions.
   - Audit: what is logged, who can view, retention.

3. **Non-functional requirements**
   - Security, privacy, accessibility (WCAG 2.2 AA), performance, availability, backup, retention.
   - Approximate scale (~100 users; confirm growth assumptions).
   - Supported browsers and devices.

4. **Integration decisions**
   - IdP/SSO: confirm provider or defer.
   - Email delivery.
   - File storage.
   - Any payroll/HRIS/asset/identity integrations: explicitly in or out of scope.
   - Every unverified claim from the prototype is either specified as a real integration or removed.

5. **Compliance assumptions**
   - Data residency, retention, consent, access logging.
   - Legal review of labour-law statements.
   - Data minimisation for sensitive fields.

### 5.3 Deliverables

- `docs/SOFTWARE_REQUIREMENTS_SPECIFICATION.md` (functional and cross-cutting requirements).
- `docs/STAKEHOLDER_AND_USER_ROLES.md` (stakeholders, personas, roles, authority).
- `docs/ROLE_PERMISSION_MATRIX.md` (permission, field, classification, approval, and SoD rules).
- `docs/BUSINESS_WORKFLOWS.md` (lifecycle, attendance, leave, documents, identity, recruitment, assets).
- `docs/DOMAIN_MODEL.md` and `docs/ERD.md` (conceptual entities, relationships, invariants).
- `docs/NON_FUNCTIONAL_REQUIREMENTS.md` (measurable engineering targets, not SLAs).
- `docs/ASSUMPTIONS_AND_OPEN_QUESTIONS.md` (assumptions, identity options, decisions, risks).
- `docs/SCREEN_REQUIREMENTS_MAPPING.md` (all 23 screens plus unrepresented destinations).
- `docs/PHASE_2_COMPLETION_REPORT.md` (acceptance status and requirement counts).

### 5.4 Exit gate

- Approved SRS with explicit in/out-of-scope list.
- Confirmed role model and separation of duties.
- Confirmed jurisdiction and retention assumptions (or explicitly deferred with a safe default).
- Confirmed integration list; all unverified claims resolved or marked unavailable.
- No screen is planned whose rules are undefined.
- Blocking open questions answered or assigned an approved default.

### 5.5 Risks

| Risk | Mitigation |
|---|---|
| Scope expands beyond 23 screens and stalls delivery. | Freeze initial scope; defer additions to a backlog. |
| Legal rules are guessed. | Require legal sign-off or an explicit configurable default. |
| Integration scope is assumed. | Mark each integration as available, deferred, or out of scope. |
| Roles remain ambiguous. | Approve a permission matrix before backend design. |

---

## 6. Phase 3 — Data model and domain design

### 6.1 Objective

Translate the SRS into a concrete relational model, permission matrix, and status vocabulary that the backend and frontend can both depend on.

### 6.2 Work

1. **Entity model**
   - Users, employees, employment records, departments, locations/entities, job titles, managers.
   - Onboarding/offboarding processes, checklists, tasks, owners, due dates.
   - Attendance records, breaks, corrections, timesheets.
   - Tasks, daily reports, feedback, attachments.
   - Leave types, balances, requests, approvals, holidays.
   - Documents, versions, categories, access grants, acknowledgements, signatures.
   - Assets, assignments, maintenance, returns.
   - Identity accounts, roles, permissions, access events/revocations.
   - Recruitment requisitions, candidates, stages, interviews, decisions.
   - Audit events.
   - Notifications (if in scope).
   - Sessions and auth-related records.

2. **Rules and constraints**
   - One canonical record per employee; no contradictory identities.
   - Employee ID format and uniqueness.
   - Employment type/status vocabularies.
   - Workflow state machines (onboarding, offboarding, leave, documents, assets).
   - Effective-dated records where history matters (job, manager, compensation, location).
   - UTC timestamps + user time zone.
   - Soft delete/archive vs hard delete.
   - Retention and purge rules.

3. **Permission matrix**
   - Resource × role × action (view, create, edit, approve, revoke, export).
   - Field-level restrictions for sensitive data (compensation, ID numbers, IBAN, DOB, address, emergency contact, exit reasons, audit IPs).
   - Scope rules: self, team, department, entity, organisation.

4. **Sensitive data classification**
   - Public, internal, confidential, restricted.
   - Storage/encryption/masking/retention per class.
   - Audit requirements per class.

5. **Fixtures**
   - One canonical fictional dataset used by all environments.
   - Reserved example domains; no real-looking corporate addresses.
   - Consistent identities, dates, and relationships.
   - Demo banner policy.

### 6.3 Deliverables

- Physical database design and migration plan (`docs/DATABASE_DESIGN.md`), derived from `docs/DOMAIN_MODEL.md` and `docs/ERD.md`.
- Permission enforcement specification (`docs/PERMISSION_ENFORCEMENT.md`), derived from `docs/ROLE_PERMISSION_MATRIX.md`.
- `docs/STATUS_VOCABULARIES.md` (extracted/closed-list implementation reference from `DOMAIN_MODEL.md` section 9).
- Data classification implementation notes (derived from `ROLE_PERMISSION_MATRIX.md` section 5 and `DOMAIN_MODEL.md` section 10).
- `docs/DEMO_DATA.md` (fixture rules).
- Migration plan.

### 6.4 Exit gate

- ERD reviewed and approved.
- Permission matrix covers every sensitive field and every role.
- Status vocabularies are closed lists shared by API and UI.
- Retention and purge rules approved or explicitly deferred.
- Fixtures are internally consistent and clearly fictional.

### 6.5 Risks

| Risk | Mitigation |
|---|---|
| Over-modelling early. | Model confirmed requirements; avoid speculative entities. |
| Sensitive fields scattered across tables without classification. | Classify before building serializers. |
| Status strings drift between apps. | Generate shared enums/types from one source. |
| Demo data contradicts itself again. | Single seed source; automated consistency checks. |

---

## 7. Phase 4 — Backend foundation

### 7.1 Objective

Stand up a secure, testable Django/DRF/PostgreSQL modular monolith with CI and an OpenAPI contract, before domain modules are built.

### 7.2 Work

1. **Project setup**
   - Django project with modular apps per domain.
   - DRF, PostgreSQL, environment-based settings.
   - `/api/v1` versioned routing.
   - Local development via Docker Compose.
   - `.env.example`, no secrets committed.

2. **Platform services**
   - Custom user model.
   - Base model conventions (UUID or stable IDs, created/updated timestamps, soft delete where needed).
   - Pagination, filtering, ordering standards.
   - Error envelope standard.
   - Request ID middleware.
   - Structured logging without PII.
   - Health/readiness endpoints.

3. **Quality infrastructure**
   - pytest + factory_boy (or equivalent).
   - Linting/formatting (ruff/black).
   - Type checks where used.
   - CI: install, migrate, test, lint, OpenAPI schema check.
   - Coverage threshold.

4. **OpenAPI**
   - Schema generated and committed.
   - Contract check in CI.
   - Frontend types generated from it later.

5. **Security baseline**
   - Secure settings, allowed hosts, CORS, CSRF, cookies, password hashing, throttling foundation.
   - Dependency audit.

### 7.3 Deliverables

- Running backend skeleton.
- CI pipeline.
- `docs/BACKEND_SETUP.md`.
- OpenAPI schema v0.
- Baseline tests.

### 7.4 Exit gate

- Fresh clone → documented setup → migrations → tests pass.
- CI green on a clean branch.
- OpenAPI schema published.
- No secrets in the repository.
- Health endpoint works.

### 7.5 Risks

| Risk | Mitigation |
|---|---|
| Framework/version drift. | Pin versions; lockfile; document upgrade policy. |
| Premature microservices. | Stay modular monolith; extract only with measured need. |
| Settings leak secrets. | Environment-only config; secret scan in CI. |
| No contract discipline. | OpenAPI + CI check from day one. |

---

## 8. Phase 5 — Authentication and authorization

### 8.1 Objective

Replace the fake login/reset screens with real, secure authentication and enforce permissions server-side.

### 8.2 Work

1. **Authentication**
   - Session-cookie auth (HttpOnly, Secure, SameSite) or approved OIDC flow.
   - Login, logout, session refresh/expiry, revocation.
   - Password policy, throttling, lockout, generic error messages.
   - Password reset: enumeration-safe, time-limited token, single use, audit.
   - MFA only if a real provider/policy is confirmed.
   - SSO only through a real IdP; otherwise absent/disabled.

2. **Authorization**
   - Roles and permissions from Phase 3.
   - Object- and field-level permission checks.
   - Permission-filtered serializers (restricted fields never sent to unauthorized users).
   - Admin endpoints protected.
   - Audit hooks for security-relevant actions.

3. **Session and CSRF**
   - CSRF cookie/header flow.
   - Idle/absolute timeouts as server policy.
   - Session listing/revocation for the user.
   - Force logout on revocation.

4. **Tests**
   - Auth flow tests, permission matrix tests, 401/403 tests, enumeration tests, rate-limit tests.

### 8.3 Deliverables

- Auth endpoints and tests.
- Permission enforcement across all existing endpoints.
- `docs/AUTH.md` and `docs/SECURITY.md` (initial).
- Updated frontend contract for `/auth/me` and permissions.

### 8.4 Exit gate

- Unauthenticated access to protected endpoints returns 401.
- Unauthorized actions return 403, proven by tests.
- Restricted fields are absent from unauthorized responses.
- Reset and login do not leak account existence.
- No fake success path exists.
- Security review sign-off.

### 8.5 Risks

| Risk | Mitigation |
|---|---|
| Cookie/CSRF misconfiguration across origins. | Same-origin proxy or documented cookie domain; integration tests. |
| Permission logic duplicated in views. | Central permission classes/selectors; matrix tests. |
| IdP scope creep. | Feature-flag SSO; local auth first if IdP is unconfirmed. |
| Session fixation/revocation gaps. | Session rotation on login; immediate revocation checks. |

---

## 9. Phase 6 — Core domain modules (API)

### 9.1 Objective

Deliver the business APIs screen by screen, in dependency order, each with permissions, validation, audit, and tests.

### 9.2 Module order

1. **Organisation** — departments, locations, job titles, reporting lines.
2. **Employees** — records, employment history, directory filters, profile data, restricted fields.
3. **Onboarding** — templates, processes, checklist tasks, ownership, completion.
4. **Offboarding** — processes, clearance, equipment return, revocation requests, archive.
5. **Attendance** — check-in/out, breaks, corrections, timesheets, time zones.
6. **Tasks and daily reports** — assignment, status, reports, feedback, attachments.
7. **Leave and administrative requests** — types, balances, requests, approvals, calendar.
8. **Documents** — metadata, versions, access grants, acknowledgements, signatures, secure storage.
9. **Assets** — inventory, allocation, return, maintenance.
10. **Identity and access** — account records, role assignments, revocation requests/status, security events.
11. **Recruitment** — requisitions, candidates, stages, interviews, decisions.
12. **Analytics** — permission-scoped aggregates only; no raw sensitive exports.
13. **Audit** — append-only event recording and a restricted read API.
14. **Notifications/settings** — if confirmed in scope.

### 9.3 Per-module requirements

- Serializers enforce field-level permissions.
- Validation matches the status vocabulary and business rules.
- Every mutation writes an audit event.
- Pagination/filtering/ordering on all lists.
- Idempotency for retry-prone operations where relevant.
- Tests: happy path, validation, permission, not-found, conflict, audit.
- OpenAPI updated.

### 9.4 Exit gate

- Each module's API is tested and documented.
- Permission and audit coverage verified.
- No endpoint returns more data than the caller is allowed to see.
- Contract is stable enough for frontend integration.

### 9.5 Risks

| Risk | Mitigation |
|---|---|
| Module coupling. | Clear app boundaries; shared services only where justified. |
| N+1 queries. | Query review; select_related/prefetch; performance tests on lists. |
| Audit gaps. | Central audit service; tests assert event creation. |
| Scope creep per module. | Track against SRS; defer extras. |

---

## 10. Phase 7 — Frontend foundation

### 10.1 Objective

Build the frontend platform — tokens, primitives, shell, routing, auth screens — so screen migration is composition, not reinvention.

### 10.2 Work

1. **Project setup**
   - Next.js App Router + strict TypeScript.
   - Build-time Tailwind with extracted tokens.
   - ESLint/Prettier, Vitest, Playwright, axe.
   - `cn()` utility, environment config.

2. **Design foundation**
   - `tokens.ts`, `tokens.css`, `tailwind.config.ts`.
   - Self-hosted Inter, Playfair Display, Material Symbols (subset).
   - Global resets, focus-visible conventions, reduced-motion support.
   - Local fictional avatar assets.

3. **Primitives** (from `COMPONENT_ARCHITECTURE.md`)
   - Button, ButtonLink, IconButton, ActionMenu.
   - FormField, Input, Textarea, Select, Checkbox, RadioGroup, Switch, SearchField, DateField, FileUpload, FormActions.
   - Card, KpiCard, Badge, CountBadge, StatusBadge, Progress, Avatar, Timeline, DefinitionList.
   - Table primitives, DataTable, Pagination, TableToolbar/FilterBar.
   - Tabs, Breadcrumbs.
   - Dialog, ConfirmDialog, Drawer, DropdownMenu, Toast, Alert, EmptyState, ErrorState, PermissionDenied, Skeleton, Spinner.

4. **Layout and shell**
   - AppShell, Sidebar, TopBar, MobileNav, AuthLayout, PageHeader, SectionHeader.
   - `config/navigation.ts` with permission-aware visibility.
   - Typed route map.

5. **Platform integration**
   - Typed API client with CSRF/credentials.
   - Generated OpenAPI types.
   - TanStack Query provider.
   - `Can` permission helper.
   - Error normalization and 401/403 handling.
   - Session-expired flow.

6. **Auth screens**
   - Login, forgot password, reset password, session-expired, permission-denied.
   - No fake SSO/MFA claims.

7. **Foundation routes**
   - `(app)/layout.tsx`, `loading.tsx`, `error.tsx`, `not-found.tsx`.
   - Placeholder pages that render the shell and an explicit "not yet migrated" state (never fake data).

### 10.3 Exit gate

- Style guide page renders all primitives in all states.
- Token values match `DESIGN_TOKENS.md`.
- No Tailwind CDN, no remote fonts/icons/images.
- Shell works at 360/768/1024/1440 with keyboard and screen reader.
- Auth screens work against the real API.
- Link checker passes for all foundation routes.
- Primitive unit/a11y tests pass; results recorded.

### 10.4 Risks

| Risk | Mitigation |
|---|---|
| Primitive scope explodes. | Build only what the 23 screens need; defer speculative components. |
| Visual drift. | Token tests + visual regression against reference screens. |
| Client-boundary creep. | Server Components by default; review `'use client'`. |
| Shell built from one prototype screen. | Build from canonical navigation config. |

---

## 11. Phase 8 — Screen migration and integration

### 11.1 Objective

Migrate all 23 screens onto real APIs with real states, preserving visual design.

### 11.2 Order and rationale

| Order | Screens | Why this order |
|---:|---|---|
| 1 | Login, reset, session-expired, permission-denied | Gate every other screen. |
| 2 | Executive Dashboard | Establishes aggregates, KPI, activity patterns. |
| 3 | Employee Directory, Employee Profile, Add/Edit Employee, Personal Settings | Establishes tables, filters, tabs, forms, sensitive-field handling. |
| 4 | Onboarding Management/Details, Offboarding Management/Details | Establishes checklists, workflows, cross-functional ownership. |
| 5 | Employee Workspace, Task & Daily Reports | Self-service, attendance capture, report forms. |
| 6 | Attendance Management | Time zones, corrections, approvals. |
| 7 | Leave & Administrative Requests | Approval queue, balances, calendar. |
| 8 | Document Management, Document Details | Upload/download, versions, access, signatures. |
| 9 | Asset Management | Inventory, allocation, returns. |
| 10 | Identity & Access Management | Sensitive security data, revocation. |
| 11 | Recruitment Management | Pipeline stages, candidate decisions. |
| 12 | Workforce Analytics, Audit Logs, Department & Organisation | Aggregates, restricted audit, hierarchy. |

### 11.3 Per-screen completion checklist

- [ ] Route exists and is reachable from navigation.
- [ ] Data comes from the API; no production hardcoded records.
- [ ] Every control performs its action or is explicitly unavailable.
- [ ] Permission checks enforced by API and reflected in UI.
- [ ] Loading, empty, no-match, error, 401, 403, 404, 422 states implemented.
- [ ] Forms validated client- and server-side; errors associated.
- [ ] Keyboard and screen-reader paths verified.
- [ ] Responsive at 360/768/1024/1440 with usable tables/actions.
- [ ] Visual parity reviewed against the Stitch screen.
- [ ] Unit/integration tests and a Playwright path exist; results recorded.
- [ ] No console errors; no dead links; no fake success.

### 11.4 Exit gate

- All 23 screens pass the checklist.
- No `href="#"`, no inert primary action, no fake data in production mode.
- Link checker green; axe green on critical pages.
- Demo data (if any) clearly labelled and environment-gated.

### 11.5 Risks

| Risk | Mitigation |
|---|---|
| Screens copied line-by-line into components. | Compose from primitives; reject page-specific copies of shell/tables. |
| Missing design states handled ad hoc. | Use shared state components only. |
| Sensitive data shown to wrong role. | Serializer-level scoping + permission tests per screen. |
| Mobile tables regress. | Per-module responsive strategy tested each screen. |

---

## 12. Phase 9 — Security and privacy hardening

### 12.1 Objective

Close the security and privacy gaps identified in the audit and make them verifiable.

### 12.2 Work

- Strict CSP with nonces; no inline scripts/styles.
- Security headers (HSTS, X-Content-Type-Options, Referrer-Policy, frame-ancestors).
- CSRF and session hardening verified.
- File upload/download security: MIME/extension/content checks, size limits, malware scan, private storage, signed short-lived URLs, sandboxed preview.
- Field-level privacy enforcement re-tested end to end.
- Audit-log integrity and access restrictions.
- Data retention/purge jobs per approved policy.
- Dependency and secret scanning in CI.
- Rate limiting on auth and sensitive endpoints.
- Remove or flag every unverified integration claim.
- Privacy review and data-minimisation pass.

### 12.3 Exit gate

- Security checklist signed off.
- No `unsafe-inline` in production CSP.
- Upload/download abuse tests pass.
- Unauthorized field access impossible via API.
- No unverified security/legal claim displayed.
- Secrets scan clean.

### 12.4 Risks

| Risk | Mitigation |
|---|---|
| CSP breaks inline-dependent UI. | Remove inline scripts during Phase 7/8; stage CSP in report-only first. |
| Malware scanning becomes a bottleneck. | Async scan with quarantine state and clear UX. |
| Retention jobs delete needed data. | Dry-run mode, audit, backups, approval before enable. |

---

## 13. Phase 10 — Testing and accessibility

### 13.1 Objective

Prove correctness, accessibility, and regression safety with executed tests — not claims.

### 13.2 Work

- Backend: unit, API, permission, validation, audit tests; coverage threshold.
- Frontend: component tests, integration tests with mocked API states, visual regression.
- E2E: login/logout, employee CRUD, onboarding, offboarding, attendance, tasks/reports, leave approval, document upload/access, asset allocation, identity revocation, audit view, permission-denied, session-expired.
- Accessibility: axe on all routes; manual keyboard and screen-reader passes for critical workflows; contrast verification; focus order; reduced motion.
- Responsive verification at 360/390/768/1024/1280/1440.
- Cross-browser check on supported browsers.
- Link checker and dead-control audit.

### 13.3 Exit gate

- CI enforces all test suites.
- Critical workflows covered by E2E.
- No critical/serious axe violations on critical pages.
- Manual accessibility sign-off recorded.
- Test results reported from actual runs.

### 13.4 Risks

| Risk | Mitigation |
|---|---|
| Flaky E2E. | Stable selectors, seeded data, isolation, retries with diagnosis. |
| Accessibility treated as a final checkbox. | Continuous axe in CI from Phase 7. |
| Tests mock away real failures. | Contract tests + a staging E2E environment. |

---

## 14. Phase 11 — Performance and resilience

### 14.1 Objective

Meet agreed performance targets and behave safely under failure.

### 14.2 Work

- Measure Core Web Vitals on representative pages.
- Bundle analysis; route-level splitting; remove unused dependencies.
- Server-side pagination everywhere; query/index review; eliminate N+1.
- Image/font/icon optimization.
- Caching strategy consistent with privacy rules.
- Error boundaries, retries, timeouts, offline/network messaging.
- Load test critical endpoints at expected and peak concurrency.
- Backup/restore and failure-mode tests.

### 14.3 Exit gate

- Performance targets met or documented with an approved exception.
- No sensitive data in shared caches.
- Failure modes produce clear, safe UI.
- Backup restore verified.

### 14.4 Risks

| Risk | Mitigation |
|---|---|
| Premature infrastructure. | Optimize measured bottlenecks only. |
| Caching leaks private data. | Default no-store for private data; explicit scoping. |
| Optimization breaks visuals. | Visual regression after changes. |

---

## 15. Phase 12 — Documentation and deployment

### 15.1 Objective

Make the system operable: reproducible deploys, runbooks, backups, and accurate documentation.

### 15.2 Work

- CI/CD: build, test, migrate, deploy frontend and backend.
- Environment configuration and secret management.
- Database backup/restore procedures and drills.
- Monitoring, alerting, log retention.
- Runbooks: deploy, rollback, incident, backup restore, user provisioning, integration outage.
- Documentation set: README, architecture, API, data model, security, operations, contribution guide, ADR log.
- Go-live checklist and rollback plan.
- Post-launch review.

### 15.3 Exit gate

- Clean-environment deployment verified.
- Rollback tested.
- Backup restore tested.
- Monitoring and alerts active.
- Documentation matches implementation.
- Go-live sign-off.

### 15.4 Risks

| Risk | Mitigation |
|---|---|
| Undocumented environment steps. | Infrastructure-as-code or explicit runbooks. |
| No rollback. | Versioned migrations + tested rollback. |
| Docs drift. | Docs updated in the same PR as behaviour changes. |

---

**End of Annex A (original phases 1–12).** The sections below are current, not historical.

---

## 16. Cross-phase dependencies (current)

```text
Phase 1 (Frontend Audit & Architecture)
        │
        ▼
Phase 2 (Requirements & Domain Modelling) ── formal sign-off ──┐
        │                                                       │
        ▼                                                       │
Phase 3 (Core System Architecture & Backend) ◄──────────────────┘
        │   3.1 schema → 3.2 integrated backend/auth/core HR → 3.3 quality
        ▼
Phase 4 (Workforce Modules & Frontend Development)
        │   remaining module APIs + Next.js foundation + 23 screens
        ▼
Phase 5 (Integration, Testing & Quality Assurance)
        │   security/privacy hardening + testing + a11y + performance
        ▼
Phase 6 (Deployment & Production Readiness)
```

Hard dependencies:

- **Phase 3 requires Phase 2 sign-off** recorded in `docs/PHASE_2_SIGNOFF_REGISTER.md`, the blocking decisions in `docs/DECISION_REGISTER.md` resolved, and the schema boundary approved.
- **Phase 4 requires Phase 3 completion**, including a migrated schema, stable `/api/v1` contract, authentication, and core HR APIs.
- **Phase 5 requires Phase 4 feature-complete screens and APIs.** Security testing cannot certify endpoints that do not exist; performance testing cannot certify screens that are not built.
- **Phase 6 requires Phase 5 quality gate**, including security sign-off, test evidence, and performance evidence.
- Work may overlap only where it does not bypass a gate (for example, test automation can be written during Phase 4, but the Phase 5 gate is still required before release).
- The original dependency graph is retained in Annex A §16 for traceability; it is superseded by this section.

---

## 17. Release gates

These release stages now map to the consolidated phases as follows:

| Release stage | Consolidated phase | Meaning |
|---|---|---|
| Alpha (internal) | Phase 3 complete + early Phase 4 | Backend foundation, auth, employees, directory/profile; frontend foundation and auth screens |
| Beta (pilot) | Phase 4 complete + Phase 5 in progress | All 23 screens migrated; security hardening started; no Critical debt open |
| Production | Phase 5 and Phase 6 gates met | Security, accessibility, performance, backup/rollback, and documentation signed off |

### 17.1 Alpha (internal)

- Backend foundation + auth + employees + directory/profile.
- Frontend foundation + auth + those screens.
- No fake data; demo seed allowed and labelled.
- Internal only.

### 17.2 Beta (pilot group)

- All 23 screens migrated.
- Security hardening started; no Critical debt open.
- Accessibility axe-clean on critical paths; manual checks in progress.
- Real workflows usable end to end.

### 17.3 Production (go-live)

- All Critical/High debt closed or formally excepted.
- Security review signed off.
- WCAG 2.2 AA verification recorded.
- Performance targets met.
- Backup/restore and rollback tested.
- No unverified integration or legal claim displayed.
- Documentation and runbooks complete.

---

## 18. Effort and sequencing guidance

No calendar estimates are asserted here because team size, availability, and confirmed scope are unknown. Sequence by dependency and gate, not by date.

Practical guidance (expressed in the consolidated phase names):

- Do not parallelize Phase 2 and screen implementation; requirements churn is the largest waste risk.
- Do not build frontend screens before their API contract is stable.
- Build shared primitives before the second screen that needs them, not after the fifth duplicate.
- Keep each screen migration small enough to review and test in isolation.
- Resist adding screens or integrations not in the approved SRS.

---

## 19. Risks to the roadmap itself

| Risk | Impact | Mitigation |
|---|---|---|
| Requirements churn during Phase 4 screen work. | Rework, slipped gates. | Freeze scope per module; change control. |
| IdP/integration decisions delayed. | Auth and identity screens blocked. | Decide local-auth fallback early; feature-flag integrations. |
| Missing component sheets. | Visual ambiguity. | Reconstruct with design review and visual regression. |
| Legal/compliance review delays. | Retention/leave modelling blocked. | Configurable policies with safe defaults; defer jurisdiction-specific rules. |
| Small team + broad scope. | Slow delivery. | Strict sequencing; defer non-essential destinations. |
| Underestimated data sensitivity. | Privacy incidents. | Classification and field-level permissions before module build. |
| Testing deferred to the end. | Quality debt and rework. | Continuous CI gates from Phase 3 onward. |

---

## 20. Immediate next step (2026-12-06)

**Phase 2 remains unapproved. Phase 3 implementation remains stopped.**

The Phase 2 documents were remediated at the planning level by:

1. `docs/DECISION_REGISTER.md` — all Q-01 to Q-32 decisions, governance gaps, recommended resolutions, and approval owners.
2. `docs/PHASE_2_SIGNOFF_REGISTER.md` — role-by-role approval record, all Pending.
3. `docs/IMPLEMENTATION_ROADMAP.md` — six-phase consolidation with the original sequence preserved in Annex A; Phase 3 reduced to three milestones on 2026-12-06.
4. `docs/PHASE_3_DELIVERABLE_MAPPING.md` — retained/renamed/merged/deferred deliverable mapping.
5. `docs/PHASE_3_SCHEMA_BOUNDARY.md` — Phase 3 vs Phase 4 entity boundary.
6. `docs/DEVELOPMENT_ENVIRONMENT_ASSESSMENT.md` — verified toolchain and environment findings.
7. `docs/PHASE_3_GATE_REMEDIATION_REPORT.md` — remaining blockers and reopening conditions.
8. `docs/PHASE_3_CONSOLIDATION_REPORT.md` — three-milestone consolidation record.
9. `docs/PHASE_3_GATE_STATUS_REPORT.md` — current gate status and remaining approvals.

Next required actions, in order:

1. Complete and sign `docs/PHASE_2_SIGNOFF_REGISTER.md`.
2. Approve or explicitly default every blocking decision in `docs/DECISION_REGISTER.md`.
3. Approve the roadmap consolidation, deliverable mapping, schema boundary, and toolchain baseline.
4. Re-run the Phase 3 entry gate.

**Do not begin Phase 3 implementation — no Django project, models, migrations, dependencies, or database creation — until the reopened gate is recorded as passed.**

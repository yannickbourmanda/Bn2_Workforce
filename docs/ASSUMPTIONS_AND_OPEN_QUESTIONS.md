# BN2 Workforce — Assumptions, Decisions, and Open Questions

**Status:** Phase 2 deliverable  
**Purpose:** Make every assumption visible, record decisions, and list the questions that must be answered before implementation hardens.  
**Rule:** Nothing in this document is a confirmed BN2 SMART GROUP policy unless explicitly marked as confirmed by the product owner. Most items are proposals for an independent product initiative.  
**Approval tracking (added 2026-12-06):** Q-01 to Q-32 are tracked with status, recommended resolution, approver, and evidence in `docs/DECISION_REGISTER.md` (DR-01 to DR-32). This document remains the source of the questions and proposed defaults; the decision register is the source of approval state. Where the two differ on status, the decision register governs.

---

## 1. Status definitions

| Status | Meaning |
|---|---|
| Confirmed | Accepted by the product owner for planning; still not a company policy unless stated. |
| Proposed | Recommended by this SRS; requires approval. |
| Assumption | Treated as true for planning; must be validated or replaced by an approved default. |
| Open | No decision; may block a phase. |
| Deferred | Consciously postponed; not part of the initial release. |

---

## 2. Confirmed planning decisions

These decisions were established in Phase 1/2 and are treated as the planning baseline. They are **product/engineering decisions**, not statements of BN2 SMART GROUP policy.

| ID | Decision | Rationale | Status |
|---|---|---|---|
| D-01 | Build a modular monolith, not microservices. | ~100 users; simplicity, transactional integrity, small team. | Confirmed for planning |
| D-02 | Frontend: Next.js App Router + React + TypeScript. | Server rendering, routing, typed UI, fit for CRUD-heavy enterprise app. | Confirmed for planning |
| D-03 | Backend: Django + Django REST Framework + PostgreSQL. | Mature auth/admin ecosystem, relational integrity, team familiarity assumed. | Confirmed for planning |
| D-04 | API under `/api/v1`. | Versioning and clear contract boundary. | Confirmed for planning |
| D-05 | Session-cookie authentication with CSRF; no JWT in `localStorage`. | Safer default; reduces token theft via XSS. | Proposed |
| D-06 | Preserve the Stitch visual design system exactly (tokens, typography, spacing, radii). | Phase 1 established a coherent design; rewriting it adds risk. | Confirmed for planning |
| D-07 | The 23 designed screens are the initial screen baseline. | Complete screen set; no missing designed screens. | Confirmed for planning |
| D-08 | One organisation with multiple legal entities; no multi-tenancy initially. | No confirmed multi-tenant requirement; avoids complexity. | Proposed |
| D-09 | Application-managed accounts first; SSO/provisioning later behind flags. | No IdP access is assumed. | Proposed |
| D-10 | No fake integrations or fake success paths. | Phase 1 found misleading claims and inert controls. | Confirmed for planning |
| D-11 | No destructive deletion of employment/audit history. | Integrity and audit requirements. | Confirmed for planning |
| D-12 | Store timestamps in UTC; display in configured local time zones. | International workforce. | Confirmed for planning |
| D-13 | Demo data is fictional, labelled, and environment-gated. | Phase 2 brief and Phase 1 findings. | Confirmed |
| D-14 | API types are generated from an OpenAPI schema. | Prevents frontend/backend drift. | Proposed |
| D-15 | No payroll, performance-review authoring, monitoring, or multi-tenancy in the initial release. | Not designed; high risk; explicit `Won't` requirements. | Proposed |

---

## 3. Assumptions

Each assumption has an impact if wrong and a validation path.

| ID | Assumption | Impact if wrong | Validation | Default until resolved |
|---|---|---|---|---|
| A-01 | The initial deployment serves one organisation. | Multi-tenancy would require significant model and security changes. | Product owner confirmation. | Single organisation, organisation reference retained. |
| A-02 | Initial scale is ~100 people, ~30 concurrent users. | Performance and infrastructure targets change. | Confirm headcount and concurrency. | NFR targets in `NON_FUNCTIONAL_REQUIREMENTS.md`. |
| A-03 | There are 1–3 legal entities and 1–5 countries. | Org model and leave/calendar complexity change. | Confirm entity/country list. | Model supports multiple entities; seed one. |
| A-04 | English is the initial UI language. | Localisation effort and content strategy change. | Product decision. | English, externalised strings. |
| A-05 | No statutory leave/retention values are known or approved. | Wrong defaults could create legal exposure. | Legal review. | Configurable policy; explicit "not configured". |
| A-06 | Payroll is out of scope. | Compensation/payroll integration would expand scope. | Confirm with product/finance. | Compensation records only; no payroll. |
| A-07 | Performance-review authoring is out of scope. | Profile/analytics performance data would need a module. | Confirm with HR. | No performance module; profile tab shows unavailable if no data. |
| A-08 | No real identity provider is available at launch. | SSO/SCIM requirements and timeline change. | IT/company confirmation. | Application-managed accounts. |
| A-09 | No legally binding e-signature provider is available. | Document signature workflow changes. | Legal/IT decision. | Acknowledgement only; signatures unavailable. |
| A-10 | An email provider will be selected for reset/notifications. | Auth reset and notifications cannot work. | Infrastructure decision. | Provider-agnostic interface; console/dev adapter only in development. |
| A-11 | Private object storage will be available. | Documents/assets cannot be stored safely. | Infrastructure decision. | Storage abstraction; local dev adapter. |
| A-12 | Document size limit can start at 25 MB (configurable). | Upload UX and storage sizing change. | Confirm with HR/IT. | 25 MB default, configurable. |
| A-13 | Audit retention can start at 12 months (engineering default). | Compliance/retention requirements change. | Legal review. | Configurable; no legal claim. |
| A-14 | Compensation is in scope but highly restricted. | If excluded, employee/analytics requirements change. | Product/HR confirmation. | Included, HR-only, audited. |
| A-15 | Interns are employees with employment type `intern` and the INT application role. | Separate intern model would change records/onboarding. | HR confirmation. | Employment type + role. |
| A-16 | Contractors can be modelled as an employment type initially. | A separate engagement entity may be needed. | Legal/HR confirmation. | Employment type `contractor`. |
| A-17 | Approval chains are configurable and no single company hierarchy is assumed. | Hardcoded approvals would fail across departments. | HR workshops. | Configurable chains with a safe default. |
| A-18 | Demo data uses reserved/fictional domains and avatars. | Real-domain contact or likeness risk. | Design/content review. | Reserved example domains; generated avatars. |
| A-19 | No offline mode is required. | Offline architecture would be a major change. | Product confirmation. | Online-only. |
| A-20 | No works-council or employee-representation requirements are known. | Monitoring/attendance changes may need consultation. | Legal/HR confirmation. | No monitoring; attendance is operational only. |
| A-21 | A single organisation-level audit and settings model is sufficient. | Entity-specific policy may be needed. | HR/legal review. | Organisation defaults + entity overrides where modelled. |
| A-22 | The product may be demonstrated with fictional data before real data exists. | Demo mode and labelling requirements. | Product confirmation. | Demo banner; no production seed. |
| A-23 | Managers need operational team data but not compensation/identity documents. | Permission model changes. | HR/manager validation. | Least privilege as documented. |
| A-24 | The application will be hosted in a jurisdiction acceptable to the organisation. | Data residency/cross-border issues. | Legal/IT review. | Document the hosting region; no claim of compliance. |
| A-25 | A small engineering team will build and operate the product. | Architecture and operational complexity must stay low. | Resourcing confirmation. | Modular monolith, managed services where sensible. |

---

## 4. Identity and integration options

The Phase 1 export claimed Google Workspace SSO, Okta, SAML, MFA, and SCIM. **None is verified or available.** The options below compare realistic approaches.

### 4.1 Option comparison

| Option | Description | Advantages | Disadvantages | Prerequisites | Verdict |
|---|---|---|---|---|---|
| A. Application-managed accounts | BN2 Workforce owns accounts, passwords, sessions, and roles. | No external dependency; fastest to launch; full control; easy local development. | Users have another password; no company-wide SSO; manual deprovisioning unless integrated later; password support burden. | None beyond email delivery. | **Recommended for launch.** |
| B. Google Workspace integration | Use Google as IdP (OIDC/SAML) and optionally provision via Google APIs/SCIM. | SSO; familiar to users; central deprovisioning if authorised. | Requires Google tenant, admin consent, domain verification, scopes, and a data-processing agreement; SCIM support may be limited. | Company authorisation and admin access. | **Deferred until authorised.** |
| C. Microsoft Entra ID integration | Use Entra ID for OIDC/SAML and SCIM provisioning. | Strong enterprise SSO and provisioning; widely supported. | Requires Entra tenant, app registration, admin consent, licensing; provisioning schema mapping. | Company authorisation and admin access. | **Deferred until authorised.** |
| D. Standards-based OIDC/SAML | Provider-agnostic SSO using standards. | Avoids lock-in; can connect to Google, Entra, Okta, or another IdP. | Requires an IdP anyway; integration and testing effort; attribute mapping. | An IdP and company authorisation. | **Recommended target architecture.** |
| E. Staged hybrid | Launch with app-managed accounts; add OIDC/SAML SSO behind a flag; add SCIM/external provisioning later. | Lowest launch risk; no lock-in; incremental; preserves app-owned roles. | Requires an abstraction layer and disciplined feature flags; two auth paths to test. | Product/IT decision and staged delivery. | **Recommended overall approach.** |

### 4.2 Recommendation

Adopt **Option E: staged hybrid**, with **Option A as the launch default**.

Architecture:

```text
AuthenticationProvider (interface)
├── LocalCredentialProvider      (launch)
├── OidcProvider                 (later, feature-flagged)
└── SamlProvider                 (later, feature-flagged)

ProvisioningProvider (interface)
├── ManualProvisioning           (launch; records intent + confirmation)
├── ScimProvisioning             (later, authorised)
└── GoogleWorkspaceProvisioning  (later, authorised)
```

Rules:

1. **Application roles remain owned by BN2 Workforce**, even when SSO is enabled. An IdP group may *suggest* a role, but the application authorises it.
2. **Authentication ≠ provisioning ≠ deactivation ≠ role management.** Each is a separate capability with separate audit.
3. **No external call is attempted without configuration.** The UI shows "not configured" rather than a fake success.
4. **External subject links** are stored on `UserAccount` so an account can be linked to an IdP identity later.
5. **Session revocation is always application-controlled**, regardless of IdP.
6. **Secrets live in a secret store**, never in `IntegrationConfig` rows or the repository.
7. **SSO and SCIM are feature flags defaulting to off.**
8. **The login page must not display "MFA Enforced", "SAML 2.0", or "Okta" unless the capability is configured and verified.**

### 4.3 Capability independence

| Capability | Independent of company integration? | Requires company authorisation? |
|---|---|---|
| Application accounts | Yes | No |
| Password login | Yes | No |
| Session management/revocation | Yes | No |
| Application roles/scopes | Yes | No |
| Audit of access | Yes | No |
| MFA (TOTP) | Yes, if implemented | No, but policy approval needed |
| Google Workspace SSO | No | Yes |
| Microsoft Entra ID SSO | No | Yes |
| Okta SSO | No | Yes |
| SCIM provisioning | No | Yes |
| External account deactivation | No | Yes |
| Email delivery | Yes, with a provider | Provider contract |
| Object storage | Yes, with a provider | Provider contract |

### 4.4 What must not be claimed

Until configured and verified, the product must not claim:

- SAML 2.0 or OIDC SSO.
- MFA enforcement or 100% enrolment.
- SCIM provisioning.
- Okta, Google Workspace, or Entra integration.
- Automatic AWS/GitHub access revocation.
- Hardware-key enforcement.
- Legally binding signatures.
- "Tamper-evident" or "immutable" audit unless the mechanism is implemented.

---

## 5. Open questions

Each question has an owner and a blocking phase. "Blocking" means the phase cannot be completed safely without an answer or an approved default.

| ID | Question | Why it matters | Owner | Blocking phase | Proposed default |
|---|---|---|---|---|---|
| Q-01 | Are the eight proposed roles sufficient? Is a Recruiter, Finance, or Auditor role needed? | Role model and permissions. | Product/HR | Phase 3 | Eight roles; add only with a named use case. |
| Q-02 | Is HR authority organisation-wide or split by legal entity? | Scope model and sensitive-data access. | HR/Executive | Phase 3 | Organisation-wide for launch; entity scope supported. |
| Q-03 | Who is the second approver for compensation and privileged role changes? | Separation of duties. | Executive/HR | Phase 5 | Executive or a second authorised HRM/SA. |
| Q-04 | Is compensation in the initial release? | Employee model, permissions, analytics. | Product/HR/Finance | Phase 3 | Included, highly restricted. |
| Q-05 | Are performance reviews in scope? | Profile tab and analytics. | Product/HR | Phase 3 | Deferred; no authoring module. |
| Q-06 | Which countries/legal entities are in scope at launch? | Calendars, leave, retention, data residency. | HR/Legal | Phase 3 | One entity, one country until confirmed. |
| Q-07 | What are the statutory leave and retention rules? | Leave engine and purge. | Legal/HR | Phase 3 | Configurable; no invented values. |
| Q-08 | Is an identity provider authorised? Which one? | SSO/SCIM scope. | IT/Company | Phase 5 | App-managed accounts; SSO deferred. |
| Q-09 | Is MFA required at launch? | Auth UX and support. | Security/IT | Phase 5 | Optional, feature-flagged. |
| Q-10 | Is external provisioning authorised? | Account lifecycle and offboarding. | IT/Company | Phase 5 | Manual with recorded intent. |
| Q-11 | Is email delivery available? Which provider? | Reset and notifications. | IT | Phase 4 | Provider interface; dev adapter only. |
| Q-12 | Is private object storage available? Which provider/region? | Documents and assets. | IT | Phase 4 | Storage abstraction; local dev adapter. |
| Q-13 | Is an e-signature provider authorised? | Document signatures. | Legal/IT | Phase 6 | Acknowledgement only. |
| Q-14 | Should managers see emergency contacts? | Privacy vs emergency response. | HR/Legal | Phase 5 | Exceptional, audited access only. |
| Q-15 | Should team leaders have default approval authority? | Leave/attendance workflow. | HR | Phase 3 | Delegation only. |
| Q-16 | Should employees see performance reviews before sign-off? | If performance is ever added. | HR | Deferred | Not applicable until module exists. |
| Q-17 | Is a read-only Auditor role required? | Audit access model. | Security/Legal | Phase 3 | No; SA/ITA/HRM scoped access. |
| Q-18 | What is the break-glass duration and review process? | Security operations. | Security | Phase 5 | 60 minutes; post-use review. |
| Q-19 | Are contractors a separate engagement type? | Domain model. | HR/Legal | Phase 3 | Employment type `contractor`. |
| Q-20 | Can one person have concurrent employments? | Person/Employment model. | HR/Legal | Phase 3 | Allowed with approval; not concurrent full-time. |
| Q-21 | Are works councils/employee representatives involved? | Monitoring, attendance, consultation. | Legal/HR | Phase 3 | No monitoring; confirm. |
| Q-22 | What is the hosting region and data-residency requirement? | Privacy/compliance. | Legal/IT | Phase 4 | Document region; no compliance claim. |
| Q-23 | What is the audit retention period? | Audit storage and purge. | Legal/Security | Phase 3 | 12 months engineering default, configurable. |
| Q-24 | Is legal hold required at launch? | Document/audit deletion. | Legal | Phase 3 | Model it; enable if required. |
| Q-25 | What is the maximum document size? | Upload/storage UX. | IT/HR | Phase 4 | 25 MB configurable. |
| Q-26 | Is a demo environment required with a visible banner? | Demo data policy. | Product | Phase 3 | Yes; banner and gated seed. |
| Q-27 | Should unavailable navigation items be hidden or shown disabled? | UX and scope communication. | Product | Phase 7 | Hide until implemented; no dead links. |
| Q-28 | What is the initial browser/device support matrix? | Testing scope. | Product/IT | Phase 7 | Latest two majors + iOS Safari 16+. |
| Q-29 | Who reviews access periodically? | Governance. | Security/Executive | Phase 9 | SA + Executive quarterly. |
| Q-30 | Are real photos/avatars licensed for demo use? | Asset licensing/privacy. | Product/Legal | Phase 7 | Generated fictional avatars. |
| Q-31 | What is the definition of "active employee" for analytics? | KPI consistency. | HR | Phase 3 | Status active/on leave, effective date. |
| Q-32 | What is the candidate retention/anonymisation period? | Recruitment privacy. | Legal/HR | Phase 3 | Configurable; no legal claim. |

---

## 6. Risk register

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | Scope expands beyond 23 screens and stalls delivery. | High | High | Freeze initial scope; change control; backlog additions. | Product |
| R-02 | Legal/retention assumptions prove wrong. | Medium | High | Configurable policy; legal review; no hardcoded law. | Legal/HR |
| R-03 | IdP/integration decision delays auth/identity work. | High | Medium | Launch with app accounts; feature-flag SSO. | IT/Product |
| R-04 | Sensitive HR data is exposed to the wrong role. | Medium | Critical | Field-level permissions; tests; audit; least privilege. | Security/Engineering |
| R-05 | Small team cannot deliver the full scope. | High | High | Phased roadmap; Must-first; defer Could/Won't. | Product |
| R-06 | Requirements remain ambiguous and cause rework. | High | High | Sign-off gates; open-question log; prototypes for risky flows. | Product/BA |
| R-07 | Prototype assumptions leak into production (fake data/integrations). | Medium | High | Demo gating; no fake success; code review. | Engineering |
| R-08 | Low adoption due to poor UX or mistrust. | Medium | High | Usability testing; privacy-by-design; employee communication. | Product/HR |
| R-09 | External integration fails or changes. | Medium | Medium | Adapter layer; retries; manual fallback; monitoring. | Engineering/IT |
| R-10 | Vendor lock-in (IdP/storage/email). | Medium | Medium | Interfaces; exportable data; documented exit. | Architecture |
| R-11 | Retention purge deletes needed data. | Low | Critical | Dry run; approval; legal hold; backups. | Operations/Legal |
| R-12 | Permission bug grants cross-scope access. | Medium | Critical | Matrix tests; deny-by-default; security review; audit. | Engineering/Security |
| R-13 | Accessibility debt hardens into components. | High | Medium | Accessible primitives; axe CI; manual passes. | Engineering |
| R-14 | Performance degrades as data grows. | Medium | Medium | Server pagination; indexes; load tests; N+1 review. | Engineering |
| R-15 | Backup/restore fails when needed. | Low | Critical | Scheduled drills; encrypted backups; runbooks. | Operations |
| R-16 | Inconsistent demo data undermines trust. | High | Medium | Canonical fixtures; automated consistency checks. | Product/Engineering |
| R-17 | Audit log is incomplete or tampered with. | Medium | High | Central audit service; append-only; access control; integrity mechanism. | Security |
| R-18 | Time-zone/date bugs affect payroll-adjacent decisions. | Medium | High | UTC storage; tests across DST; labelled display. | Engineering |

---

## 7. Decision log

| ID | Decision | Date | Status | Notes |
|---|---|---|---|---|
| D-01 | Modular monolith | Phase 1/2 | Confirmed for planning | No microservices. |
| D-02 | Next.js + React + TypeScript | Phase 1 | Confirmed for planning | App Router. |
| D-03 | Django + DRF + PostgreSQL | Phase 1 | Confirmed for planning | `/api/v1`. |
| D-04 | Session cookies + CSRF | Phase 1/2 | Proposed | No JWT in localStorage. |
| D-05 | Preserve Stitch tokens | Phase 1 | Confirmed for planning | No new visual language. |
| D-06 | 23-screen baseline | Phase 1 | Confirmed for planning | No missing designed screens. |
| D-07 | Single organisation, multiple entities | Phase 2 | Proposed | No multi-tenancy. |
| D-08 | App-managed accounts first | Phase 2 | Proposed | SSO later. |
| D-09 | Staged hybrid identity architecture | Phase 2 | Proposed | See section 4. |
| D-10 | No fake integrations/success | Phase 1/2 | Confirmed for planning | Explicit unavailable states. |
| D-11 | Archive, don't delete | Phase 1/2 | Confirmed for planning | Retention configurable. |
| D-12 | UTC storage/local display | Phase 1/2 | Confirmed for planning | IANA zones. |
| D-13 | Demo data labelled | Phase 2 | Confirmed | Environment-gated. |
| D-14 | OpenAPI-generated types | Phase 2 | Proposed | Contract check in CI. |
| D-15 | Explicit `Won't` list | Phase 2 | Proposed | See SRS. |
| D-16 | Leave balances as a ledger | Phase 2 | Proposed | Auditable. |
| D-17 | Person ≠ Employment ≠ Account | Phase 2 | Proposed | Supports rehire and clean auth. |
| D-18 | Document classification + grants | Phase 2 | Proposed | Deny by default. |

---

## 8. Change control

- Any change to a Confirmed planning decision requires a written note in this document and an update to the affected SRS requirements.
- Any new screen must be explicitly added to the scope and mapped to requirements; it must not be silently invented.
- Any new integration must be marked available, deferred, or out of scope; it must not be advertised before configuration.
- Any change to retention, leave law, or sensitive-data access requires legal/HR review.
- Requirement IDs are stable; removed requirements are marked withdrawn, not reused.

---

## 9. Approval checklist

Before Phase 3 begins:

- [ ] Roles and scopes approved (`STAKEHOLDER_AND_USER_ROLES.md`, `ROLE_PERMISSION_MATRIX.md`).
- [ ] Legal entity/country scope confirmed or explicitly defaulted.
- [ ] Compensation/performance scope confirmed.
- [ ] Identity provider decision recorded (app accounts vs SSO).
- [ ] Retention and leave policy approach approved as configurable.
- [ ] Demo-data policy approved.
- [ ] Open questions Q-01 to Q-10 answered or assigned an approved default.
- [ ] Risk register reviewed by product/security.
- [ ] SRS and workflows signed off by product, HR, IT/security, and engineering.

Until this checklist is complete, Phase 3 may proceed only for areas whose answers are not blocking.

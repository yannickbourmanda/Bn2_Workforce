# BN2 Workforce — Technical Debt Register

**Status:** Phase 1 deliverable  
**Scope:** Frontend export and its implications for the application build  
**Rule:** Debt is recorded with evidence and a remediation path. It is not accepted silently.  
**Phase numbering note (added 2026-12-06):** target phases in this document use the original twelve-phase roadmap. Under the consolidated six-phase structure (`docs/IMPLEMENTATION_ROADMAP.md` §2A), original Phases 3–6 map to consolidated **Phase 3** (with remaining modules in **Phase 4**), original Phases 7–8 map to consolidated **Phase 4**, and original Phases 9–11 map to consolidated **Phase 5**. The original definitions remain in Annex A of the roadmap.

---

## 1. Summary

The Stitch export is a high-quality **visual prototype**. Its debt is primarily the gap between a static prototype and a secure, data-driven enterprise application. The most serious items are not cosmetic:

- There is no working navigation or authentication.
- There is no data layer.
- All module actions are inert.
- The mobile navigation does not exist.
- The prototype claims integrations that are not implemented.
- The design system's canonical component files are missing.

### 1.1 Debt counts

| Severity | Count |
|---|---:|
| Critical | 3 |
| High | 12 |
| Medium | 13 |
| Low | 4 |
| **Total** | **32** |

Counts include the debt items in section 3. They are not a measure of effort; they are a measure of delivery risk.

### 1.2 Release-blocking debt

The following must be resolved before any production release:

- TD-01 — Dead navigation
- TD-02 — Fake authentication
- TD-03 — No data layer
- TD-07 — Non-functional forms
- TD-08 — Inert controls
- TD-09 — Missing mobile navigation
- TD-10 — Unverified integration claims
- TD-20 — Missing security headers/CSP
- TD-21 — Unprotected sensitive data
- TD-22 — Unverified legal/retention claims
- TD-28 — File-upload security model

---

## 2. Severity definitions

| Severity | Meaning |
|---|---|
| Critical | Blocks a usable or safe application; must be fixed before implementation can be considered complete. |
| High | Material risk to security, correctness, usability, or delivery; address before production. |
| Medium | Rework, inconsistency, accessibility, or maintainability issue; address before launch or in the relevant module. |
| Low | Hygiene/configuration issue; address opportunistically with a tracked owner. |

---

## 3. Debt register

### TD-01 — All navigation links are dead

| Field | Detail |
|---|---|
| Severity | Critical |
| Area | Navigation / routing |
| Evidence | 221 anchors; 142 local links; 36 unique local hrefs; 0 resolve to an existing file; 79 are `href="#"`. See `docs/FRONTEND_AUDIT.md` section 8. |
| Impact | No screen-to-screen navigation works in the export. Users cannot complete any workflow. |
| Root cause | Stitch export uses CamelCase target names (`EmployeeDirectory.html`) while files are `snake_case/code.html`. |
| Remediation | Create a typed route map in the React app; use Next.js `Link`; add a link checker to CI; map every nav item to a real route or remove/disable it. |
| Target phase | Phase 7 (frontend foundation) |
| Acceptance | 0 broken internal links in CI; no `href="#"` in application code. |

### TD-02 — Authentication is presentational only

| Field | Detail |
|---|---|
| Severity | Critical |
| Area | Authentication / security |
| Evidence | Login sign-in and SSO controls are anchors to the dashboard (`login_authentication/code.html:148,185`). Reset form reveals a local success panel without a request (`forgot_reset_password/code.html:156-164`). |
| Impact | Shipping this would create an authentication bypass and a false sense of security. |
| Root cause | Prototype-only auth UI. |
| Remediation | Implement Django session authentication, CSRF, throttling, lockout, password reset, session revocation, MFA policy, and real SSO only when an IdP is configured. Remove fake success paths. |
| Target phase | Phase 5 (authentication and authorisation) |
| Acceptance | Unauthenticated users cannot reach app routes; login/logout/reset flows are end-to-end tested; no client-side bypass. |

### TD-03 — No data layer or API integration

| Field | Detail |
|---|---|
| Severity | Critical |
| Area | Data / integration |
| Evidence | 0 `fetch`, 0 XHR, 0 Axios, 0 form actions, 0 `name` attributes, 0 API types. All content is hardcoded HTML. |
| Impact | The frontend cannot read or mutate real data; all screens are static. |
| Root cause | Design export only. |
| Remediation | Build the Django API first; generate OpenAPI types; implement a typed client, server components, query/mutation layer, and server-side pagination. |
| Target phase | Phases 4–8 |
| Acceptance | Every screen's data comes from API endpoints; no production hardcoded records; contract tests pass. |

### TD-04 — Runtime Tailwind CDN

| Field | Detail |
|---|---|
| Severity | High |
| Area | Build / performance / security |
| Evidence | `cdn.tailwindcss.com?plugins=forms,container-queries` in every screen head. No package manifest or build. |
| Impact | Runtime CSS generation, FOUC, no purge, third-party availability risk, CSP friction, unversioned behaviour. |
| Root cause | Stitch preview environment. |
| Remediation | Build-time Tailwind with a pinned version and the extracted token config; remove CDN. |
| Target phase | Phase 7.1 |
| Acceptance | No Tailwind CDN in production build; CSS is generated at build time and purged. |

### TD-05 — External fonts, icons, and images

| Field | Detail |
|---|---|
| Severity | High |
| Area | Assets / privacy / performance |
| Evidence | Google Fonts CSS, Material Symbols CSS, 73 `<img>` tags using 6 remote `lh3.googleusercontent.com` URLs. No SRI. |
| Impact | Availability/privacy dependency, GDPR considerations, layout shift, possible expired images, no offline/air-gapped support. |
| Root cause | Design preview uses remote assets. |
| Remediation | Self-host fonts/icons; replace headshots with local licensed/generated fictional avatars; use `next/image`; add dimensions; remove SRI/CDN concerns. |
| Target phase | Phase 7.1 |
| Acceptance | No external asset fetch required for core UI; images licensed and local. |

### TD-06 — Design-system component source files are missing

| Field | Detail |
|---|---|
| Severity | High |
| Area | Design system |
| Evidence | `bn2_workforce_design_system.md:218-227` references `components/badge.html`, `button.html`, `card.html`, `input-field.html`, `table.html`, `tabs.html`; none exist. Only 24 component annotations across 7 screens. |
| Impact | Cannot verify canonical component variants/states; reconstruction may drift. |
| Root cause | Incomplete export. |
| Remediation | Request the component sheets. If unavailable, reconstruct from screen evidence with design review and visual regression. Document any inferred variant. |
| Target phase | Phase 7.1 |
| Acceptance | Component inventory approved; visual regression covers all states. |

### TD-07 — Five forms have no submission or validation

| Field | Detail |
|---|---|
| Severity | High |
| Area | Forms |
| Evidence | 5 forms; 0 `action`, 0 `name`, 0 `required`, no error states. Save actions are anchors or inert buttons. |
| Impact | No employee creation, reporting, settings, or auth workflow can be completed. |
| Root cause | Prototype-only forms. |
| Remediation | React Hook Form + Zod, server validation, field errors, pending/disabled state, success/error feedback, unsaved-changes handling. |
| Target phase | Phase 7–8 |
| Acceptance | Each form creates/updates through the API; validation and server errors are accessible; E2E coverage. |

### TD-08 — Module actions are inert

| Field | Detail |
|---|---|
| Severity | High |
| Area | Interaction |
| Evidence | 74 buttons, 14 click handlers; only four behaviours work (password toggle, fake reset success, directory view toggle, profile tabs). See `docs/FRONTEND_AUDIT.md` section 7. |
| Impact | Users cannot approve, assign, upload, revoke, export, check in, or complete onboarding/offboarding. |
| Root cause | Static design prototype. |
| Remediation | Implement each control with a real API mutation, or remove/disable it with a clear explanation. No fake success messages. |
| Target phase | Phases 6–8 |
| Acceptance | Every visible control has a defined behaviour; automated test for each critical action. |

### TD-09 — Mobile navigation is absent

| Field | Detail |
|---|---|
| Severity | High |
| Area | Responsive / accessibility |
| Evidence | 21 app screens have a mobile menu button with no handler; sidebar is `hidden lg:flex`; no drawer/overlay. |
| Impact | The application is unusable below 1024px. |
| Root cause | Desktop-first Stitch output; drawer behaviour not implemented. |
| Remediation | Build an accessible off-canvas drawer with focus trap, Escape, overlay, `aria-expanded`, and shared navigation config. |
| Target phase | Phase 7.2 |
| Acceptance | Full navigation works at 360–1023px with keyboard and screen reader. |

### TD-10 — Unverified integrations and security claims

| Field | Detail |
|---|---|
| Severity | High |
| Area | Content / security / trust |
| Evidence | Screens claim SAML 2.0, MFA enforcement, Google Workspace SSO, Okta, SCIM, AWS IAM revocation, GitHub Enterprise, YubiKey hardware keys, 100% MFA enrollment. No code or configuration exists. |
| Impact | Misrepresents security posture; may create false compliance/audit expectations. |
| Root cause | Design copy written as if integrations existed. |
| Remediation | Remove unverified claims. Add an `IntegrationNotice` when a provider is not configured. Implement integrations only through authorised backend/provider APIs. |
| Target phase | Phase 5 and Phase 9 |
| Acceptance | No unverified integration is presented as active; feature flags default off; docs list actual capabilities. |

### TD-11 — App shell and navigation are duplicated

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Maintainability |
| Evidence | Sidebar markup ~155 KB across 21 screens; header ~36 KB; sidebar hashes differ; nav sets differ. |
| Impact | Global changes require 21 edits; inconsistencies already exist. |
| Root cause | Standalone Stitch screens. |
| Remediation | One `AppShell`, `Sidebar`, `TopBar`, `MobileNav`, and `config/navigation.ts`. |
| Target phase | Phase 7.2 |
| Acceptance | One shell implementation; no screen contains its own sidebar/header markup. |

### TD-12 — Inconsistent role and navigation contexts

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Authorization / UX |
| Evidence | Super Admin, HR Manager, Dept Manager, and employee contexts appear across screens; sidebars expose different groups. |
| Impact | Unclear session model; risk of permission bugs and confusing navigation. |
| Root cause | Design explorations from different viewpoints. |
| Remediation | Define roles/permissions in Phase 2/5; one principal per session; permission-filtered navigation; test each role. |
| Target phase | Phase 5 and Phase 7 |
| Acceptance | Every role has a tested navigation and permission matrix. |

### TD-13 — Sample data contradicts itself

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Content / fixtures |
| Evidence | Amira Benali is `BN2-0018`/France/Paris in one screen and `BN2-0048`/Morocco in another; Tariq Alami has three titles/dates; Lucas Moreau has two roles and 2025/2026 departure dates; email domains mix `bn2smart.com` and `bn2group.com`. |
| Impact | Confusing demos; unreliable visual QA; risk of copying bad fixtures into tests. |
| Root cause | Independently authored screens. |
| Remediation | Canonical demo fixtures in the backend seed; one record per person; explicit demo banner; use reserved example domains. |
| Target phase | Phase 3/4 |
| Acceptance | One fixture source; no cross-screen contradictions; demo data labelled. |

### TD-14 — Accessibility gaps

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Accessibility |
| Evidence | Unlabelled search fields, repeated row actions, incomplete tab keyboard model, 0 table captions, 0 row scopes, inconsistent focus rings, no skip link, no live regions. |
| Impact | WCAG 2.2 AA failure risk; keyboard/screen-reader users blocked. |
| Root cause | Visual prototype, no a11y test pass. |
| Remediation | Accessible primitives, labels, table semantics, focus styles, skip link, live regions, axe tests, manual audit. |
| Target phase | Phase 7 and Phase 10 |
| Acceptance | Axe clean on critical pages; manual keyboard/screen-reader pass; documented exceptions none for essential controls. |

### TD-15 — Tables are not designed for mobile

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Responsive |
| Evidence | 15 tables; 0 responsive column-hiding rules; all rely on `overflow-x-auto`; only directory has a grid alternative. |
| Impact | Poor usability on phones for audit, attendance, leave, documents, identity, etc. |
| Root cause | Desktop-first design. |
| Remediation | Per-module mobile strategy: hide low-priority columns, sticky key columns, or card list. |
| Target phase | Phase 7–8 |
| Acceptance | Each data-heavy screen tested at 360px with a usable primary action. |

### TD-16 — Stitch viewport artifacts

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Layout |
| Evidence | 44 `min-h-[1024px]` occurrences; `data-stitch-vh` annotations. |
| Impact | Unnatural vertical scrolling; wrong viewport behaviour on laptops/mobile. |
| Root cause | Stitch conversion artifacts. |
| Remediation | Replace with `min-h-screen` / `min-h-dvh` and normal flex layout. |
| Target phase | Phase 7.2 |
| Acceptance | No `data-stitch-*` or hardcoded 1024px heights in application code. |

### TD-17 — No loading, empty, error, or permission-denied states

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | UX / resilience |
| Evidence | No `aria-live`, no loading/skeleton/empty/error components; no 403/404 views. |
| Impact | Future async screens will flash blank, fail silently, or show raw errors. |
| Root cause | Static prototype. |
| Remediation | Build shared state components; require them in the route/component definition of done. |
| Target phase | Phase 7 |
| Acceptance | Every data screen has loading/empty/error/403 states. |

### TD-18 — No API contract or generated types

| Field | Detail |
|---|---|
| Severity | High |
| Area | Integration |
| Evidence | No OpenAPI schema, no typed API client, no request/response models. |
| Impact | Frontend/backend drift; runtime shape errors; duplicated models. |
| Root cause | Backend not started. |
| Remediation | Define OpenAPI in Phase 4/8; generate types in CI; contract tests. |
| Target phase | Phase 4 and Phase 8 |
| Acceptance | Generated types committed; CI fails on stale schema; no hand-written duplicate API types. |

### TD-19 — No automated tests

| Field | Detail |
|---|---|
| Severity | High |
| Area | Quality |
| Evidence | No test files, no test runner, no CI. Phase 1 only inspected source; no tests were executed. |
| Impact | Regressions cannot be detected; no evidence of correctness. |
| Root cause | Prototype. |
| Remediation | Backend pytest, frontend Vitest/RTL, Playwright, axe, CI. |
| Target phase | Throughout; quality gate Phase 10 |
| Acceptance | CI enforces tests; critical workflows covered; actual results reported. |

### TD-20 — No security headers, CSP, or asset integrity

| Field | Detail |
|---|---|
| Severity | High |
| Area | Security |
| Evidence | Inline scripts/styles, external CDN, no CSP meta/header, no SRI, no trusted-types policy. |
| Impact | XSS impact is higher; supply-chain risk. |
| Root cause | Static preview. |
| Remediation | Strict CSP with nonces, self-hosted assets, no inline scripts, security headers, dependency audit. |
| Target phase | Phase 9 |
| Acceptance | Security headers verified in staging; CSP violations monitored; no unsafe-inline in production. |

### TD-21 — Sensitive data is displayed without an access model

| Field | Detail |
|---|---|
| Severity | High |
| Area | Privacy / authorization |
| Evidence | Salary, IBAN, date of birth, address, emergency contact, IP addresses, performance ratings, exit reasons are shown; "Restricted HR Data" is only visual. |
| Impact | Potential unauthorized disclosure; privacy-law non-compliance. |
| Root cause | Demo screen design. |
| Remediation | Field-level permissions, scoped serializers, audit logging, data minimisation, masking, retention policy, legal review. |
| Target phase | Phase 3/5/9 |
| Acceptance | API omits unauthorized fields; access audited; privacy review signed off. |

### TD-22 — Unverified legal and retention claims

| Field | Detail |
|---|---|
| Severity | High |
| Area | Legal / compliance |
| Evidence | "5 years per French labor law", GDPR/ISO references, fixed holiday/leave assumptions, four-country scope. |
| Impact | Legal misstatement; incorrect retention or leave rules. |
| Root cause | Design copy/assumptions. |
| Remediation | Legal review; configurable retention/leave policies per jurisdiction; mark assumptions in SRS. |
| Target phase | Phase 2/3/9 |
| Acceptance | Legal requirements documented and approved; no hardcoded country law. |

### TD-23 — Remote headshot licensing and reuse

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Assets / privacy |
| Evidence | 73 image tags, 6 unique Google-hosted URLs; same photo reused for different people (e.g. executive dashboard and attendance). |
| Impact | Licensing uncertainty; privacy; confusing identity; broken images if URLs expire. |
| Root cause | Stitch asset placeholders. |
| Remediation | Replace with local, licensed/generated fictional avatars; one identity per image; document asset licences. |
| Target phase | Phase 7.1 |
| Acceptance | All avatars local and licensed; no duplicate identity misuse. |

### TD-24 — Unused/ambiguous tokens and configuration

| Field | Detail |
|---|---|
| Severity | Low |
| Area | Design system |
| Evidence | `darkMode: 'class'` unused; container-query plugin unused; `font-mono` used without a defined token. |
| Impact | Dead configuration and unclear type stack. |
| Root cause | Template/config reuse. |
| Remediation | Remove unused config or implement deliberately; define mono token. |
| Target phase | Phase 7.1 |
| Acceptance | Token config contains only used/defined values. |

### TD-25 — Inline scripts and styles

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Security / maintainability |
| Evidence | Inline `onclick` handlers; inline Tailwind config; inline `<style>` reset. |
| Impact | CSP friction; harder testing; logic scattered in markup. |
| Root cause | Prototype. |
| Remediation | React event handlers, external modules, nonce-based CSP, no inline logic. |
| Target phase | Phase 7/9 |
| Acceptance | No inline event handlers in application code. |

### TD-26 — No time-zone/i18n strategy beyond formatting hints

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Internationalisation |
| Evidence | Hardcoded `CET`, `WET`, `GMT`, French/English mix, multiple countries, no locale framework. |
| Impact | Incorrect times, dates, and holidays for international staff. |
| Root cause | Demo content. |
| Remediation | UTC storage, user time zone, locale-aware Intl formatting, configurable holiday calendars, externalized strings. |
| Target phase | Phase 3/7/8 |
| Acceptance | Time-zone tests; no hardcoded zone labels; locale formatting centralized. |

### TD-27 — Real-looking placeholder domains and dates

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Content / safety |
| Evidence | `@bn2smart.com`, `@bn2group.com`, fixed 2025/2026 dates, unlabelled fictional records. |
| Impact | Accidental real contact; stale demos; confusion about what is real. |
| Root cause | Design copy. |
| Remediation | Reserved example domains or clearly fictional organization domain; canonical fixtures; demo banner; refreshable seed dates. |
| Target phase | Phase 3/4 |
| Acceptance | Demo data clearly labelled; no accidental real-domain emails. |

### TD-28 — No file-upload security model

| Field | Detail |
|---|---|
| Severity | High |
| Area | Security |
| Evidence | Upload/download/preview controls are inert; no MIME validation, size limit, malware scan, private storage, signed URL, or audit path. |
| Impact | High risk of malicious upload, data exposure, or unauthorized download. |
| Root cause | Document module is visual only. |
| Remediation | Private object storage, server-side MIME/extension/content validation, size limits, malware scanning, signed short-lived URLs, access logs, sandboxed preview. |
| Target phase | Phase 6D/9 |
| Acceptance | Security tests for upload/download; no public object URLs; audit trail. |

### TD-29 — No observability or error correlation

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Operations |
| Evidence | No error boundaries, logging, request IDs, or health/status UI. |
| Impact | Production failures are hard to diagnose; support cannot correlate. |
| Root cause | Prototype. |
| Remediation | Error boundaries, structured logging, request IDs, health checks, alerting. |
| Target phase | Phase 9/12 |
| Acceptance | Errors traceable without PII; health endpoint monitored. |

### TD-30 — No documented deployment or environment model

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Operations |
| Evidence | No Docker, CI, env docs, or deployment config. |
| Impact | Cannot reproduce or deploy safely. |
| Root cause | Phase 1 scope. |
| Remediation | Docker Compose, environment templates, GitHub Actions, deployment/backup docs. |
| Target phase | Phase 4/12 |
| Acceptance | Clean-environment setup and deployment verified. |

### TD-31 — Auth session policy is only a visual checkbox

| Field | Detail |
|---|---|
| Severity | Medium |
| Area | Security / UX |
| Evidence | "Keep session active for 8 hours" checkbox; no session lifetime implementation. |
| Impact | Misleading security control; unclear session behaviour. |
| Root cause | Prototype. |
| Remediation | Server-side session policy; idle/absolute timeout; revocation; clear messaging; no client-controlled lifetime. |
| Target phase | Phase 5 |
| Acceptance | Session expiry tested; checkbox removed or backed by a real server policy. |

### TD-32 — Dark mode / theme not designed but configured

| Field | Detail |
|---|---|
| Severity | Low |
| Area | Design system |
| Evidence | `darkMode: 'class'`; no dark classes. |
| Impact | Implies unsupported capability. |
| Root cause | Tailwind template default. |
| Remediation | Remove config until a dark theme is designed; do not add ad-hoc dark styles. |
| Target phase | Phase 7.1 |
| Acceptance | No dark-mode promises without a design. |

---

## 4. Debt by remediation phase

| Phase | Debt addressed |
|---|---|
| Phase 2 — SRS | TD-10 (claims), TD-12 (roles), TD-21 (data minimisation), TD-22 (legal), TD-26 (time zones), TD-27 (demo policy), TD-31 (session policy) |
| Phase 3 — Data | TD-13, TD-18, TD-21, TD-22, TD-26, TD-28 |
| Phase 4 — Backend foundation | TD-03, TD-18, TD-19, TD-29, TD-30 |
| Phase 5 — Auth/IAM | TD-02, TD-10, TD-12, TD-21, TD-31 |
| Phase 6 — Modules | TD-03, TD-07, TD-08, TD-13, TD-21, TD-28 |
| Phase 7 — Frontend foundation | TD-01, TD-04, TD-05, TD-06, TD-09, TD-11, TD-14, TD-15, TD-16, TD-17, TD-23, TD-24, TD-25, TD-32 |
| Phase 8 — Integration | TD-03, TD-07, TD-08, TD-17, TD-18, TD-26 |
| Phase 9 — Security | TD-10, TD-20, TD-21, TD-22, TD-25, TD-28, TD-29 |
| Phase 10 — Testing | TD-19 (plus verification of all others) |
| Phase 11 — Performance | TD-04, TD-05, TD-15, TD-17 |
| Phase 12 — Documentation/deploy | TD-29, TD-30 |

---

## 5. Debt that must not be “fixed” by a rewrite

Avoid these tempting but incorrect responses:

- **Do not redesign the visual system.** The tokens and layouts are coherent. Preserve them.
- **Do not replace Tailwind with CSS-in-JS.** The export is utility-first; a new system would increase drift.
- **Do not add a giant UI framework.** It would override the design and add unnecessary weight.
- **Do not build microservices to solve frontend state.** The backend is a modular monolith.
- **Do not retain fake data in production to make screens look complete.** Use labelled demo fixtures or real data.
- **Do not retain fake “success” paths.** Unavailable features must be explicit.
- **Do not treat `href="#"` as a placeholder.** It is a broken control.

---

## 6. Debt acceptance gate

Before production release:

- [ ] No Critical or High debt item remains open without an approved, documented exception.
- [ ] Every screen has a real route, real data source, and real action behaviour.
- [ ] No `href="#"` remains.
- [ ] No fake authentication, integration, or success state remains.
- [ ] No unverified security/legal claim is displayed as fact.
- [ ] No sensitive field is delivered to an unauthorized principal.
- [ ] No critical accessibility failure remains.
- [ ] All critical workflows have automated tests with recorded results.
- [ ] CI enforces type checks, linting, tests, link checks, and dependency audit.
- [ ] Documentation reflects the implemented architecture and known limitations.

---

## 7. Notes on evidence and unknowns

- Counts in this register are from static source inspection on 2026-12-05.
- No runtime tests, browser audits, or security scans were performed in Phase 1. Do not treat the absence of a finding as proof of safety.
- The missing component sticker sheets and the absence of a real IdP are **unknowns**, not assumptions.
- Any future audit should re-run the counts and update this register rather than relying on stale figures.

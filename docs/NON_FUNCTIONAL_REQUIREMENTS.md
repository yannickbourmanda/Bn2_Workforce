# BN2 Workforce — Non-Functional Requirements

**Status:** Phase 2 deliverable / proposed engineering targets  
**Important:** These are internal engineering targets for an initial deployment of approximately 100 users. They are **not contractual service-level agreements (SLAs)** and must not be presented to customers as guarantees until a separate SLA is agreed.

---

## 1. How to read this document

Each requirement has:

- A unique ID.
- A measurable target.
- A priority.
- A verification method.

Targets are deliberately realistic for a modular monolith serving ~100 users. They should be validated in Phase 11 (performance and resilience) and revised with evidence.

---

## 2. Security (NFR-SEC)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-SEC-001 | All production traffic uses HTTPS with TLS 1.2 or later. | TLS 1.2+; TLS 1.3 preferred; HTTP redirects to HTTPS | Must | Configuration review; TLS scan |
| NFR-SEC-002 | Data at rest is encrypted. | AES-256 at rest for database, object storage, and backups | Must | Provider/config evidence |
| NFR-SEC-003 | Passwords are stored with a modern adaptive hash. | Argon2id or bcrypt with current parameters; never reversible | Must | Code review; hash inspection |
| NFR-SEC-004 | Session cookies are HttpOnly, Secure, SameSite. | `HttpOnly`, `Secure`, `SameSite=Lax` or stricter | Must | Header/cookie inspection |
| NFR-SEC-005 | CSRF protection is enforced on unsafe methods. | Token required; invalid/missing token rejected | Must | Integration test |
| NFR-SEC-006 | Authorization is enforced on every endpoint. | 100% of endpoints declare permission; deny by default | Must | Endpoint inventory + tests |
| NFR-SEC-007 | Sensitive fields are omitted from unauthorized API responses. | No restricted field in payload for unauthorized principal | Must | Permission tests |
| NFR-SEC-008 | Rate limiting protects authentication and sensitive endpoints. | Login/reset: configurable per IP/account; exports/provisioning bounded | Must | Load/abuse test |
| NFR-SEC-009 | Security headers are present. | CSP with nonces, HSTS, `X-Content-Type-Options`, `Referrer-Policy`, `frame-ancestors` | Must | Header scan |
| NFR-SEC-010 | No secrets are committed to the repository. | 0 secrets in git history for new code; secret scanning in CI | Must | CI scan |
| NFR-SEC-011 | Dependencies are scanned for known vulnerabilities. | No unresolved Critical/High vulnerability older than 7 days without an approved exception | Must | CI dependency audit |
| NFR-SEC-012 | File uploads are validated and scanned. | MIME/extension/size/content checks; malware scan; quarantine on failure | Must | Upload tests |
| NFR-SEC-013 | Downloads use short-lived signed URLs. | URL lifetime ≤ 5 minutes (configurable); no public bucket access | Must | Configuration + test |
| NFR-SEC-014 | Sensitive actions require re-authentication. | Role change, compensation reveal, bulk export, break-glass | Should | UX/integration test |
| NFR-SEC-015 | Audit logs capture security-relevant events. | Login, logout, reset, permission change, export, sensitive view, revocation | Must | Audit coverage test |
| NFR-SEC-016 | Logs never contain passwords, tokens, full ID numbers, or document contents. | 0 occurrences in sampled logs | Must | Log review |
| NFR-SEC-017 | Access is revoked immediately on deactivation. | Next request after revocation is denied | Must | Integration test |
| NFR-SEC-018 | Backups are encrypted and access-controlled. | Encrypted; restore access limited to authorised operators | Must | Configuration review |

---

## 3. Performance (NFR-PERF)

Targets assume a warm application, a typical broadband connection, and the initial data scale. They are measured at p95 unless stated otherwise.

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-PERF-001 | Simple API reads (single record, small lookup) respond quickly. | p95 ≤ 300 ms server time | Must | Load test |
| NFR-PERF-002 | Paginated list APIs respond within target. | p95 ≤ 800 ms for 25–50 rows with common filters | Must | Load test |
| NFR-PERF-003 | Complex analytics aggregates respond within target. | p95 ≤ 2 s for organisation-wide dashboard at initial scale | Should | Load test |
| NFR-PERF-004 | Audit search over a 90-day range responds within target. | p95 ≤ 1.5 s with filters and pagination | Should | Load test |
| NFR-PERF-005 | Initial page load meets Core Web Vitals targets. | LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 on representative pages | Should | Lighthouse/field data |
| NFR-PERF-006 | Client JavaScript is split by route. | No single bundle containing all modules; route-level chunks | Should | Bundle analysis |
| NFR-PERF-007 | Document preview is usable for common files. | First render ≤ 3 s for a 10 MB PDF on typical broadband | Should | Manual/automated measurement |
| NFR-PERF-008 | Large exports do not block the request. | Exports above a configurable threshold run asynchronously with status/download | Should | Functional test |
| NFR-PERF-009 | Search and filtering are server-side for large lists. | No full-corpus client download; bounded page size | Must | Architecture review |
| NFR-PERF-010 | Images and fonts are optimised and self-hosted. | Explicit dimensions; modern formats; no external CDN dependency | Should | Asset audit |
| NFR-PERF-011 | Database queries avoid N+1 patterns. | List endpoints use bounded query counts; measured per endpoint | Must | Query review/test |
| NFR-PERF-012 | The system supports the initial concurrency target. | 30 concurrent active users without target degradation | Should | Load test |

---

## 4. Availability and reliability (NFR-AVL / NFR-REL)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-AVL-001 | The application is available during business hours. | 99.5% monthly target (internal, not SLA) | Should | Monitoring |
| NFR-AVL-002 | Planned maintenance is communicated and bounded. | Window announced ≥ 48 h ahead; ≤ 2 h per month | Should | Operations log |
| NFR-AVL-003 | Health and readiness endpoints exist. | `/health` and `/ready` respond accurately | Must | Deployment test |
| NFR-AVL-004 | The system degrades gracefully when a dependency fails. | Clear error/retry; no blank screen or fake success | Must | Failure injection |
| NFR-REL-001 | Mutations are transactional. | Partial writes do not persist on failure | Must | Integration test |
| NFR-REL-002 | Retry-prone mutations support idempotency. | Duplicate submission does not duplicate record | Should | Integration test |
| NFR-REL-003 | Background jobs retry safely. | Bounded retries with backoff; dead-letter visibility | Should | Job test |
| NFR-REL-004 | Data conflicts are detected. | Stale edit returns 409 with current state | Must | Integration test |
| NFR-REL-005 | Errors are recoverable without data loss. | User can retry; no half-completed workflow | Must | Failure test |
| NFR-REL-006 | Notifications are not a single point of failure. | Business action commits even if notification fails | Must | Failure test |

---

## 5. Backup and recovery (NFR-BACKUP)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-BACKUP-001 | Database backups run automatically. | Daily full backup plus transaction log/WAL retention as configured | Must | Backup log |
| NFR-BACKUP-002 | Recovery point objective (RPO). | ≤ 24 hours for initial deployment | Should | Restore drill |
| NFR-BACKUP-003 | Recovery time objective (RTO). | ≤ 8 hours for initial deployment | Should | Restore drill |
| NFR-BACKUP-004 | Backups are restorable. | A documented restore drill succeeds at least quarterly | Must | Drill record |
| NFR-BACKUP-005 | Backup retention is defined. | Configurable; proposed 30 daily / 12 monthly with legal review | Should | Configuration |
| NFR-BACKUP-006 | Restores are access-controlled and audited. | Only authorised operators; restore event recorded | Must | Access review |
| NFR-BACKUP-007 | Object storage is protected against accidental deletion. | Versioning or soft delete; lifecycle policy reviewed | Should | Configuration |

---

## 6. Scalability (NFR-SCALE)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-SCALE-001 | Support the initial user population. | 100–150 active employees; 30 concurrent users | Must | Load test |
| NFR-SCALE-002 | Support document volume. | 100,000 document versions without architectural change | Should | Capacity review |
| NFR-SCALE-003 | Support audit volume. | 5 million events/year with indexed search | Should | Capacity review |
| NFR-SCALE-004 | Pagination is mandatory for large lists. | Bounded page size; no unbounded query | Must | API review |
| NFR-SCALE-005 | The architecture can add a second legal entity without a rewrite. | Entity-scoped data model | Should | Design review |
| NFR-SCALE-006 | Multi-tenancy is not implemented but not precluded. | Organisation reference on top-level entities | Could | Design review |

---

## 7. Maintainability (NFR-MAINT)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-MAINT-001 | The backend remains a modular monolith with explicit app boundaries. | No cross-module imports that bypass public services | Must | Architecture review |
| NFR-MAINT-002 | TypeScript runs in strict mode. | `strict: true`; no undocumented `any` | Must | CI |
| NFR-MAINT-003 | Linting and formatting are enforced. | CI fails on lint/format violations | Must | CI |
| NFR-MAINT-004 | Database migrations are reviewed and reversible where practical. | Every migration has a rollback or documented forward-fix plan | Must | Migration review |
| NFR-MAINT-005 | Tests cover critical behaviour. | Backend ≥ 80% line coverage for critical modules; frontend primitives ≥ 80%; critical E2E paths covered | Should | Coverage report |
| NFR-MAINT-006 | API contracts are generated and checked. | OpenAPI schema committed; CI fails on stale generated types | Must | CI |
| NFR-MAINT-007 | Architecture decisions are recorded. | ADR for each consequential decision | Should | ADR log |
| NFR-MAINT-008 | Documentation is updated with behaviour changes. | Docs change in the same PR | Should | Review checklist |
| NFR-MAINT-009 | Dependencies are justified and pinned. | Lockfile committed; unused dependencies removed | Must | Dependency review |
| NFR-MAINT-010 | Code is readable by a new engineer. | Onboarding path exists; no single-person knowledge silo for critical modules | Should | Onboarding review |

---

## 8. Accessibility (NFR-A11Y)

Target: **WCAG 2.2 AA**.

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-A11Y-001 | All critical workflows are keyboard operable. | No keyboard trap; logical order; visible focus | Must | Manual keyboard test |
| NFR-A11Y-002 | Automated accessibility checks pass. | 0 critical/serious axe violations on critical pages | Must | axe in CI/E2E |
| NFR-A11Y-003 | Colour contrast meets AA. | Normal text ≥ 4.5:1; large text ≥ 3:1; UI components ≥ 3:1 | Must | Contrast audit |
| NFR-A11Y-004 | Forms have programmatic labels and errors. | Label/for or aria-label; errors via aria-describedby/aria-invalid | Must | Component tests |
| NFR-A11Y-005 | Status is not conveyed by colour alone. | Text/icon/shape accompanies colour | Must | Design review |
| NFR-A11Y-006 | Tables have captions and correct headers. | Caption/aria-label; `scope=col`; row headers where needed | Must | Component review |
| NFR-A11Y-007 | Tabs, menus, and dialogs implement expected keyboard patterns. | Arrow keys/Home/End for tabs; Escape/focus trap for dialogs | Must | Interaction tests |
| NFR-A11Y-008 | A skip-to-content link exists. | First focusable element in app shell | Must | Manual test |
| NFR-A11Y-009 | Reduced motion is respected. | `prefers-reduced-motion` disables non-essential motion | Should | CSS/UX test |
| NFR-A11Y-010 | Touch targets are usable. | ≥ 44×44 px for primary mobile actions | Should | Mobile test |
| NFR-A11Y-011 | Screen-reader paths are verified. | Critical workflows tested with at least one screen reader | Should | Manual record |
| NFR-A11Y-012 | Dynamic changes are announced. | Live regions for async errors/success where appropriate | Should | Manual/automated test |

---

## 9. Browser and device compatibility (NFR-COMPAT / NFR-RESP)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-COMPAT-001 | Supported desktop browsers. | Latest two stable versions of Chrome, Edge, Firefox, Safari | Must | Cross-browser test |
| NFR-COMPAT-002 | Supported mobile browsers. | iOS Safari 16+; Chrome on Android 12+ | Should | Device test |
| NFR-COMPAT-003 | Responsive breakpoints are supported. | 360, 390, 768, 1024, 1280, 1440 CSS px | Must | Visual/responsive test |
| NFR-COMPAT-004 | Mobile navigation works below 1024 px. | Accessible drawer with focus trap and Escape | Must | Mobile test |
| NFR-COMPAT-005 | Tables have a deliberate mobile strategy. | Column hiding, scroll with affordance, or card list per module | Must | Per-screen review |
| NFR-COMPAT-006 | No horizontal page overflow at supported widths. | No unintended body scroll; table scroll contained | Must | Responsive test |
| NFR-COMPAT-007 | Print/export layouts are usable where provided. | Reports/exports render without clipped critical data | Could | Print review |

---

## 10. Observability and logging (NFR-OBS)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-OBS-001 | Structured logs include timestamp, level, request ID, route, status, and latency. | JSON or structured format | Must | Log inspection |
| NFR-OBS-002 | Request IDs correlate frontend, API, and background jobs. | Same ID propagated where possible | Should | Trace test |
| NFR-OBS-003 | Error rates and latency are monitored. | Dashboards for 5xx rate, p95 latency, auth failures | Should | Monitoring review |
| NFR-OBS-004 | Alerts exist for critical failures. | 5xx spike, backup failure, auth anomaly, disk/storage threshold | Should | Alert test |
| NFR-OBS-005 | Logs avoid PII and secrets. | No passwords/tokens/full IDs/document contents | Must | Log review |
| NFR-OBS-006 | Audit events are distinguishable from operational logs. | Separate store/stream with retention | Must | Architecture review |
| NFR-OBS-007 | Background job failures are visible. | Retry count, dead-letter queue, admin visibility | Should | Job test |
| NFR-OBS-008 | Health checks cover dependencies. | DB/storage/queue status reflected | Should | Readiness test |

---

## 11. Privacy and data protection (NFR-PRIV)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-PRIV-001 | Collect only data needed for a defined purpose. | Data inventory approved; no speculative fields | Must | Data review |
| NFR-PRIV-002 | Sensitive data is classified and access-controlled. | Classification on every sensitive field/document | Must | Design review |
| NFR-PRIV-003 | Retention is configurable and enforced. | Policy per category; purge evidence | Must | Retention test |
| NFR-PRIV-004 | Data-subject requests are supportable. | Export/correction/deletion where lawful; identity verified | Should | Process test |
| NFR-PRIV-005 | Candidate consent is recorded. | Consent timestamp/source; withdrawal handled | Must | Recruitment test |
| NFR-PRIV-006 | Cross-border transfers are reviewed. | Storage/region decision documented; legal review | Must | Architecture/legal review |
| NFR-PRIV-007 | PII is minimised in logs, URLs, and notifications. | No sensitive values in query strings/logs | Must | Review/test |
| NFR-PRIV-008 | Demo data is clearly fictional. | Reserved domains/avatars; demo banner | Must | Seed review |
| NFR-PRIV-009 | Access to sensitive data is audited. | View/download/export events recorded | Must | Audit test |
| NFR-PRIV-010 | Data processing agreements are in place for processors. | Email/storage/hosting providers covered | Must | Legal review |

---

## 12. Internationalisation and time (NFR-I18N)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-I18N-001 | Timestamps are stored in UTC. | All datetime columns UTC | Must | Schema review |
| NFR-I18N-002 | Display uses the configured time zone with a label where ambiguous. | IANA zone; no hardcoded CET/WET | Must | UI test |
| NFR-I18N-003 | Dates/numbers/currency use locale-aware formatting. | `Intl` or equivalent; currency code shown | Should | UI test |
| NFR-I18N-004 | The initial UI language is English. | Externalised strings; no hardcoded mixed-language copy | Should | Content review |
| NFR-I18N-005 | Additional languages can be added without rewriting components. | Message catalogue or equivalent | Could | Architecture review |
| NFR-I18N-006 | Work calendars and holidays are country/location-specific. | Calendar per location; versioned | Must | Workflow test |

---

## 13. Testing and quality gates (NFR-TEST)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-TEST-001 | Unit and integration tests run in CI. | Every PR | Must | CI |
| NFR-TEST-002 | Critical E2E workflows are automated. | Login, employee CRUD, onboarding, attendance, leave, documents, offboarding, revocation | Must | Playwright suite |
| NFR-TEST-003 | Accessibility checks run in CI. | axe on critical routes/components | Must | CI |
| NFR-TEST-004 | Permission matrix tests exist. | Role × action × scope coverage for critical actions | Must | Test report |
| NFR-TEST-005 | Contract tests protect the API. | OpenAPI/schema compatibility check | Must | CI |
| NFR-TEST-006 | No test result is claimed without execution. | Reports include run ID/date | Must | Process |
| NFR-TEST-007 | Flaky tests are fixed or quarantined with an owner. | No silent skips | Should | CI report |
| NFR-TEST-008 | Restore and rollback are tested. | Drill record | Must | Operations |

---

## 14. Operations and deployment (NFR-OPS)

| ID | Requirement | Target | Priority | Verification |
|---|---|---|---|---|
| NFR-OPS-001 | A clean environment can be provisioned from documentation. | Fresh setup succeeds without undocumented steps | Must | Setup test |
| NFR-OPS-002 | Deployments are repeatable and versioned. | CI/CD pipeline; immutable artifacts | Must | Deployment record |
| NFR-OPS-003 | Rollback is possible. | Previous version can be restored within RTO | Must | Rollback drill |
| NFR-OPS-004 | Environment configuration is externalised. | No secrets in code; `.env.example` documented | Must | Review |
| NFR-OPS-005 | Migrations are applied safely. | Backward-compatible where possible; tested on a copy | Must | Migration test |
| NFR-OPS-006 | Operational runbooks exist. | Deploy, rollback, restore, incident, integration outage | Should | Documentation |
| NFR-OPS-007 | Logs and metrics are retained per policy. | Defined retention; access-controlled | Should | Configuration |

---

## 15. Target summary

| Area | Proposed initial target |
|---|---|
| Availability | 99.5% monthly internal target |
| API p95 (simple read) | ≤ 300 ms |
| API p95 (list) | ≤ 800 ms |
| Dashboard p95 | ≤ 2 s |
| LCP | ≤ 2.5 s |
| INP | ≤ 200 ms |
| CLS | ≤ 0.1 |
| RPO / RTO | ≤ 24 h / ≤ 8 h |
| Concurrent users | 30 |
| Employees | 100–150 |
| Document versions | 100,000 |
| Audit events/year | 5 million |
| Accessibility | WCAG 2.2 AA |
| Browsers | Latest two major versions + iOS Safari 16+ |
| Test coverage | ≥ 80% critical modules |

These targets are proposals. They must be validated with measurements and revised if the product scope or infrastructure changes.

---

## 16. What is explicitly not promised

- No 99.9%+ SLA is promised.
- No guaranteed sub-second response for every query is promised.
- No unlimited document size or storage is promised.
- No offline operation is promised.
- No native mobile performance target is promised.
- No dark-mode support is promised.
- No jurisdiction-specific legal compliance is promised until reviewed.

Any external commitment requires a separate agreement and evidence.

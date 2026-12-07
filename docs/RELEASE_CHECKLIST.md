# Release Checklist

**Current disposition: BLOCKED — do not label this build a release candidate.**

## Build and tests

- [x] Default Django test discovery works: 35 tests pass.
- [x] Account/authentication suite: 13 tests pass.
- [x] Django system check and migration-drift check pass.
- [x] Frontend typecheck, lint, and production build pass.
- [x] Production-like Django deploy check passes with explicit secure environment values.
- [ ] Full required user journeys are verified end to end.
- [ ] Full browser responsive/accessibility pass across desktop, tablet, mobile and authenticated screens.
- [ ] Complete cross-role authorization/security matrix and upload abuse testing.
- [ ] Performance, query count, load, and reliability measurements.
- [ ] Backup and restore rehearsal.

## Product and operational readiness

- [x] Prototype and fictional-data status is disclosed.
- [x] No default Next.js/Vercel starter branding remains; official logo asset is present.
- [ ] Production private media storage, malware scanning, retention, and key management.
- [ ] Approved email provider and password-reset flow.
- [ ] Deployment platform, readiness checks, monitoring, incident response, and operational owners.
- [ ] Business/legal decisions and required approvals; official Phase 3 entry gate remains failed.
- [ ] Review roles, leave rules, employment practices, and all policy-sensitive behavior with authorized owners.

## Git and release management

- [x] Inspected repository status and remotes.
- [ ] Repository has no commits or configured remote at this review; create initial history only under repository-owner direction.
- [ ] No release commit, tag, or push created. Do not push without confirming intended remote and explicit authorization.

Do not convert unchecked items to passed based on documentation or system-check results.

# BN2 Workforce — Frontend Stabilisation Report

**Date:** 2026-12-06  
**Scope:** Hydration diagnosis, BN2 branding, and Django test discovery

## Hydration warning diagnosis

The root layout is a deterministic server component. The home page is a client
component, but its initial state is stable (`loading` is true and the remaining
state values are fixed). Browser/API work starts in `useEffect`, after
hydration. A search of `frontend/src` found no render-time `Date.now()`,
`Math.random()`, locale-dependent date formatting, browser-only branches,
`dangerouslySetInnerHTML`, or invalid nested main elements.

The warning was compared in two browser profiles:

- **Clean profile:** Chrome Guest, with no browser extensions shown or
  extension-injected UI observed. The updated application rendered without a
  hydration issue in the Next.js development indicator.
- **Normal profile:** Chrome's regular Yannick profile, with extensions
  including Grammarly and Question AI active on the page and html.to.design
  installed. The Next.js
  development indicator reported a hydration error. Its client/server
  comparison showed an injected root attribute of the form
  `__processed_<UUID>__="true"` (the observed run's UUID differed from the
  originally reported UUID).

The issue therefore originates from browser extension/script injection in the
normal profile, not from the application render. The extension that inserts
the attribute was not individually isolated. No hydration suppression or
server-rendering workaround was added.

## Branding and logo integration

- Removed the Next.js starter README, promotional content and links.
- Removed unused starter SVGs and the starter favicon.
- Moved the supplied BN2 SMART logo to
  `frontend/public/brand/bn2-smart-logo.png`.
- Added reusable `BrandMark`, used on the login screen, sidebar, and
  application header. It uses `object-fit: contain`, preserves the supplied
  square proportions, and includes the `BN2 SMART` alternative text.
- Set the supplied logo as the application icon. No logo was fabricated.

The Next.js Dev Tools badge seen during browser verification is provided by
Next.js in development mode; it is not application branding and is not part
of the production build.

## Test discovery correction

The documented command runs `backend/manage.py` from the repository root.
Django's default discovery used the repository root as its start directory,
but `backend/` is not a Python package, so default discovery did not recurse
into the installed application packages and found zero tests.

Added `ApplicationTestRunner`, which supplies the six installed project app
labels when no labels are passed. Explicit labels continue to work unchanged.
Added a health-endpoint test for the unauthenticated API health route.

## Files changed

- `backend/config/settings.py`
- `backend/config/test_runner.py` (new)
- `backend/platform_ops/tests.py`
- `frontend/README.md`
- `frontend/public/brand/bn2-smart-logo.png` (renamed from the supplied
  duplicated `.png.png` filename)
- `frontend/public/file.svg` (removed)
- `frontend/public/globe.svg` (removed)
- `frontend/public/next.svg` (removed)
- `frontend/public/vercel.svg` (removed)
- `frontend/public/window.svg` (removed)
- `frontend/src/app/favicon.ico` (removed)
- `frontend/src/app/layout.tsx`
- `frontend/src/app/page.tsx`
- `frontend/src/components/brand-mark.tsx` (new)

## Verification results

| Check | Result |
|---|---|
| `python backend/manage.py check` | Passed; no issues |
| `python backend/manage.py test` | Passed; 4 tests discovered |
| `python backend/manage.py test accounts.tests -v 2` | Passed; 3 authentication tests |
| `npm run typecheck` | Passed |
| `npm run lint` | Passed |
| `npm run build` | Passed; `/` and `/_not-found` generated |
| Backend health endpoint | HTTP 200 |
| Frontend root page | HTTP 200 |
| Browser profile comparison | Warning absent in Guest; injected-attribute hydration warning reproduced in normal profile |
| Browser branding | BN2 SMART logo visible in the sidebar and application header; login integration confirmed by source inspection; starter assets absent from `public/` |

Commands were run using the repository's `.venv` Python interpreter and the
frontend's npm scripts. PostgreSQL-backed test commands were run sequentially.

## Remaining issues

- The exact browser extension responsible for the injected attribute was not
  isolated because multiple extensions are enabled in the normal profile.
- The supplied logo is a square raster image used as the app icon; provide a
  dedicated favicon/mark later if one becomes available.
- The Next.js development indicator remains visible in development mode by
  design; production build output is unaffected.

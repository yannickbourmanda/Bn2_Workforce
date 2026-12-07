# BN2 Workforce frontend

The Next.js frontend for the isolated BN2 Workforce fictional-data prototype.
This is not an approved BN2 production system.

## Run locally

```powershell
npm install
npm run dev
```

Open http://localhost:3000. The Django API must be running at the URL configured
by `NEXT_PUBLIC_API_URL` (defaults to `http://localhost:8000/api/v1`).

## Checks

```powershell
npm run typecheck
npm run lint
npm run build
```

The official BN2 SMART logo is served from `public/brand/bn2-smart-logo.png`.
Replace that file with the supplied approved asset when updated. `BrandMark`
preserves the square asset's proportions and is shared by the login, sidebar,
and application header. The same image is used as the app icon.

# BN2 Workforce — Design Tokens

**Status:** Phase 1 deliverable  
**Source of truth:** `Design/stitch_bn2_workforce_enterprise_platform/bn2_workforce_design_system.md`, the identical Tailwind configuration embedded in all 23 `code.html` files, and the design-system board image.  
**Rule:** These are extracted values, not invented brand values. Do not replace them with approximations.

---

## 1. Token source evidence

### 1.1 Verified sources

| Source | What it establishes |
|---|---|
| `bn2_workforce_design_system.md` | Colour palette, typography scale, spacing scale, radii, motion, layout intent, component inventory, voice. |
| 23 inline `tailwind-config` blocks | Exact Tailwind theme implementation: colours, font families, font sizes, spacing, radii, motion. All 23 blocks are content-identical. |
| `bn2_workforce_design_system_board_b19a71.png/screen.png` | Visual confirmation of palette, type scale, spacing, radii/shadows, icons, buttons, fields, badges, statuses, progress, cards, navigation, and principles. |
| Screen HTML | Usage evidence: which tokens are actually applied, and where exceptions occur. |

### 1.2 Important limitation

The Tailwind CDN URL is unversioned. Exact computed values for Tailwind's default utilities (notably `shadow-sm`, `shadow-md`, default breakpoints, and the default `font-mono` stack) depend on the CDN's current Tailwind version and are **not declared in the export**. The design intent is documented below; exact default values must be pinned when the build-time theme is created.

---

## 2. Colour tokens

### 2.1 Brand colours

| Token | Hex | Foreground token | Intended use |
|---|---|---|---|
| `bn2-yellow` | `#FACC15` | `on-bn2-yellow` `#0F172A` | Primary action buttons, active navigation indicator, progress fills, key highlights. |
| `bn2-yellow-400` | `#FDE047` | `#0F172A` | Hover state for yellow actions. |
| `bn2-yellow-300` | `#FEF08A` | `#0F172A` | Light accent. |
| `bn2-yellow-200` | `#FEF9C3` | `#0F172A` | Soft accent/container. |
| `bn2-yellow-100` | `#FEFCE8` | `#0F172A` | Faintest yellow surface. |
| `bn2-yellow-container` | `#FEF9C3` | `on-bn2-yellow-container` `#0F172A` | Active nav background, soft highlight container. |
| `bn2-blue` | `#4A7BA0` | `on-bn2-blue` `#FFFFFF` | Secondary actions, informational badges, chart series, organisational accents. |
| `bn2-blue-400` | `#648FB1` | `#FFFFFF` | Hover state for blue actions. |
| `bn2-blue-300` | `#87ACC8` | `#0F172A` | Soft chart/segment accent. |
| `bn2-blue-200` | `#B0CBE0` | `#0F172A` | Soft informational surface. |
| `bn2-blue-100` | `#D9E7F2` | `#0F172A` | Informational badge/background. |

### 2.2 Neutral / surface palette

| Token | Hex | Intended use |
|---|---|---|
| `light-primary` | `#0F172A` | Primary dark actions, primary text, focus rings. |
| `light-on-primary` | `#FFFFFF` | Text on dark primary. |
| `light-primary-container` | `#1E293B` | Dark hover container. |
| `light-on-primary-container` | `#FFFFFF` | Text on dark container. |
| `light-secondary` | `#4A7BA0` | Secondary text/actions, links. |
| `light-on-secondary` | `#FFFFFF` | Text on blue. |
| `light-secondary-container` | `#D9E7F2` | Soft blue surface. |
| `light-on-secondary-container` | `#0F172A` | Text on soft blue. |
| `light-background` | `#F8FAFC` | Application canvas. |
| `light-on-background` | `#0F172A` | Default text. |
| `light-surface` | `#F8FAFC` | Canvas/workspace. |
| `light-surface-container-lowest` | `#FFFFFF` | Cards, sidebar, top bar, inputs on white. |
| `light-surface-container-low` | `#F1F5F9` | Subtle fills, table headers, hover surfaces. |
| `light-surface-container` | `#E2E8F0` | Stronger fill. |
| `light-surface-container-high` | `#CBD5E1` | Highest neutral fill. |
| `light-on-surface` | `#0F172A` | Primary text. |
| `light-on-surface-variant` | `#475569` | Secondary text. |
| `light-outline` | `#64748B` | Tertiary text, icons, placeholders. |
| `light-outline-variant` | `#E2E8F0` | Borders, dividers. |

### 2.3 Semantic colours

| Token | Hex | Foreground | Intended use |
|---|---|---|---|
| `success` | `#15803D` | `#FFFFFF` | Success action/fill. |
| `success-container` | `#DCFCE7` | `on-success-container` `#166534` | Success badge/background. |
| `warning` | `#B45309` | `#FFFFFF` | Warning action/fill. |
| `warning-container` | `#FEF3C7` | `on-warning-container` `#78350F` | Warning badge/background. |
| `error` | `#DC2626` | `#FFFFFF` | Error action/fill. |
| `error-container` | `#FEE2E2` | `on-error-container` `#991B1B` | Error badge/background. |

### 2.4 Colour contrast notes

Calculated WCAG contrast ratios from the exact hex values:

| Pair | Ratio | Note |
|---|---:|---|
| `#0F172A` on `#FACC15` | 11.66:1 | AAA for normal text. |
| `#FFFFFF` on `#4A7BA0` | 4.53:1 | Passes AA for normal text, with little margin. |
| `#0F172A` on `#F8FAFC` | 17.06:1 | AAA. |
| `#475569` on `#FFFFFF` | 7.58:1 | AAA. |
| `#64748B` on `#FFFFFF` | 4.76:1 | Passes AA normal text; do not use for very small text without checking. |
| `#166534` on `#DCFCE7` | 6.49:1 | Passes AA. |
| `#15803D` on `#DCFCE7` | 4.57:1 | Passes AA normal text; acceptable. |
| `#78350F` on `#FEF3C7` | 8.15:1 | Passes AAA. |
| `#991B1B` on `#FEE2E2` | 6.8:1 | Passes AA. |
| `#DC2626` on `#FEE2E2` | 3.95:1 | **Fails AA for normal text.** Use `on-error-container` for text on error containers. |

Rules:

- Use **text + icon/shape**, never colour alone, to communicate status.
- Do not use `text-error` directly on `bg-error-container` for normal-size text.
- The near-threshold `#4A7BA0` / white pairing should not be used for long small text without verification.
- Re-check contrast after any opacity or overlay is applied.

---

## 3. Typography

### 3.1 Font families

| Token | Family | Source |
|---|---|---|
| `font-display` | `"Playfair Display", sans-serif` | Page titles / editorial H1. |
| `font-headline` | `"Inter", sans-serif` | Large section headings. |
| `font-title` | `"Inter", sans-serif` | Card/section titles. |
| `font-body` | `"Inter", sans-serif` | Paragraphs, tables, navigation. |
| `font-label` | `"Inter", sans-serif` | Labels, buttons, badges. |
| `font-mono` | Tailwind default mono stack (not tokenized) | Audit timestamps, IPs, document versions, serial numbers, IDs. |

Font loading in the export:

- Google Fonts: Inter weights 400, 500, 600, 700.
- Google Fonts: Playfair Display weights 600, 700.
- Material Symbols Outlined variable font, weight 100–700, fill 0–1.

### 3.2 Type scale

| Token | Family | Size / line-height | Weight | Letter-spacing | Intended use |
|---|---|---:|---:|---:|---|
| `display-lg` | Playfair Display | 40 / 48px | 700 | -0.5px | Desktop page title (H1). |
| `display-lg-mobile` | Playfair Display | 28 / 36px | 700 | -0.25px | Mobile page title (H1). |
| `headline-md` | Inter | 32 / 40px | 600 | -0.25px | Major section heading / large KPI number. |
| `headline-sm` | Inter | 24 / 32px | 600 | -0.2px | Section heading / large metric. |
| `title-lg` | Inter | 20 / 28px | 600 | -0.1px | Prominent card title / page subsection. |
| `title-md` | Inter | 16 / 24px | 600 | 0 | Card title, panel title. |
| `body-lg` | Inter | 16 / 24px | 400 | 0 | Reading text. |
| `body-md` | Inter | 14 / 20px | 400 | 0 | Default table/body text. |
| `body-sm` | Inter | 12 / 16px | 400 | 0 | Supporting/caption text. |
| `label-lg` | Inter | 14 / 20px | 600 | 0 | Buttons, primary labels. |
| `label-md` | Inter | 12 / 16px | 500 | 0.1px | Table headers, compact labels. |
| `label-sm` | Inter | 12 / 16px | 600 | 0.4px | Uppercase sidebar section labels, compact badges. |

### 3.3 Typography rules

- Use Playfair Display only for page-level titles/editorial moments. Do not use it for tables, buttons, labels, or navigation.
- Use Inter for all UI text.
- Use `tabular-nums` on KPI figures, dates, employee IDs, percentages, counts, and table metrics.
- Use sentence case for headings, buttons, and table headers.
- Use uppercase only for compact sidebar section labels (`label-sm`).
- Do not introduce additional font families.
- `font-medium` (500) is used in the export for in-table emphasis; it maps to a weight not explicitly named in the type scale. Treat it as a local emphasis weight, not a new type style.
- The login page uses `headline-sm` for its H1 rather than `display-lg`. Preserve this as an intentional auth-layout exception unless design review says otherwise.

### 3.4 Observed typographic exceptions

| Exception | Evidence | Decision |
|---|---|---|
| `font-mono` not in token config | 18 uses for timestamps, IPs, versions, serials, IDs. | Add an explicit mono token (e.g. `ui-monospace, SFMono-Regular, Menlo, monospace`) or replace with `tabular-nums`. Do not leave it implicit. |
| Script/display H1 treatment varies | Most pages use `display-lg`; login uses `headline-sm`. | Confirm auth variant; keep consistent within auth. |
| Some card headings use `title-md`, others `title-lg`/`headline-sm`. | Dashboard/analytics/detail pages. | Standardize by hierarchy level in the component API. |

---

## 4. Spacing

### 4.1 Scale

| Token | Value |
|---|---:|
| `space-1` | 4px |
| `space-2` | 8px |
| `space-3` | 12px |
| `space-4` | 16px |
| `space-6` | 24px |
| `space-8` | 32px |
| `space-10` | 40px |
| `space-12` | 48px |
| `space-14` | 56px |
| `space-16` | 64px |

The design system defines a 4/8px rhythm. No off-scale `p-5`, `gap-7`, etc. were found in the export. Preserve this discipline.

### 4.2 Layout spacing

| Element | Observed value |
|---|---|
| Sidebar width | `260px` |
| Top utility bar height | `64px` |
| Sidebar/header horizontal padding | `24px` (`space-6`) |
| Main workspace padding | `24px` mobile / `32px` desktop (`p-space-6 lg:p-space-8`) |
| Main content max width | `1440px` (`max-w-[1440px]`) |
| Form content max width | `4xl` / `896px` on add/edit |
| Auth card max width | `md` / `448px` |
| Card padding | `24px` (`p-space-6`) |
| Table cell padding | `16px` horizontal / `12px`–`16px` vertical |
| Button padding | `px-space-6 py-space-3` for primary; `px-space-5/6 py-space-2` for compact |
| Badge padding | `px-space-3 py-space-1` or `px-space-2 py-space-1` |
| Sidebar item padding | `px-space-3 py-space-2` |

### 4.3 Usage rules

- Use the scale above; do not invent intermediate spacing values.
- Use `gap` on flex/grid containers rather than margins where possible.
- Keep card padding at `space-6` unless a compact table variant requires less.
- Do not use arbitrary viewport-height values such as `min-h-[1024px]` in the React implementation.

---

## 5. Radii

| Token | Value | Intended use |
|---|---:|---|
| `rounded-sm` | 4px | Compact checkboxes, micro-tags. |
| `rounded` (DEFAULT) | 8px | Inputs, table containers, navigation items, small surfaces. |
| `rounded-md` | 12px | Cards, panels, main content surfaces. |
| `rounded-lg` | 16px | Larger cards/panels, auth card. |
| `rounded-xl` | 24px | Hero/featured containers. |
| `rounded-full` | 9999px | Pill buttons, status badges, avatars, search fields. |

Observed usage is disciplined. The most common card radius is `rounded-md` (12px); the most common action/badge shape is `rounded-full`.

---

## 6. Borders, shadows, and elevation

### 6.1 Borders

- Default structural border: `1px solid #E2E8F0` (`border-light-outline-variant`).
- Strong outline for tertiary buttons: `1px solid #0F172A` (`border-light-primary`).
- Dividers: `border-t` / `border-b` with `light-outline-variant`.
- Table row separation: `divide-y divide-light-outline-variant`.
- Focus border on inputs: `border-light-secondary`.

### 6.2 Shadows

The export does **not** extend `boxShadow` in its Tailwind config. It uses only:

| Class | Observed use | Exact value |
|---|---|---|
| `shadow-sm` | Cards, tables, top-level surfaces | Tailwind default (version-dependent; pin in build). |
| `shadow-md` | Dropdowns/modals per design-system doc | Tailwind default (version-dependent; pin in build). |

The design-system board shows three conceptual elevation levels, but the HTML uses only small/medium shadow classes. Do not add heavy shadows or glass effects.

### 6.3 Elevation rules

- Prefer surface contrast and 1px borders over shadow.
- Cards: white surface + outline + small shadow.
- Dropdowns/modals: medium shadow + outline, never glassmorphism.
- Do not use gradients, neon glows, or blurred translucent panels.

---

## 7. Motion

| Token | Duration | Delay | Timing function | Use |
|---|---:|---:|---|---|
| `state-change` | 120ms | 0ms | `ease-out` | Hover, focus, small state changes. |
| `surface-enter` | 200ms | 0ms | `cubic-bezier(0.2, 0, 0, 1)` | Dropdown/modal entry. |
| `surface-exit` | 150ms | 0ms | `cubic-bezier(0.3, 0, 1, 1)` | Dropdown/modal exit. |

Rules:

- No decorative animations, pulsing indicators, or looping motion.
- Respect `prefers-reduced-motion: reduce`; remove transforms/transitions that are not essential.
- The only observed transform is the rotating sidebar disclosure chevron (`group-open:rotate-180`).
- Do not animate layout properties; prefer opacity/transform.

---

## 8. Breakpoints and responsive layout

### 8.1 Breakpoints used

The export uses Tailwind's default prefixes and does not override them:

| Prefix | Approximate minimum width | Observed use |
|---|---:|---|
| `sm` | 640px | KPI grid 2-up; small text visibility. |
| `md` | 768px | Top-bar search, 2-up cards, form columns. |
| `lg` | 1024px | Sidebar visibility, desktop page title, 3-up analytics. |
| `xl` | 1280px | 4-up KPI strip. |
| `2xl` | 1536px | Available but not meaningfully used. |

The design-system document explicitly states that the sidebar collapses into a slide-over drawer below `lg` (1024px). The prototype does not implement that drawer.

### 8.2 Layout rules

- Desktop: 260px persistent sidebar + 64px top bar + fluid main workspace.
- Below `lg`: sidebar hidden; a mobile menu trigger must open an off-canvas drawer.
- Main content max width: 1440px, centred.
- Auth screens: single card, max 448px, centred.
- Multi-column grids must collapse to one column on mobile.
- Tables need a deliberate mobile strategy, not only `overflow-x-auto`.

### 8.3 Known responsive defects

- `min-h-[1024px]` appears 44 times; this is a Stitch conversion artifact.
- The mobile menu button is inert.
- No sidebar drawer exists.
- No responsive column priority for tables.
- No mobile action bar for long forms.

These are migration defects, not design-token values.

---

## 9. Iconography

- Library: **Material Symbols Outlined** (variable font).
- Filled state: `font-variation-settings: 'FILL' 1`.
- Default state: outlined.
- Sizes derive from text size (`1em`); common visual sizes are 16px, 20px, and 24px via `text-body-md`, `text-title-md`, `text-title-lg`.
- Decorative icons should be `aria-hidden="true"`.
- Icon-only controls must have an accessible name.
- Do not mix in a second icon library.
- Self-host or subset the icon font in production; do not rely on the Google Fonts CDN.

Observed icons include: dashboard, work_outline, notifications, groups, school, apartment, account_tree, person_search, how_to_reg, person_remove, folder_shared, task_alt, summarize, schedule, event_available, rate_review, menu_book, inventory_2, devices, admin_panel_settings, history, lock_person, settings, analytics, bar_chart, insights, search, verified_user, expand_more, chevron_right, download, upload_file, add_box, key, archive, check_circle, lock, play_circle, radio_button_unchecked.

---

## 10. Component-level token usage

### 10.1 Buttons

| Variant | Observed styling | Use |
|---|---|---|
| Primary (brand) | `bg-bn2-yellow text-on-bn2-yellow rounded-full px-space-6 py-space-3 font-label text-label-lg hover:bg-bn2-yellow-400` | Main create/confirm action. |
| Primary (dark) | `bg-light-primary text-light-on-primary rounded-full ... hover:bg-light-primary-container` | High-emphasis neutral action. |
| Secondary (blue) | `bg-light-secondary text-light-on-secondary rounded-full ... hover:bg-bn2-blue-400` | Secondary action/export. |
| Tertiary (outline) | `bg-light-surface-container-lowest border border-light-primary text-light-on-surface rounded-full ...` | Cancel/back/secondary navigation. |
| Icon | Circular or rounded square, `w-10 h-10`, border/neutral surface, `aria-label` | Notifications, menu, compact actions. |
| Link-style | Text-only, `text-light-primary`, hover underline | Inline/table actions. |

Rules:

- One primary action per view.
- Destructive actions use error semantics plus a confirmation dialog.
- Disabled state must be visibly and programmatically disabled.
- Hover alone is not a state definition; include focus, active, disabled, and loading.

### 10.2 Inputs and fields

- Background: `bg-light-surface` or white.
- Border: `border-light-outline-variant`.
- Radius: `rounded` (8px).
- Text: `text-body-md`.
- Placeholder: `text-light-outline`.
- Focus: border changes to `light-secondary`; observed ring is either `ring-light-primary` or `ring-bn2-blue-100` at 2px.
- Error: must use `error` border/text plus an accessible message; not designed in export.
- Fields are commonly wrapped in `<label>`; preserve programmatic labels.

**Decision required:** standardize the focus ring. Recommendation: 2px `light-primary` ring with 2px offset for all interactive controls, retaining the border colour change. Verify against the design board and use one convention everywhere.

### 10.3 Cards

- Surface: `bg-light-surface-container-lowest`.
- Border: `border-light-outline-variant`.
- Radius: `rounded-md` (12px); auth card uses `rounded-lg` (16px).
- Shadow: `shadow-sm`.
- Padding: `p-space-6`.
- Header: title + optional supporting text/icon.
- Interactive cards may use hover surface changes; they must also have a visible focus state and a clear action.

### 10.4 Tables

- Container: white card, outline, `rounded-md`, `shadow-sm`.
- Header: `bg-light-surface-container-low`.
- Header text: `label-md`, `text-light-on-surface-variant`.
- Body text: `body-md`, primary text for names, variant text for secondary columns.
- Row separation: `divide-y divide-light-outline-variant`.
- Hover: `hover:bg-light-surface`.
- Numeric cells: `tabular-nums`.
- Status: pill badges with semantic containers.
- Tables must have a caption/accessible name and row headers where appropriate.

### 10.5 Badges and status pills

- Shape: `rounded-full`.
- Padding: `px-space-3 py-space-1` or `px-space-2 py-space-1`.
- Text: `label-md` or `label-sm`.
- Semantic backgrounds: success/warning/error containers.
- Informational: `bg-bn2-blue-100` / `text-light-on-secondary-container`.
- Brand: `bg-bn2-yellow-container` / `text-on-bn2-yellow-container`.
- Numeric badge: minimum 20px width, 20px height, yellow background, navy text, tabular numerals.

### 10.6 Tabs

- Container: bottom border, horizontal overflow.
- Active: `border-b-2 border-bn2-yellow`, primary text.
- Inactive: transparent border, variant text, hover primary.
- Text: `label-lg`.
- Role/tab semantics exist in the prototype but keyboard behaviour is incomplete.

### 10.7 Progress

- Track: `h-2 rounded-full bg-light-surface-container-low`.
- Fill: yellow, primary navy, blue, or blue-300 depending on category.
- Widths are hardcoded inline percentages in the prototype; production values come from data.
- Provide text equivalent and accessible progress semantics.

---

## 11. Content and voice tokens

- Tone: direct, operational, trustworthy; no marketing fluff.
- Button labels: verb-led, sentence case (`Add employee`, `Export CSV`, `Complete onboarding`, `Submit daily report`).
- Dates: consistent `DD MMM YYYY` (e.g. `05 Dec 2026`) or ISO for audit logs; do not mix styles within a module.
- Numbers: `tabular-nums`; employee IDs in the format `BN2-0042`.
- Currency: include currency code/symbol; do not assume locale.
- Time zones: show the zone when displaying local times (e.g. `09:02 CET`).
- Statuses: use a controlled vocabulary (Active, Onboarding, On leave, Offboarding, Archived, Pending, Approved, Denied, Revoked, Scheduled, In transit).
- Demo data: clearly label demo/sample environments. Never present fictional people or integrations as real company records.

---

## 12. Implementation guidance

### 12.1 Single source of truth

Create one machine-readable token module, for example:

```text
src/styles/tokens.ts        -> exact colour/type/space/radius/motion values
src/styles/tokens.css       -> CSS custom properties for runtime use
tailwind.config.ts          -> imports tokens.ts; preserves BN2 class names
```

Rules:

- No hardcoded hex values in components.
- No arbitrary spacing values in components.
- Preserve the existing Tailwind token names (`bn2-yellow`, `light-surface`, `space-4`, etc.) during migration to minimize visual drift.
- If tokens are renamed later, do it in one commit with visual regression coverage.
- Use build-time Tailwind. Do not ship `cdn.tailwindcss.com`.

### 12.2 CSS variable mapping (recommended)

Expose semantic CSS variables so non-Tailwind code and future themes can consume the same values:

```css
:root {
  --color-bn2-yellow: #FACC15;
  --color-bn2-blue: #4A7BA0;
  --color-navy: #0F172A;
  --color-canvas: #F8FAFC;
  --color-surface: #FFFFFF;
  --color-text: #0F172A;
  --color-text-muted: #475569;
  --color-border: #E2E8F0;
  --color-success: #15803D;
  --color-warning: #B45309;
  --color-error: #DC2626;
  --space-4: 16px;
  --radius-card: 12px;
}
```

Tailwind can reference these variables if a runtime theme is ever needed. For the first release, static values are sufficient and simpler.

### 12.3 What not to do

- Do not introduce gradients, glassmorphism, neon glows, or new palettes.
- Do not use a third-party component library's visual theme.
- Do not replace Playfair Display/Inter with system fonts as a shortcut.
- Do not use arbitrary Tailwind values for colours, spacing, radii, or type.
- Do not use `min-h-[1024px]` or other Stitch conversion artifacts.
- Do not treat the prototype's status colours as sufficient for accessibility; verify each pair.
- Do not use remote CDN fonts/icons/images in production without a privacy and availability decision.

---

## 13. Design-token acceptance criteria

A frontend implementation is token-compliant only when:

- Every colour, radius, spacing, and type value comes from the central token source.
- The 23 screens render with no new visual primitives outside this document.
- Buttons, fields, badges, cards, tables, tabs, and progress use shared components.
- Focus, disabled, error, loading, empty, and permission-denied states are defined.
- Colour contrast meets WCAG 2.2 AA for all text and essential UI.
- No CDN Tailwind, unversioned external font, or remote placeholder image is required in production.
- Visual regression checks against the approved screens show only intentional differences.

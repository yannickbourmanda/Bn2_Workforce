---
name: "BN2 Workforce Design System"
description: "Enterprise design system for BN2 Workforce, preserving the established BN2 Academy visual identity across colors, typography, spacing, and components."
---

## Overview

BN2 Workforce is the centralized enterprise workforce, human resources, administrative operations, and identity management platform for **BN2 SMART GROUP**. It inherits the established **BN2 Academy Design System** verbatim so both products feel like a unified digital ecosystem.

The visual direction is **Corporate / Modern**: structured, trustworthy, calm, and information-rich without visual clutter. Crisp white surfaces sit over a cool `#F8FAFC` canvas, anchored by deep BN2 Navy (`#0F172A`), steel Bleu BN2 (`#4A7BA0`), and signature BN2 Yellow (`#FACC15`) reserved strictly for primary brand moments, active navigation indicators, and high-priority calls to action. No decorative gradients, no glassmorphism, no excessive animations.

## Colors

The palette preserves the exact BN2 Academy color system:

- **BN2 Yellow (Primary Brand Accent):** `#FACC15` (with `#0F172A` foreground) used for primary action buttons, active navigation indicators, progress fills, and key highlights.
- **Bleu BN2 (Secondary Brand Color):** `#4A7BA0` (with `#FFFFFF` foreground) used for secondary actions, informational badges, chart series, and organizational accents.
- **BN2 Navy & Neutrals:** `#0F172A` through `#F8FAFC` for typography, dark action buttons, crisp structural borders, and layered surfaces.
- **Semantic Status Colors:** Restricted strictly to operational states (active/completed, pending/warning, revoked/error).

```yaml
colors:
  bn2-yellow: "#FACC15"
  on-bn2-yellow: "#0F172A"
  bn2-yellow-400: "#FDE047"
  bn2-yellow-300: "#FEF08A"
  bn2-yellow-200: "#FEF9C3"
  bn2-yellow-100: "#FEFCE8"
  bn2-yellow-container: "#FEF9C3"
  on-bn2-yellow-container: "#0F172A"
  bn2-blue: "#4A7BA0"
  on-bn2-blue: "#FFFFFF"
  bn2-blue-400: "#648FB1"
  bn2-blue-300: "#87ACC8"
  bn2-blue-200: "#B0CBE0"
  bn2-blue-100: "#D9E7F2"
  success: "#15803D"
  on-success: "#FFFFFF"
  success-container: "#DCFCE7"
  on-success-container: "#166534"
  warning: "#B45309"
  on-warning: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
  error: "#DC2626"
  on-error: "#FFFFFF"
  error-container: "#FEE2E2"
  on-error-container: "#991B1B"
  light:
    primary: "#0F172A"
    on-primary: "#FFFFFF"
    primary-container: "#1E293B"
    on-primary-container: "#FFFFFF"
    secondary: "#4A7BA0"
    on-secondary: "#FFFFFF"
    secondary-container: "#D9E7F2"
    on-secondary-container: "#0F172A"
    background: "#F8FAFC"
    on-background: "#0F172A"
    surface: "#F8FAFC"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F1F5F9"
    surface-container: "#E2E8F0"
    surface-container-high: "#CBD5E1"
    on-surface: "#0F172A"
    on-surface-variant: "#475569"
    outline: "#64748B"
    outline-variant: "#E2E8F0"
```

## Typography

A dual-font hierarchy matching the BN2 Academy Design System: **Playfair Display** for editorial main page titles (`headline-lg` / H1) and **Inter** for all section headings, card titles, data tables, navigation, and body copy. Tabular numerals (`tabular-nums`) are mandatory on all KPI figures, dates, employee IDs, and table metrics.

```yaml
typography:
  display-lg:
    fontFamily: "Playfair Display"
    fontSize: 40px
    fontWeight: 700
    lineHeight: 48px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Playfair Display"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Inter"
    fontSize: 32px
    fontWeight: 600
    lineHeight: 40px
    letterSpacing: -0.25px
  headline-sm:
    fontFamily: "Inter"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.2px
  title-lg:
    fontFamily: "Inter"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.1px
  title-md:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.1px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.4px
```

## Layout & Spacing

Desktop-first enterprise application shell with a persistent 260px left sidebar (`surface-container-lowest`, right border `outline-variant`), a 64px top utility bar, and a fluid main workspace (`surface`). Responsive adaptations collapse the sidebar into a slide-over drawer below `lg` (1024px) and stack multi-column grids to single columns on mobile.

Spacing follows the exact BN2 Academy 4px/8px scale (`0, 4, 8, 12, 16, 24, 32, 40, 48, 56, 64`).

```yaml
spacing:
  space-1: 4px
  space-2: 8px
  space-3: 12px
  space-4: 16px
  space-6: 24px
  space-8: 32px
  space-10: 40px
  space-12: 48px
  space-14: 56px
  space-16: 64px
```

## Elevation & Depth

Clean, flat-first enterprise layering. Hierarchy is established primarily through surface contrast (`#F8FAFC` canvas vs `#FFFFFF` cards) and crisp `1px` `outline-variant` (`#E2E8F0`) borders, paired with subtle shadows (`shadow-sm` for cards, `shadow-md` for dropdowns/modals) rather than heavy drop shadows or glassmorphism.

## Shapes

Consistent corner radii from the BN2 Academy board: `4px` for compact checkboxes and micro-tags, `8px` for inputs, table containers, and navigation items, `12px`–`16px` for cards and panels, `24px` for hero/featured containers, and `full` (`9999px`) for pill buttons, status badges, and avatars.

```yaml
rounded:
  sm: 4px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Fast, understated transitions (`100ms`–`200ms` ease-out) on hover, focus, and tab switches. No decorative animations, no pulsing indicators, and full support for `prefers-reduced-motion`.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Direct, operational, and trustworthy. Clear administrative language without marketing fluff.
- **Capitalisation:** Sentence case for headings, buttons, and table headers; uppercase only for compact `11px` sidebar section labels (`label-sm`).
- **Button and action labels:** Action-oriented verb phrases (`Add employee`, `Export CSV`, `Complete onboarding`, `Submit daily report`).
- **Numbers & dates:** ISO or consistent `DD MMM YYYY` format (e.g., `05 Dec 2026`), `tabular-nums` on all metrics, percentages, and IDs (`BN2-0042`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`

## Do's and Don'ts

- **Do** preserve the BN2 Academy colors, typography (`Playfair Display` + `Inter`), spacing, and component states strictly.
- **Do** use Material Symbols Outlined (both outline and filled states) uniformly.
- **Don't** introduce gradients, glassmorphism (`backdrop-blur`), neon glows, or decorative animations.
- **Don't** display plaintext passwords, API secrets, or invasive employee surveillance metrics.

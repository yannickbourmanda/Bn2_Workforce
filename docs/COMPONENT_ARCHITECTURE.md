# BN2 Workforce — Component Architecture

**Status:** Phase 1 deliverable  
**Purpose:** Define the reusable UI architecture that will replace the 23 standalone Stitch HTML screens.  
**Constraint:** Preserve the existing visual design. Do not introduce a competing component library or visual language.

---

## 1. Current state

### 1.1 What exists

The export contains **repeated HTML patterns**, not reusable components:

- 23 standalone `code.html` files.
- 21 authenticated app-shell screens.
- 2 standalone auth screens.
- 24 `data-component-id` annotations across only 7 screens.
- 6 design-system component files referenced by `bn2_workforce_design_system.md` but **not present**:

  - `components/badge.html`
  - `components/button.html`
  - `components/card.html`
  - `components/input-field.html`
  - `components/table.html`
  - `components/tabs.html`

- Sidebar markup totals approximately **155 KB** across the export.
- Header markup totals approximately **36 KB**.
- 15 screens contain a table; each is hand-built.
- 5 forms are hand-built with no shared field abstraction.
- 0 loading, empty, error, or permission-denied components exist.

### 1.2 Consequence

There is no authoritative component API to migrate. The React architecture must:

1. Extract the repeated patterns into typed primitives.
2. Define missing states explicitly.
3. Encode accessibility and permission behaviour in the components.
4. Keep feature-specific composition out of the primitives.

Copying utility-class strings screen-by-screen would reproduce the current duplication and drift.

---

## 2. Architecture principles

1. **Design system first.** Build tokens and primitives before screens.
2. **Composition over configuration.** Small primitives compose into feature components.
3. **Server-authoritative permissions.** UI visibility is not security.
4. **Accessible by default.** Keyboard, focus, labels, semantics, and live regions are part of every component contract.
5. **One source of truth per concern.** Tokens, routes, API types, permission names, and status vocabularies are centralized.
6. **No business logic in primitives.** Buttons do not know about leave approvals; feature containers do.
7. **Explicit states.** Loading, empty, error, success, disabled, and permission-denied are first-class.
8. **No fake behaviour.** A control either performs its action or is visibly unavailable/disabled with an explanation.
9. **Strict TypeScript.** No undocumented `any`.
10. **Testable boundaries.** Presentational components are easy to test without a live API.

---

## 3. Target folder structure

```text
frontend/
  src/
    app/
      (auth)/
        login/page.tsx
        forgot-password/page.tsx
        reset-password/[token]/page.tsx
      (app)/
        layout.tsx
        page.tsx                         # Executive Dashboard
        employees/
          page.tsx                       # Directory
          new/page.tsx                   # Add employee
          [employeeId]/
            page.tsx                     # Employee profile
            edit/page.tsx                # Edit employee
        onboarding/
          page.tsx
          [processId]/page.tsx
        offboarding/
          page.tsx
          [processId]/page.tsx
        workspace/page.tsx
        tasks/page.tsx
        attendance/page.tsx
        leave/page.tsx
        documents/
          page.tsx
          [documentId]/page.tsx
        identity/page.tsx
        assets/page.tsx
        recruitment/page.tsx
        analytics/page.tsx
        audit/page.tsx
        settings/profile/page.tsx
        organisation/page.tsx
      layout.tsx
      error.tsx
      not-found.tsx
      loading.tsx
    components/
      ui/                                # Design-system primitives
      layout/                            # AppShell, Sidebar, TopBar, AuthLayout
      shared/                            # Cross-feature compositions
    features/
      dashboard/
        components/
        api/
        hooks/
        schemas/
        types.ts
      employees/
      onboarding/
      offboarding/
      workspace/
      tasks/
      attendance/
      leave/
      documents/
      identity/
      assets/
      recruitment/
      analytics/
      audit/
      settings/
    lib/
      api/                               # Typed client, error normalization
      auth/                              # Session helpers
      permissions/                       # Permission names + Can helper
      routes/                            # Typed route map
      validation/                        # Shared Zod schemas
      utils/                             # cn, dates, formatting
    styles/
      tokens.ts
      tokens.css
      globals.css
    types/
    config/
      navigation.ts
      environment.ts
  tests/
    unit/
    integration/
    e2e/
```

### 3.1 Import boundaries

- `components/ui` must not import from `features/**`.
- `components/layout` may import `components/ui`, `lib/routes`, and `lib/permissions`.
- `components/shared` may import `components/ui` and generic types; it must not import feature APIs.
- `features/<name>` may import `components/ui`, `components/shared`, `lib/**`, and its own modules.
- Cross-feature imports are prohibited; promote genuinely shared code to `components/shared` or `lib`.
- Server-only modules (cookies, secrets) must use the `server-only` boundary.

---

## 4. Primitive component inventory

### 4.1 Actions

#### `Button`

Props:

```ts
type ButtonVariant = 'primary' | 'secondary' | 'tertiary' | 'danger' | 'ghost';
type ButtonSize = 'sm' | 'md' | 'lg';

interface ButtonProps {
  variant?: ButtonVariant;
  size?: ButtonSize;
  leadingIcon?: ReactNode;
  trailingIcon?: ReactNode;
  loading?: boolean;
  disabled?: boolean;
  fullWidth?: boolean;
  type?: 'button' | 'submit' | 'reset';
}
```

Requirements:

- Render a real `<button>` unless used through `ButtonLink`.
- Default `type="button"` to avoid accidental form submission.
- Loading state disables interaction and exposes `aria-busy`.
- Destructive variants require confirmation at the feature level.
- Focus-visible ring, hover, active, disabled, and loading states are mandatory.
- Icon-only usage requires an accessible name.

#### `ButtonLink`

- Renders a Next.js `Link`.
- Accepts the same visual variants as `Button`.
- Used for navigation, never for mutations.
- This distinction prevents the current prototype problem where "Save" and "Sign in" are anchors.

#### `IconButton`

- Requires `label: string`.
- Renders `aria-label`.
- Used for notifications, menu, close, row actions.
- Must have a minimum 44×44px target on touch devices (visual size may be 40px).

#### `ActionMenu`

- Dropdown of row actions.
- Uses an accessible menu primitive.
- Each item has an accessible name including row context.
- Destructive item separated and confirmed.

---

### 4.2 Forms and fields

#### `FormField`

Wrapper contract:

```ts
interface FormFieldProps {
  id: string;
  label: string;
  description?: string;
  error?: string;
  required?: boolean;
  children: ReactNode;
}
```

Requirements:

- Renders a `<label for>`.
- Connects description via `aria-describedby`.
- Connects error via `aria-describedby` and sets `aria-invalid` on the control.
- Uses `role="alert"` or a polite live region for submitted errors.
- Never uses placeholder as the only label.

#### `Input`, `Textarea`, `Select`, `Checkbox`, `RadioGroup`, `Switch`

- Controlled or uncontrolled via React Hook Form.
- Forward refs.
- Consistent border, radius, focus, disabled, read-only, error, and invalid states.
- `Select` uses a native `<select>` for reliability unless a searchable combobox is required.
- `Checkbox` supports label + description + indeterminate.
- File inputs use `FileUpload`, not raw `<input type="file">`.

#### `SearchField`

- Visible label or `aria-label`.
- Debounced at the feature level, not inside the primitive.
- Clear button has an accessible name.
- Search icon is decorative.
- Supports loading state.

#### `DateField`, `DateTimeField`, `TimeField`

- Use locale-aware formatting.
- Submit ISO/UTC values.
- Display configured local time zone where relevant.
- Do not assume a single company time zone.

#### `FileUpload`

- Drag-and-drop plus keyboard-accessible file picker.
- Accepted types and max size displayed.
- Per-file progress, cancel, retry, error.
- Client-side checks are UX only; server validates MIME, extension, size, and content.
- Never displays a fake success.

#### `FormActions`

- Sticky or inline action group.
- Primary/secondary order consistent.
- Handles pending/disabled state.
- Includes unsaved-changes warning where appropriate.

---

### 4.3 Data display

#### `Card`, `CardHeader`, `CardBody`, `CardFooter`

- White surface, 1px outline, 12px radius, small shadow, 24px padding.
- Header supports title, description, icon, and action.
- Interactive card variant has hover/focus states and a single primary action.

#### `KpiCard`

- Label, value, supporting text, optional icon, optional trend.
- Value uses tabular numerals.
- Does not infer performance from attendance.

#### `Badge`, `CountBadge`, `StatusBadge`

- `Badge` for neutral informational labels.
- `CountBadge` for numeric notification counts.
- `StatusBadge` with a controlled status vocabulary and semantic tone:

```ts
type StatusTone = 'neutral' | 'info' | 'success' | 'warning' | 'danger';
```

- Every status includes text; never colour only.
- `StatusBadge` must not accept arbitrary hex colours.

#### `Progress`

- Determinate progress with `role="progressbar"`, `aria-valuenow/min/max`, and visible label.
- Used for onboarding completion, department distribution, etc.
- A decorative bar must have a text equivalent nearby.

#### `Avatar`

- Image with alt text identifying the person; fallback initials.
- Fixed dimensions and `object-cover`.
- Do not reuse one photo for multiple people in demo data.

#### `Timeline`

- For employee history, audit feed, and activity history.
- Semantic ordered list.
- Timestamps use `<time dateTime>`.

#### `DefinitionList`

- For label/value metadata panels (employee profile, document details).
- Uses `<dl>/<dt>/<dd>`.

---

### 4.4 Tables

#### `Table` primitives

- `Table`, `TableHeader`, `TableBody`, `TableRow`, `TableHead`, `TableCell`.
- Column headers use `<th scope="col">`.
- Row headers use `<th scope="row">` where the first cell identifies the row.
- Tables have a caption or `aria-label`.
- Numeric cells use tabular numerals.
- Overflow wrapper is focusable and labelled when horizontally scrollable.

#### `DataTable<T>`

Contract:

```ts
interface DataTableColumn<T> {
  id: string;
  header: string;
  cell: (row: T) => ReactNode;
  sortable?: boolean;
  align?: 'left' | 'right' | 'center';
  width?: string;
  hideBelow?: 'sm' | 'md' | 'lg';
}

interface DataTableProps<T> {
  caption: string;
  columns: DataTableColumn<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  loading?: boolean;
  error?: ErrorStateProps;
  empty?: EmptyStateProps;
  pagination?: PaginationProps;
  onSortChange?: (sort: SortState) => void;
  onRowClick?: (row: T) => void;
}
```

Requirements:

- Server-driven pagination, filtering, sorting, and search for production lists.
- No client-side loading of an entire employee/document corpus.
- Loading skeleton preserves column layout.
- Empty state explains why the table is empty and what to do.
- Error state offers retry.
- Row actions have unique accessible names.
- Responsive strategy is per column (`hideBelow`) plus a card-list fallback for critical mobile use cases.

#### `Pagination`

- Previous/next with accessible labels.
- Page numbers with `aria-current="page"`.
- Result count and range.
- Disabled states are programmatic.
- No inert buttons.

#### `TableToolbar` / `FilterBar`

- Search + filters + view toggle + export.
- Filters are labelled.
- Active filters are visible and removable.
- URL search params preserve list state.
- "Export" triggers a real download endpoint or is absent.

---

### 4.5 Navigation and disclosure

#### `Tabs`

- Built on an accessible tabs primitive (roving tabindex, arrow keys, Home/End).
- `role="tablist"`, `role="tab"`, `role="tabpanel"`, `aria-selected`, `aria-controls`, `aria-labelledby`.
- Tabs scroll horizontally on mobile with a visible affordance.
- Deep-linkable where the tab represents a meaningful view (e.g. `?tab=documents`).

#### `Breadcrumbs`

- Semantic `<nav aria-label="Breadcrumb">` + ordered list.
- Current page is not a link and has `aria-current="page"`.
- No broken intermediate links.

#### `Pagination` and `Tabs` keyboard support

- Implement keyboard behaviour once in the primitive; do not reimplement per screen.

---

### 4.6 Overlays and feedback

These are **not designed in the export** and must be added using existing tokens:

#### `Dialog`

- Accessible modal: labelled title, focus trap, Escape close, restore focus, scroll lock.
- Used for create/edit flows that are small enough to be modal.

#### `ConfirmDialog`

- Destructive confirmation.
- Names the object and action.
- Primary destructive button is clearly marked.
- Prevents accidental double submission.

#### `Drawer`

- Used for mobile navigation and possibly detail panels.
- Focus trap, overlay, Escape, `aria-expanded` trigger.

#### `DropdownMenu`

- Accessible menu button semantics.
- Keyboard navigation.
- Used for row actions and profile menu.

#### `Toast`

- Live-region announcement.
- Success, error, info.
- Never used as the only error indicator for forms.
- No fake success toasts.

#### `Alert` / `Callout`

- Inline informational, warning, error, and success messages.
- Used for integration-unavailable notices, demo-mode banners, permission warnings.

#### `EmptyState`

- Icon, title, description, primary action.
- Used when a list has no records or no matches.

#### `ErrorState`

- Human-readable message, retry action, support reference.
- Does not expose stack traces or internal details.

#### `PermissionDenied`

- Explains that access is restricted without leaking record existence.
- Offers a safe next step (request access/contact admin).

#### `Skeleton`, `Spinner`, `LoadingState`

- Skeletons for tables/cards; spinner only for short blocking actions.
- Respect reduced motion.
- `aria-busy` and polite announcements where appropriate.

---

### 4.7 Layout components

#### `AppShell`

- Server component where possible.
- Renders sidebar, top bar, main, and mobile drawer trigger.
- Accepts the authenticated principal and permission-filtered navigation.
- One implementation for all 21 app screens.

#### `Sidebar`

- 260px, white surface, right border.
- Grouped navigation from `config/navigation.ts`.
- Active state uses `aria-current="page"` and yellow container.
- Group disclosure uses accessible buttons or native `<details>` with focus styling.
- Permission-filtered; hidden items are absent, not merely transparent.
- Footer shows authenticated user, role summary, and account menu.

#### `TopBar`

- 64px, white surface, bottom border, sticky.
- Breadcrumbs, optional page search, notifications, role/security indicator, avatar menu.
- Search is global only if a real global search exists; otherwise remove it.

#### `MobileNav`

- Off-canvas drawer below `lg`.
- Trigger has `aria-expanded` and `aria-controls`.
- Focus trap, Escape, overlay close, restore focus.
- Same navigation config as desktop; no duplicate list.

#### `AuthLayout`

- Centered card, max 448px.
- Brand header, title, description, form slot, footer links.
- No fake SSO or MFA claims.

#### `PageHeader`

- Title, description, metadata, primary/secondary actions.
- Responsive action wrapping.
- Single H1 per page.

#### `SectionHeader`

- Title, optional description, optional action.

---

## 5. Shared compositions

These combine primitives but remain feature-agnostic:

| Component | Purpose |
|---|---|
| `PageHeader` | Consistent page title and actions. |
| `MetricStrip` | Responsive KPI grid. |
| `FilterBar` | Search + filter controls + view switch. |
| `DataTable` | Table with loading/empty/error/pagination. |
| `ApprovalActions` | Approve/decline with confirmation and pending state. |
| `Checklist` | Ordered tasks with owner, due date, status, action. |
| `ChecklistItem` | Single checklist row with semantic status. |
| `WorkflowStatus` | Controlled workflow state display. |
| `DefinitionList` | Label/value metadata. |
| `ActivityFeed` | Chronological activity items. |
| `DocumentRow` / `DocumentCard` | Document metadata, access level, download action. |
| `VersionHistory` | Version table with current/archived states. |
| `AccessMatrix` | Permission matrix with explicit allow/deny text. |
| `StatCard` / `KpiCard` | Metric display. |
| `ProgressList` | Department/country distribution bars with text values. |
| `ProfileHeader` | Avatar, name, status, role, location, contact, manager. |
| `ConfirmDestructiveAction` | Shared dialog wrapper for revoke/archive/delete-like actions. |
| `IntegrationNotice` | Clearly states when an external integration is not configured. |
| `DemoDataBanner` | Labels non-production sample data. |

---

## 6. Feature component organisation

Feature components may know about domain data. They must not become a second design system.

### 6.1 Dashboard

- `DashboardKpiStrip`
- `DepartmentDistributionCard`
- `CountryDistributionCard`
- `AttendanceSummaryCard`
- `RecentActivityTable`
- `OperationalQueueCard`

### 6.2 Employees

- `EmployeeDirectoryTable`
- `EmployeeDirectoryGrid`
- `EmployeeFilters`
- `EmployeeProfileHeader`
- `EmployeeProfileTabs`
- `RestrictedHrPanel`
- `EmployeeForm`
- `EmploymentHistory`
- `EmployeeDocumentList`

### 6.3 Onboarding

- `OnboardingQueueTable`
- `OnboardingProgressCard`
- `OnboardingChecklist`
- `OnboardingOwnerCell`
- `ItProvisioningPanel`
- `AssignedHardwarePanel`

### 6.4 Offboarding

- `OffboardingQueueTable`
- `ClearanceChecklist`
- `EquipmentReturnTable`
- `AccessRevocationMatrix`
- `ArchivePanel`

### 6.5 Attendance

- `AttendanceSummary`
- `AttendanceFilters`
- `TimesheetTable`
- `AttendanceStatusBadge`
- `TimeZoneLabel`
- `CorrectionRequestDialog`

### 6.6 Tasks and reports

- `TaskTable`
- `TaskStatusBadge`
- `TaskPriorityBadge`
- `DailyReportForm`
- `DailyReportCard`
- `ManagerFeedback`
- `ReportAttachmentList`

### 6.7 Leave

- `LeaveBalanceCard`
- `LeaveRequestTable`
- `LeaveApprovalActions`
- `AbsenceCalendar`
- `LeaveTypeBadge`

### 6.8 Documents

- `DocumentTable`
- `DocumentCategoryFilter`
- `DocumentPreview`
- `DocumentVersionTable`
- `DocumentAccessMatrix`
- `DocumentUploadDialog`
- `SignatureRequestPanel`

### 6.9 Identity and access

- `AccountTable`
- `RoleBadge`
- `AuthenticationMethodCell`
- `AccessStatusBadge`
- `ProvisionAccessDialog`
- `RevokeAccessDialog`
- `SecurityEventFeed`

### 6.10 Assets

- `AssetSummary`
- `AssetTable`
- `AssetStatusBadge`
- `AllocateAssetDialog`
- `MaintenanceHistory`

### 6.11 Recruitment

- `RequisitionSummary`
- `CandidatePipelineTable`
- `CandidateStageBadge`
- `InterviewSchedule`
- `CandidateDecisionActions`

### 6.12 Analytics

- `AnalyticsKpiStrip`
- `HeadcountTrendChart`
- `DepartmentComparisonTable`
- `RetentionCard`
- `RecruitmentVelocityCard`
- `AccessibleBarChart`
- `ExportReportButton`

### 6.13 Audit

- `AuditSummary`
- `AuditFilters`
- `AuditEventTable`
- `AuditOutcomeBadge`
- `AuditActorCell`

### 6.14 Settings

- `PersonalDetailsForm`
- `LocalizationForm`
- `NotificationPreferences`
- `ActiveSessions`
- `RevokeSessionDialog`
- `PasswordResetAction`

---

## 7. Screen-to-component mapping

| Screen | Primary layout/components |
|---|---|
| Executive Dashboard | `AppShell`, `PageHeader`, `MetricStrip`, `OperationalQueueCard`, `DepartmentDistributionCard`, `CountryDistributionCard`, `AttendanceSummaryCard`, `RecentActivityTable` |
| Employee Directory | `PageHeader`, `FilterBar`, `DataTable`, `EmployeeDirectoryGrid`, `Pagination`, `StatusBadge` |
| Employee Profile | `ProfileHeader`, `Tabs`, `DefinitionList`, `RestrictedHrPanel`, `Timeline` |
| Onboarding Management | `PageHeader`, `MetricStrip`, `DataTable`, `Checklist`, `Progress` |
| Employee Workspace | `PageHeader`, `AttendanceSummary`, `TaskList`, `DailyReportForm`, `AnnouncementList`, `MeetingList`, `DocumentList` |
| Task & Daily Reports | `PageHeader`, `DataTable`, `DailyReportForm`, `DailyReportCard`, `ManagerFeedback` |
| Attendance Management | `PageHeader`, `MetricStrip`, `FilterBar`, `TimesheetTable`, `StatusBadge` |
| Offboarding Management | `PageHeader`, `ClearanceChecklist`, `DataTable`, `ArchivePanel` |
| Document Management | `PageHeader`, `FilterBar`, `DocumentTable`, `DocumentPreview`, `VersionHistory` |
| Identity & Access | `PageHeader`, `MetricStrip`, `AccountTable`, `RoleBadge`, `AccessStatusBadge`, `SecurityEventFeed` |
| Leave & Admin Requests | `PageHeader`, `MetricStrip`, `LeaveRequestTable`, `ApprovalActions`, `AbsenceCalendar` |
| Asset Management | `PageHeader`, `MetricStrip`, `AssetTable`, `AllocateAssetDialog` |
| Workforce Analytics | `PageHeader`, `AnalyticsKpiStrip`, `AccessibleBarChart`, `DepartmentComparisonTable`, `ExportReportButton` |
| Login | `AuthLayout`, `FormField`, `Input`, `Button`, `Alert` |
| Forgot / Reset Password | `AuthLayout`, `FormField`, `Input`, `Button`, `Alert` |
| Add / Edit Employee | `PageHeader`, `EmployeeForm`, `FormField`, `Select`, `Checkbox`, `FormActions` |
| Department & Organisation | `PageHeader`, `OrganisationCard`, `DefinitionList`, `EmptyState` |
| Recruitment Management | `PageHeader`, `MetricStrip`, `CandidatePipelineTable`, `StageBadge`, `CandidateDecisionActions` |
| Onboarding Details | `ProfileHeader`, `Progress`, `Checklist`, `ItProvisioningPanel`, `AssignedHardwarePanel` |
| Offboarding Details | `ProfileHeader`, `EquipmentReturnTable`, `AccessRevocationMatrix`, `ArchivePanel` |
| Document Details | `DocumentPreview`, `VersionHistory`, `AccessMatrix`, `SignatureRequestPanel` |
| Audit Logs | `PageHeader`, `MetricStrip`, `AuditFilters`, `AuditEventTable`, `Pagination` |
| Personal Settings | `PageHeader`, `PersonalDetailsForm`, `LocalizationForm`, `NotificationPreferences`, `ActiveSessions` |

---

## 8. Component contracts and rules

### 8.1 State model

Every data-driven component must support at least:

```ts
type AsyncViewState =
  | { status: 'loading' }
  | { status: 'error'; message: string; retry?: () => void }
  | { status: 'empty'; title: string; description?: string; action?: ReactNode }
  | { status: 'success'; data: unknown };
```

In practice, use discriminated unions/generics per component rather than a single `unknown` structure. The point is that loading/empty/error are not afterthoughts.

### 8.2 Permission-aware rendering

```ts
interface CanProps {
  permission: Permission;
  fallback?: ReactNode;
  children: ReactNode;
}
```

- `Can` hides or replaces UI based on the session's server-derived permissions.
- Hiding is UX only; the API must return 403 for unauthorized actions.
- Do not accept a `role` prop from the client to decide permissions.
- Never encode permission logic in a button's `disabled` state alone.

### 8.3 Error handling

- Normalize API errors into a typed shape: field errors, form-level error, permission error, conflict, rate limit, network error.
- Field errors attach to the correct `FormField`.
- Unexpected errors go to the route error boundary.
- 401 → session-expired flow; 403 → permission-denied state; 404 → not-found; 409 → conflict explanation; 429 → retry-after message.
- Do not show raw backend messages or stack traces.

### 8.4 Loading and optimistic updates

- Lists use skeletons matching the final layout.
- Mutations disable the triggering control and show pending state.
- Optimistic updates are allowed only where rollback is safe and visible.
- Do not show a success toast before the server confirms success.

### 8.5 Responsive tables

Each `DataTable` must declare its mobile strategy:

1. Hide low-priority columns below a breakpoint.
2. Keep critical columns and allow horizontal scroll.
3. Switch to a card list for narrow screens.

The directory already demonstrates a table/grid switch; reuse that pattern where appropriate rather than inventing different mobile behaviours.

### 8.6 Dates, times, and numbers

- Use a shared `formatDate`, `formatDateTime`, `formatTime`, `formatNumber`, and `formatCurrency` utility.
- Use `<time dateTime>` for machine-readable timestamps.
- Store/submit UTC; render in the user's configured time zone.
- Use `tabular-nums` on all metrics and IDs.
- Do not hardcode `CET`, `WET`, or `GMT` in components; derive from the record.

---

## 9. Design gaps to resolve

The following components are required but are not designed in the export. They must be designed with the existing tokens before or during the relevant feature build:

| Gap | Why needed |
|---|---|
| Modal/dialog | Create/edit/confirm flows; no modal exists in the export. |
| Dropdown/menu | Row actions, profile menu, filters. |
| Toast/notification | Success/error feedback; notification centre. |
| Empty state | No-result and zero-record lists. |
| Error state | API failures and permission errors. |
| Skeleton/loading | Async data. |
| File upload | Documents, avatars, report attachments. |
| File preview | PDF/image preview; secure signed URLs. |
| Date picker | Leave ranges, employment dates. |
| Combobox/searchable select | Manager, department, employee selection at scale. |
| Confirmation dialog | Revoke, archive, suspend, delete-like actions. |
| Mobile navigation drawer | Required below 1024px. |
| Responsive table/card pattern | Required for all data-heavy modules. |
| Access-denied page | Required for permission-aware views. |
| Demo-mode banner | Required to avoid presenting sample data as real. |

These are **design gaps**, not reasons to invent new visual styles. Use the existing surfaces, borders, radii, spacing, and semantic colours.

---

## 10. Testing requirements for components

Every primitive must have:

- Render test for default and all variants.
- Keyboard interaction test.
- Focus-visible test.
- Disabled/loading test.
- Accessible-name test.
- Error/validation test where applicable.
- Visual regression snapshot for visual primitives.
- axe check in component tests.

Every feature workflow must have:

- Integration test with mocked API states (success, empty, error, 403, 422).
- E2E test for the critical path.
- Permission test proving the API enforces access, not only the UI.

---

## 11. Component acceptance criteria

A component is ready for feature use only when:

- It uses only design tokens.
- It has a documented TypeScript API.
- It supports loading/disabled/error states where relevant.
- It is keyboard accessible and has a visible focus state.
- It has an accessible name and semantics.
- It does not contain feature-specific business logic.
- It has unit and accessibility tests.
- It has a visual reference matching the Stitch screens or an approved design update.
- It does not introduce a new colour, font, radius, or spacing value.

"use client";

import type { ReactNode } from "react";
import { AlertCircle, LoaderCircle } from "lucide-react";
import { useCallback } from "react";
import { useLocale } from "next-intl";
import { useAuth } from "@/components/auth-provider";
import { textForLocale, type Locale } from "@/i18n/messages";

export function PageHeader({
  eyebrow,
  title,
  description,
  actions,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
}) {
  const locale = useLocale() as Locale;
  return (
    <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        {eyebrow && <p className="text-sm font-medium text-bn2-blue">{textForLocale(eyebrow, locale)}</p>}
        <h1 className="mt-1 font-display text-3xl font-semibold text-bn2-navy">{textForLocale(title, locale)}</h1>
        {description && <p className="mt-2 max-w-3xl text-sm leading-6 text-bn2-muted">{textForLocale(description, locale)}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </div>
  );
}

export function Panel({
  title,
  description,
  children,
  className = "",
}: {
  title?: string;
  description?: string;
  children: ReactNode;
  className?: string;
}) {
  const locale = useLocale() as Locale;
  return (
    <section className={`rounded-xl border border-bn2-border bg-white shadow-sm ${className}`}>
      {(title || description) && (
        <div className="border-b border-bn2-border px-5 py-4">
          {title && <h2 className="text-base font-semibold text-bn2-navy">{textForLocale(title, locale)}</h2>}
          {description && <p className="mt-1 text-sm text-bn2-muted">{textForLocale(description, locale)}</p>}
        </div>
      )}
      {children}
    </section>
  );
}

export function Button({
  children,
  variant = "primary",
  className = "",
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "danger" | "quiet";
}) {
  const locale = useLocale() as Locale;
  const styles = {
    primary: "bg-bn2-yellow text-bn2-navy hover:bg-yellow-300",
    secondary: "border border-bn2-border bg-white text-slate-700 hover:bg-slate-50",
    danger: "border border-red-200 bg-red-50 text-red-700 hover:bg-red-100",
    quiet: "text-bn2-blue hover:bg-slate-100",
  };
  return (
    <button
      {...props}
      className={`inline-flex min-h-10 items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bn2-blue disabled:cursor-not-allowed disabled:opacity-55 ${styles[variant]} ${className}`}
    >
      {typeof children === "string" ? textForLocale(children, locale) : children}
    </button>
  );
}

export const inputClass =
  "min-h-10 w-full rounded-lg border border-bn2-border bg-white px-3 py-2 text-sm text-bn2-navy outline-none placeholder:text-slate-400 focus:border-bn2-blue focus:ring-2 focus:ring-bn2-blue/20";

export function Field({
  label,
  children,
  hint,
}: {
  label: string;
  children: ReactNode;
  hint?: string;
}) {
  const locale = useLocale() as Locale;
  return (
    <label className="block space-y-1.5 text-sm font-medium text-slate-700">
      <span>{textForLocale(label, locale)}</span>
      {children}
      {hint && <span className="block text-xs font-normal text-bn2-muted">{hint}</span>}
    </label>
  );
}

export function LoadingState({ label = "Loading records..." }: { label?: string }) {
  const locale = useLocale() as Locale;
  return (
    <div className="flex items-center gap-2 px-5 py-8 text-sm text-bn2-muted" role="status">
      <LoaderCircle size={17} className="animate-spin" aria-hidden="true" />
      {textForLocale(label, locale)}
    </div>
  );
}

export function ErrorState({
  message,
  onRetry,
}: {
  message: string;
  onRetry?: () => void;
}) {
  const locale = useLocale() as Locale;
  return (
    <div className="flex items-start gap-3 p-5 text-sm text-red-800" role="alert">
      <AlertCircle size={18} className="mt-0.5 shrink-0" aria-hidden="true" />
      <div>
        <p>{textForLocale(message, locale)}</p>
        {onRetry && (
          <button type="button" className="mt-2 font-semibold underline focus-visible:outline-2" onClick={onRetry}>
            {textForLocale("Try again", locale)}
          </button>
        )}
      </div>
    </div>
  );
}

export function EmptyState({
  title = "No records found",
  detail = "Records returned by the API will appear here.",
}: {
  title?: string;
  detail?: string;
}) {
  const locale = useLocale() as Locale;
  return (
    <div className="px-5 py-10 text-center">
      <p className="font-semibold text-slate-700">{textForLocale(title, locale)}</p>
      <p className="mt-1 text-sm text-bn2-muted">{textForLocale(detail, locale)}</p>
    </div>
  );
}

export function StatusPill({ value }: { value: string }) {
  const locale = useLocale() as Locale;
  const label = textForLocale(value.replaceAll("_", " "), locale);
  const style =
    value === "active" || value === "approved" || value === "completed" || value === "done"
      ? "bg-emerald-50 text-emerald-800"
      : value === "rejected" || value === "cancelled" || value === "archived"
        ? "bg-red-50 text-red-700"
        : value === "pending" || value === "in_progress" || value === "onboarding"
          ? "bg-amber-50 text-amber-800"
          : "bg-slate-100 text-slate-700";
  return (
    <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ${style}`}>
      {label}
    </span>
  );
}

export function Feedback({ children, tone = "success" }: { children: ReactNode; tone?: "success" | "error" }) {
  return (
    <p
      className={`rounded-lg border px-3 py-2 text-sm ${tone === "success" ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-red-200 bg-red-50 text-red-800"}`}
      role={tone === "error" ? "alert" : "status"}
      aria-live="polite"
    >
      {children}
    </p>
  );
}

export type TableColumn<T> = {
  key: string;
  label: string;
  render: (row: T) => ReactNode;
};

export function DataTable<T extends { id: number }>({
  rows,
  columns,
  emptyTitle,
  actions,
}: {
  rows: T[];
  columns: TableColumn<T>[];
  emptyTitle?: string;
  actions?: (row: T) => ReactNode;
}) {
  const locale = useLocale() as Locale;
  if (!rows.length) return <EmptyState title={emptyTitle} />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[640px] text-left text-sm">
        <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
          <tr>
            {columns.map((column) => <th key={column.key} scope="col" className="px-5 py-3 font-semibold">{textForLocale(column.label, locale)}</th>)}
            {actions && <th scope="col" className="px-5 py-3"><span className="sr-only">Actions</span></th>}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id} className="border-t border-slate-100 align-middle">
              {columns.map((column) => <td key={column.key} className="px-5 py-4">{column.render(row)}</td>)}
              {actions && <td className="px-5 py-4">{actions(row)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function formatDate(
  value: string | null | undefined,
  dateOnly = false,
  locale: Locale = "en",
  timeZone = "UTC",
) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(locale, dateOnly
    ? { year: "numeric", month: "short", day: "numeric", timeZone }
    : { year: "numeric", month: "short", day: "numeric", hour: "numeric", minute: "2-digit", timeZone },
  ).format(date);
}

export function useDateFormatter() {
  const locale = useLocale() as Locale;
  const { user } = useAuth();
  const timeZone = user?.preferences?.timezone || "UTC";
  return useCallback(
    (value: string | null | undefined, dateOnly = false) => formatDate(value, dateOnly, locale, timeZone),
    [locale, timeZone],
  );
}

export function displayValue(value: unknown): string {
  if (value === null || value === undefined || value === "") return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

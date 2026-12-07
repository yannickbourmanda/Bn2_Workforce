"use client";

import Link from "next/link";
import { Activity, BriefcaseBusiness, CalendarCheck, Users } from "lucide-react";
import { useApiList } from "@/lib/use-api-list";
import { useApiData } from "@/lib/use-api-data";
import type { AttendanceRecord, DashboardData } from "@/lib/types";
import {
  DataTable,
  ErrorState,
  LoadingState,
  PageHeader,
  Panel,
  StatusPill,
  useDateFormatter,
} from "@/components/workforce/ui";

export function DashboardScreen() {
  const dateFormat = useDateFormatter();
  const dashboard = useApiData<DashboardData>("/dashboard");
  const attendance = useApiList<AttendanceRecord>("/attendance/?page=1");
  const approvals = useApiList<{ id: number; status: string }>("/approvals/?page=1");
  const data = dashboard.data;

  if (dashboard.loading) return <LoadingState label="Loading workforce overview..." />;
  if (dashboard.error || !data) {
    return <ErrorState message={dashboard.error ?? "The dashboard did not return data."} onRetry={dashboard.reload} />;
  }

  const activeAttendance = attendance.data?.results.filter((record) => record.check_in && !record.check_out).length;
  const cards = [
    { label: "Employees in scope", value: data.employee_count, icon: Users, href: "/employees" },
    { label: "Open roles", value: data.open_roles, icon: BriefcaseBusiness, href: "/recruitment" },
    { label: "Pending leave", value: data.pending_leave, icon: CalendarCheck, href: "/leave" },
    {
      label: "Pending approvals",
      value: approvals.error ? "—" : approvals.data?.results.filter((item) => item.status === "pending").length ?? "…",
      icon: CalendarCheck,
      href: "/approvals",
    },
    {
      label: "Active attendance",
      value: attendance.error ? "—" : activeAttendance ?? "…",
      icon: Activity,
      href: "/attendance",
    },
  ];
  const maxDepartment = Math.max(1, ...data.department_distribution.map((row) => row.count));

  return (
    <>
      <PageHeader
        eyebrow="BN2 Workforce"
        title="Workforce overview"
        description="A live summary from the authenticated account's permitted workforce scope."
      />
      <div className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {cards.map(({ label, value, icon: Icon, href }) => (
          <Link key={label} href={href} className="group rounded-xl border border-bn2-border bg-white p-5 shadow-sm transition hover:border-bn2-blue focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bn2-blue">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-bn2-muted">{label}</span>
              <Icon size={19} className="text-bn2-blue" aria-hidden="true" />
            </div>
            <span className="mt-4 block text-3xl font-semibold text-bn2-navy">{value}</span>
            <span className="mt-2 block text-xs text-bn2-blue">View details <span aria-hidden="true">→</span></span>
          </Link>
        ))}
      </div>

      <div className="grid gap-5 xl:grid-cols-[1.25fr_1fr]">
        <Panel title="Department distribution" description="Employees currently visible to this account.">
          {data.department_distribution.length ? (
            <ul className="space-y-5 p-5">
              {data.department_distribution.map((row) => (
                <li key={row.department}>
                  <div className="mb-2 flex items-center justify-between gap-4 text-sm">
                    <span className="font-medium text-slate-700">{row.department || "Unassigned"}</span>
                    <span className="text-bn2-muted">{row.count}</span>
                  </div>
                  <div className="h-2.5 overflow-hidden rounded-full bg-slate-100" role="img" aria-label={`${row.department}: ${row.count} employees`}>
                    <div className="h-full rounded-full bg-bn2-blue" style={{ width: `${Math.max(3, (row.count / maxDepartment) * 100)}%` }} />
                  </div>
                </li>
              ))}
            </ul>
          ) : (
            <p className="p-5 text-sm text-bn2-muted">No department records are currently visible.</p>
          )}
        </Panel>

        <Panel title="Employment status" description="Status counts returned by the dashboard API.">
          {data.status_distribution.length ? (
            <ul className="divide-y divide-slate-100">
              {data.status_distribution.map((row) => (
                <li key={row.status} className="flex items-center justify-between px-5 py-4">
                  <StatusPill value={row.status} />
                  <span className="font-semibold tabular-nums text-bn2-navy">{row.count}</span>
                </li>
              ))}
            </ul>
          ) : <p className="p-5 text-sm text-bn2-muted">No status totals are available.</p>}
        </Panel>

        <Panel title="Recent activity" description="Audit entries visible to your account." className="xl:col-span-2">
          <DataTable
            rows={data.recent_activity}
            columns={[
              { key: "summary", label: "Activity", render: (row) => <span className="font-medium text-slate-700">{row.summary}</span> },
              { key: "action", label: "Event", render: (row) => <span className="text-bn2-muted">{row.action.replaceAll(".", " ")}</span> },
              { key: "created_at", label: "Date", render: (row) => dateFormat(row.created_at) },
            ]}
            emptyTitle="No recent activity visible"
          />
        </Panel>
      </div>
      {attendance.error && (
        <p className="mt-4 text-xs text-bn2-muted">
          Attendance totals are unavailable for this account&apos;s current scope. <Link className="underline" href="/attendance">Open attendance</Link>
        </p>
      )}
    </>
  );
}

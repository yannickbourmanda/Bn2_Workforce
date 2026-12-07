"use client";

import { useState, type FormEvent, type ReactNode } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/components/auth-provider";
import { useApiList } from "@/lib/use-api-list";
import type { Department, Employee, Team } from "@/lib/types";
import { Button, DataTable, ErrorState, Field, LoadingState, PageHeader, Panel, Feedback, inputClass } from "@/components/workforce/ui";

type Organisation = {
  id: number; name: string; legal_name: string; country: string; timezone: string;
  currency: string; is_demo: boolean; employee_count: number;
};
type Membership = {
  id: number; team: number; employee: number; employee_name: string;
  employee_number: string; membership_role: string; status: string;
  effective_from: string; effective_to: string | null;
};
type Tab = "organisations" | "departments" | "teams" | "members";

function CreateForm({
  title,
  children,
  onSubmit,
}: {
  title: string;
  children: ReactNode;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
}) {
  return (
    <details className="border-b border-bn2-border">
      <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">{title}</summary>
      <form className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2" onSubmit={onSubmit}>{children}</form>
    </details>
  );
}

export function OrganisationScreen() {
  const { user } = useAuth();
  const canManage = Boolean(user?.permissions.includes("organisation.manage"));
  const [tab, setTab] = useState<Tab>("organisations");
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const organisations = useApiList<Organisation>("/organisation/organisations/?page=1");
  const departments = useApiList<Department>("/organisation/departments/?page=1");
  const teams = useApiList<Team>("/organisation/teams/?page=1");
  const memberships = useApiList<Membership>("/organisation/team-memberships/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");

  async function create(
    event: FormEvent<HTMLFormElement>,
    endpoint: string,
    map: (data: FormData) => Record<string, string | number | null>,
    reload: () => void,
  ) {
    event.preventDefault();
    const form = event.currentTarget;
    setFeedback("");
    setError("");
    try {
      await api(endpoint, { method: "POST", body: JSON.stringify(map(new FormData(form))) });
      setFeedback("Record created.");
      form.reset();
      reload();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The record could not be created.");
    }
  }

  const tabs: { value: Tab; label: string }[] = [
    { value: "organisations", label: "Organisations" },
    { value: "departments", label: "Departments" },
    { value: "teams", label: "Teams" },
    { value: "members", label: "Team memberships" },
  ];

  return (
    <>
      <PageHeader title="Organisation" description="Browse organisations, departments, teams and scoped team memberships." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        <div className="flex flex-wrap gap-1 border-b border-bn2-border p-3" role="group" aria-label="Organisation views">
          {tabs.map((item) => (
            <button type="button" key={item.value} aria-pressed={tab === item.value} onClick={() => setTab(item.value)} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === item.value ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>{item.label}</button>
          ))}
        </div>
        {tab === "organisations" && (
          organisations.loading ? <LoadingState /> : organisations.error ? <ErrorState message={organisations.error} onRetry={organisations.reload} /> : (
            <DataTable rows={organisations.data?.results ?? []} columns={[
              { key: "name", label: "Organisation", render: (row) => <span className="font-semibold">{row.name}</span> },
              { key: "legal_name", label: "Legal name", render: (row) => row.legal_name || "—" },
              { key: "country", label: "Country", render: (row) => row.country || "—" },
              { key: "timezone", label: "Timezone", render: (row) => row.timezone },
              { key: "employee_count", label: "Employees", render: (row) => row.employee_count },
            ]} emptyTitle="No organisations available" />
          )
        )}
        {tab === "departments" && (
          <>
            {canManage && (
              <CreateForm title="Add department" onSubmit={(event) => void create(event, "/organisation/departments/", (data) => ({
                organisation: Number(data.get("organisation")), name: String(data.get("name")).trim(),
                code: String(data.get("code")).trim(), description: String(data.get("description")).trim(),
              }), departments.reload)}>
                <Field label="Organisation"><select required name="organisation" className={inputClass}><option value="">Select organisation</option>{(organisations.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.name}</option>)}</select></Field>
                <Field label="Department name"><input required name="name" maxLength={120} className={inputClass} /></Field>
                <Field label="Department code"><input required name="code" maxLength={30} className={inputClass} /></Field>
                <Field label="Description"><input name="description" maxLength={500} className={inputClass} /></Field>
                <div className="flex items-end"><Button type="submit">Create department</Button></div>
              </CreateForm>
            )}
            {departments.loading ? <LoadingState /> : departments.error ? <ErrorState message={departments.error} onRetry={departments.reload} /> : (
              <DataTable rows={departments.data?.results ?? []} columns={[
                { key: "name", label: "Department", render: (row) => <span className="font-semibold">{row.name}</span> },
                { key: "code", label: "Code", render: (row) => row.code },
                { key: "manager", label: "Manager", render: (row) => row.manager_name ?? "—" },
                { key: "headcount", label: "Headcount", render: (row) => row.headcount },
                { key: "status", label: "Status", render: (row) => row.status },
              ]} emptyTitle="No departments available" />
            )}
          </>
        )}
        {tab === "teams" && (
          <>
            {canManage && (
              <CreateForm title="Add team" onSubmit={(event) => void create(event, "/organisation/teams/", (data) => ({
                department: Number(data.get("department")), name: String(data.get("name")).trim(),
                code: String(data.get("code")).trim(), description: String(data.get("description")).trim(),
              }), teams.reload)}>
                <Field label="Department"><select required name="department" className={inputClass}><option value="">Select department</option>{(departments.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.name}</option>)}</select></Field>
                <Field label="Team name"><input required name="name" maxLength={120} className={inputClass} /></Field>
                <Field label="Team code"><input required name="code" maxLength={30} className={inputClass} /></Field>
                <Field label="Description"><input name="description" maxLength={500} className={inputClass} /></Field>
                <div className="flex items-end"><Button type="submit">Create team</Button></div>
              </CreateForm>
            )}
            {teams.loading ? <LoadingState /> : teams.error ? <ErrorState message={teams.error} onRetry={teams.reload} /> : (
              <DataTable rows={teams.data?.results ?? []} columns={[
                { key: "name", label: "Team", render: (row) => <span className="font-semibold">{row.name}</span> },
                { key: "department", label: "Department", render: (row) => row.department_name },
                { key: "lead", label: "Team lead", render: (row) => row.lead ?? "—" },
                { key: "members", label: "Members", render: (row) => row.member_count },
                { key: "status", label: "Status", render: (row) => row.status },
              ]} emptyTitle="No teams available" />
            )}
          </>
        )}
        {tab === "members" && (
          <>
            {canManage && (
              <CreateForm title="Add team membership" onSubmit={(event) => void create(event, "/organisation/team-memberships/", (data) => ({
                team: Number(data.get("team")), employee: Number(data.get("employee")),
                membership_role: String(data.get("membership_role")), status: "active",
                effective_from: String(data.get("effective_from")),
              }), memberships.reload)}>
                <Field label="Team"><select required name="team" className={inputClass}><option value="">Select team</option>{(teams.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.name} · {row.department_name}</option>)}</select></Field>
                <Field label="Employee"><select required name="employee" className={inputClass}><option value="">Select employee</option>{(employees.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.full_name}</option>)}</select></Field>
                <Field label="Membership role"><select name="membership_role" className={inputClass}><option value="member">Member</option><option value="lead">Team lead</option></select></Field>
                <Field label="Effective from"><input required name="effective_from" type="date" className={inputClass} /></Field>
                <div className="flex items-end"><Button type="submit">Add membership</Button></div>
              </CreateForm>
            )}
            {memberships.loading ? <LoadingState /> : memberships.error ? <ErrorState message={memberships.error} onRetry={memberships.reload} /> : (
              <DataTable rows={memberships.data?.results ?? []} columns={[
                { key: "employee", label: "Employee", render: (row) => <span className="font-semibold">{row.employee_name} ({row.employee_number})</span> },
                { key: "team", label: "Team", render: (row) => teams.data?.results.find((team) => team.id === row.team)?.name ?? `Team ${row.team}` },
                { key: "role", label: "Membership role", render: (row) => row.membership_role },
                { key: "status", label: "Status", render: (row) => row.status },
                { key: "from", label: "Effective from", render: (row) => row.effective_from },
              ]} emptyTitle="No team memberships available" />
            )}
          </>
        )}
        {!canManage && <p className="border-t border-bn2-border px-5 py-4 text-xs text-bn2-muted">Organisation records are read-only for your current role.</p>}
      </Panel>
    </>
  );
}

"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import { useApiData } from "@/lib/use-api-data";
import type { AppUser, Department, Employee } from "@/lib/types";
import { ProfileAvatar } from "@/components/profile-avatar";
import {
  Button,
  DataTable,
  EmptyState,
  ErrorState,
  Field,
  Feedback,
  LoadingState,
  PageHeader,
  Panel,
  StatusPill,
  formatDate,
  inputClass,
} from "@/components/workforce/ui";

type ActivityEvent = { id: number; action: string; summary: string; created_at: string };
type EmployeeDocument = { id: number; title: string; category: string; classification: string; employee: number | null; current_version: number };

export function EmployeeDirectoryScreen() {
  const { user } = useAuth();
  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [department, setDepartment] = useState("");
  const [status, setStatus] = useState("");
  const [ordering, setOrdering] = useState("name");
  const [page, setPage] = useState(1);
  const [view, setView] = useState<"table" | "grid">("table");
  const [createError, setCreateError] = useState("");
  const [createFeedback, setCreateFeedback] = useState("");
  const params = new URLSearchParams({ page: String(page), ordering });
  if (submittedQuery) params.set("q", submittedQuery);
  if (department) params.set("department", department);
  if (status) params.set("status", status);
  const employees = useApiList<Employee>(`/employees/?${params.toString()}`);
  const departments = useApiList<Department>("/organisation/departments/?page=1");
  const canManage = Boolean(user?.permissions.includes("employees.manage"));

  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPage(1);
    setSubmittedQuery(query.trim());
  }

  function updateFilter(setter: (value: string) => void, value: string) {
    setPage(1);
    setter(value);
  }

  async function createEmployee(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const departmentId = Number(values.get("department"));
    const selectedDepartment = departments.data?.results.find((item) => item.id === departmentId);
    if (!selectedDepartment) {
      setCreateError("Select an available department.");
      return;
    }
    setCreateError("");
    setCreateFeedback("");
    try {
      await api("/employees/", { method: "POST", body: JSON.stringify({
        employee_number: String(values.get("employee_number")).trim(),
        first_name: String(values.get("first_name")).trim(),
        last_name: String(values.get("last_name")).trim(),
        preferred_name: String(values.get("preferred_name")).trim(),
        work_email: String(values.get("work_email")).trim(),
        job_title: String(values.get("job_title")).trim(),
        department: departmentId,
        organisation: selectedDepartment.organisation,
        manager: values.get("manager") ? Number(values.get("manager")) : null,
        employment_type: String(values.get("employment_type")),
        work_arrangement: String(values.get("work_arrangement")),
        location: String(values.get("location")).trim(),
        hire_date: values.get("hire_date"),
      }) });
      form.reset();
      setCreateFeedback("Employee record created.");
      employees.reload();
    } catch (reason) {
      setCreateError(reason instanceof Error ? reason.message : "Employee record could not be created.");
    }
  }

  return (
    <>
      <PageHeader eyebrow="People" title="Employee directory" description="Search and browse employee records available in your authorised scope." />
      {createFeedback && <div className="mb-4"><Feedback>{createFeedback}</Feedback></div>}
      {createError && <div className="mb-4"><Feedback tone="error">{createError}</Feedback></div>}
      <Panel>
        {canManage && <details className="border-b border-bn2-border">
          <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">Add employee</summary>
          <form onSubmit={createEmployee} className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4">
            <Field label="Employee number"><input required name="employee_number" maxLength={20} className={inputClass} /></Field>
            <Field label="First name"><input required name="first_name" maxLength={80} className={inputClass} /></Field>
            <Field label="Last name"><input required name="last_name" maxLength={80} className={inputClass} /></Field>
            <Field label="Preferred name"><input name="preferred_name" maxLength={80} className={inputClass} /></Field>
            <Field label="Work email"><input required name="work_email" type="email" maxLength={254} className={inputClass} /></Field>
            <Field label="Job title"><input required name="job_title" maxLength={120} className={inputClass} /></Field>
            <Field label="Department"><select required name="department" className={inputClass}><option value="">Select department</option>{(departments.data?.results ?? []).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></Field>
            <Field label="Manager"><select name="manager" className={inputClass}><option value="">No manager</option>{(employees.data?.results ?? []).map((item) => <option key={item.id} value={item.id}>{item.full_name}</option>)}</select></Field>
            <Field label="Employment type"><select name="employment_type" className={inputClass}>{["permanent", "fixed_term", "part_time", "intern", "contractor"].map((item) => <option key={item} value={item}>{item.replaceAll("_", " ")}</option>)}</select></Field>
            <Field label="Work arrangement"><select name="work_arrangement" className={inputClass}><option value="hybrid">Hybrid</option><option value="office">Office</option><option value="remote">Remote</option></select></Field>
            <Field label="Location"><input name="location" maxLength={120} className={inputClass} /></Field>
            <Field label="Hire date"><input required name="hire_date" type="date" className={inputClass} /></Field>
            <div className="flex items-end"><Button type="submit">Create employee</Button></div>
            <p className="self-end text-xs text-bn2-muted lg:col-span-3">Creates an employee record and employment-history entry. User account provisioning is managed separately.</p>
          </form>
        </details>}
        <form onSubmit={search} className="grid gap-3 border-b border-bn2-border p-4 sm:grid-cols-2 lg:grid-cols-[minmax(220px,1fr)_200px_180px_170px_auto]">
          <Field label="Search employees">
            <input className={inputClass} value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Name, title, email or ID" />
          </Field>
          <Field label="Department">
            <select className={inputClass} value={department} onChange={(event) => updateFilter(setDepartment, event.target.value)}>
              <option value="">All departments</option>
              {(departments.data?.results ?? []).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
          </Field>
          <Field label="Employment status">
            <select className={inputClass} value={status} onChange={(event) => updateFilter(setStatus, event.target.value)}>
              <option value="">All statuses</option>
              {["active", "onboarding", "on_leave", "offboarding", "archived"].map((item) => <option key={item} value={item}>{item.replaceAll("_", " ")}</option>)}
            </select>
          </Field>
          <Field label="Sort by">
            <select className={inputClass} value={ordering} onChange={(event) => updateFilter(setOrdering, event.target.value)}>
              <option value="name">Name A–Z</option>
              <option value="-name">Name Z–A</option>
              <option value="-hire_date">Recently hired</option>
              <option value="hire_date">Hire date</option>
              <option value="job_title">Job title</option>
            </select>
          </Field>
          <div className="flex items-end gap-2">
            <Button type="submit">Search</Button>
            <Button type="button" variant="secondary" aria-pressed={view === "table"} onClick={() => setView("table")}>Table</Button>
            <Button type="button" variant="secondary" aria-pressed={view === "grid"} onClick={() => setView("grid")}>Grid</Button>
          </div>
        </form>

        {employees.loading ? <LoadingState /> : employees.error ? (
          <ErrorState message={employees.error} onRetry={employees.reload} />
        ) : !employees.data?.results.length ? (
          <EmptyState title="No employees match those filters" detail="Try changing the search text or filters." />
        ) : view === "table" ? (
          <DataTable
            rows={employees.data.results}
            columns={[
              { key: "employee", label: "Employee", render: (row) => <Link className="flex items-center gap-3 font-semibold text-bn2-navy hover:text-bn2-blue focus-visible:outline-2" href={`/employees/${row.id}`}><ProfileAvatar imageUrl={row.profile_image_url} name={row.full_name} size={36} /><span>{row.full_name}</span></Link> },
              { key: "role", label: "Role", render: (row) => <span>{row.job_title}</span> },
              { key: "department", label: "Department", render: (row) => <span>{row.department_name}</span> },
              { key: "type", label: "Employment", render: (row) => <span className="capitalize">{row.employment_type.replaceAll("_", " ")}</span> },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
            ]}
          />
        ) : (
          <ul className="grid gap-3 p-4 sm:grid-cols-2 xl:grid-cols-3">
            {employees.data.results.map((employee) => (
              <li key={employee.id} className="rounded-lg border border-bn2-border p-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <ProfileAvatar imageUrl={employee.profile_image_url} name={employee.full_name} size={44} />
                    <div>
                    <Link href={`/employees/${employee.id}`} className="font-semibold text-bn2-navy hover:text-bn2-blue">{employee.full_name}</Link>
                    <p className="mt-1 text-sm text-bn2-muted">{employee.job_title}</p>
                    </div>
                  </div>
                  <StatusPill value={employee.status} />
                </div>
                <p className="mt-4 text-sm text-slate-600">{employee.department_name}</p>
                <p className="mt-1 text-xs text-bn2-muted">{employee.work_email}</p>
              </li>
            ))}
          </ul>
        )}
        {employees.data && employees.data.count > 0 && (
          <div className="flex flex-col items-center justify-between gap-3 border-t border-bn2-border px-5 py-4 text-sm sm:flex-row">
            <span className="text-bn2-muted">Showing page {page} · {employees.data.count} matching record(s)</span>
            <div className="flex gap-2">
              <Button variant="secondary" disabled={!employees.data.previous || employees.loading} onClick={() => setPage((value) => Math.max(1, value - 1))}>Previous</Button>
              <Button variant="secondary" disabled={!employees.data.next || employees.loading} onClick={() => setPage((value) => value + 1)}>Next</Button>
            </div>
          </div>
        )}
      </Panel>
    </>
  );
}

function EmployeeDetails({
  employee,
  activity,
  documents,
  documentsError,
  canManage,
  onUpdated,
}: {
  employee: Employee;
  activity: ActivityEvent[];
  documents: EmployeeDocument[];
  documentsError: string | null;
  canManage: boolean;
  onUpdated: () => void;
}) {
  const personal = [
    ["Work email", employee.work_email],
    ["Personal email", employee.personal_email],
    ["Phone", employee.phone],
    ["Date of birth", employee.date_of_birth ? formatDate(employee.date_of_birth, true) : null],
    ["Address", employee.address],
    ["Emergency contact", employee.emergency_contact_name],
    ["Emergency contact phone", employee.emergency_contact_phone],
  ];
  return (
    <>
      {canManage && <EmployeeEdit employee={employee} onUpdated={onUpdated} />}
      <div className="grid gap-5 xl:grid-cols-2">
        <Panel title="Employment information">
          <dl className="grid gap-x-6 sm:grid-cols-2">
            {[
              ["Employee number", employee.employee_number],
              ["Job title", employee.job_title],
              ["Department", employee.department_name],
              ["Team", employee.team?.name],
              ["Manager", employee.manager_name],
              ["Employment type", employee.employment_type],
              ["Status", employee.status],
              ["Work arrangement", employee.work_arrangement],
              ["Location", employee.location],
              ["Hire date", formatDate(employee.hire_date, true)],
              ["End date", employee.end_date ? formatDate(employee.end_date, true) : null],
            ].map(([label, value]) => (
              <div key={label} className="border-b border-slate-100 px-5 py-3">
                <dt className="text-xs text-bn2-muted">{label}</dt>
                <dd className="mt-1 text-sm font-medium capitalize text-slate-800">{value || "—"}</dd>
              </div>
            ))}
          </dl>
        </Panel>
        <Panel title="Personal information" description={employee.sensitive_visible ? "Sensitive information is visible under your current permissions." : "Sensitive fields are restricted by the API for this account."}>
          <dl className="grid gap-x-6 sm:grid-cols-2">
            {personal.map(([label, value]) => (
              <div key={label} className="border-b border-slate-100 px-5 py-3">
                <dt className="text-xs text-bn2-muted">{label}</dt>
                <dd className="mt-1 break-words text-sm font-medium text-slate-800">{value || "Restricted or not provided"}</dd>
              </div>
            ))}
          </dl>
        </Panel>
        <Panel title="Employment history" className="xl:col-span-2">
          <DataTable
            rows={employee.employments ?? []}
            columns={[
              { key: "title", label: "Position", render: (row) => <span>{row.job_title}</span> },
              { key: "department", label: "Department", render: (row) => <span>{row.department_name}</span> },
              { key: "type", label: "Type", render: (row) => <span>{row.employment_type}</span> },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
              { key: "dates", label: "Dates", render: (row) => <span>{formatDate(row.start_date, true)} – {formatDate(row.end_date, true)}</span> },
            ]}
            emptyTitle="No employment history available"
          />
        </Panel>
        <Panel title="Activity" className="xl:col-span-2">
          <DataTable
            rows={activity}
            columns={[
              { key: "summary", label: "Event", render: (row) => <span>{row.summary}</span> },
              { key: "action", label: "Action", render: (row) => <span className="text-bn2-muted">{row.action.replaceAll(".", " ")}</span> },
              { key: "date", label: "Date", render: (row) => formatDate(row.created_at) },
            ]}
            emptyTitle="No activity visible"
          />
        </Panel>
        <Panel title="Documents" className="xl:col-span-2">
          {documentsError ? <p className="p-5 text-sm text-bn2-muted">Employee documents are unavailable in your current scope.</p> : <DataTable rows={documents} columns={[
            { key: "title", label: "Document", render: (row) => <span className="font-semibold">{row.title}</span> },
            { key: "category", label: "Category", render: (row) => row.category },
            { key: "classification", label: "Classification", render: (row) => <StatusPill value={row.classification} /> },
            { key: "version", label: "Current version", render: (row) => `v${row.current_version}` },
          ]} emptyTitle="No employee documents visible" />}
          <p className="border-t border-bn2-border px-5 py-3 text-xs text-bn2-muted">Access-controlled downloads are available in <Link className="underline" href="/documents">Documents</Link>.</p>
        </Panel>
      </div>
    </>
  );
}

function EmployeeEdit({ employee, onUpdated }: { employee: Employee; onUpdated: () => void }) {
  const departments = useApiList<Department>("/organisation/departments/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const departmentId = Number(values.get("department"));
    const department = departments.data?.results.find((item) => item.id === departmentId);
    if (!department) { setError("Select an available department."); return; }
    setError(""); setFeedback("");
    try {
      await api(`/employees/${employee.id}/`, { method: "PATCH", body: JSON.stringify({
        work_email: String(values.get("work_email")).trim(),
        job_title: String(values.get("job_title")).trim(),
        department: departmentId,
        organisation: department.organisation,
        manager: values.get("manager") ? Number(values.get("manager")) : null,
        employment_type: String(values.get("employment_type")),
        work_arrangement: String(values.get("work_arrangement")),
        location: String(values.get("location")).trim(),
      }) });
      setFeedback("Employee record updated.");
      onUpdated();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Employee record could not be updated."); }
  }

  async function changeStatus(status: string) {
    setError(""); setFeedback("");
    try {
      await api(`/employees/${employee.id}/change-status/`, { method: "POST", body: JSON.stringify({ status }) });
      setFeedback("Employment status updated.");
      onUpdated();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Status change failed."); }
  }

  async function archive() {
    if (!window.confirm(`Archive ${employee.full_name}? The backend will verify offboarding, assets and reporting dependencies.`)) return;
    setError(""); setFeedback("");
    try {
      await api(`/employees/${employee.id}/archive/`, { method: "POST" });
      setFeedback("Employee archived.");
      onUpdated();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Employee could not be archived."); }
  }

  return (
    <Panel title="Manage employee record" className="mb-5">
      {error && <div className="p-4 pb-0"><Feedback tone="error">{error}</Feedback></div>}
      {feedback && <div className="p-4 pb-0"><Feedback>{feedback}</Feedback></div>}
      <form onSubmit={save} className="grid gap-3 p-5 sm:grid-cols-2 lg:grid-cols-4">
        <Field label="Work email"><input required type="email" name="work_email" defaultValue={employee.work_email} className={inputClass} /></Field>
        <Field label="Job title"><input required name="job_title" defaultValue={employee.job_title} maxLength={120} className={inputClass} /></Field>
        <Field label="Department"><select required name="department" defaultValue={employee.department} className={inputClass}>{(departments.data?.results ?? []).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></Field>
        <Field label="Manager"><select name="manager" defaultValue={employee.manager ?? ""} className={inputClass}><option value="">No manager</option>{(employees.data?.results ?? []).filter((item) => item.id !== employee.id).map((item) => <option key={item.id} value={item.id}>{item.full_name}</option>)}</select></Field>
        <Field label="Employment type"><select name="employment_type" defaultValue={employee.employment_type} className={inputClass}>{["permanent", "fixed_term", "part_time", "intern", "contractor"].map((item) => <option key={item} value={item}>{item.replaceAll("_", " ")}</option>)}</select></Field>
        <Field label="Work arrangement"><select name="work_arrangement" defaultValue={employee.work_arrangement} className={inputClass}><option value="office">Office</option><option value="remote">Remote</option><option value="hybrid">Hybrid</option></select></Field>
        <Field label="Location"><input name="location" defaultValue={employee.location} maxLength={120} className={inputClass} /></Field>
        <div className="flex items-end"><Button type="submit">Save changes</Button></div>
      </form>
      <div className="flex flex-wrap items-end gap-3 border-t border-bn2-border p-5">
        {employee.status === "onboarding" && <Button onClick={() => void changeStatus("active")}>Activate employment</Button>}
        {employee.status === "active" && <Button variant="secondary" onClick={() => void changeStatus("on_leave")}>Mark on leave</Button>}
        {employee.status === "on_leave" && <Button onClick={() => void changeStatus("active")}>Return from leave</Button>}
        {employee.status !== "archived" && <Button variant="danger" onClick={() => void archive()}>Archive employee</Button>}
        <p className="text-xs text-bn2-muted">Status transitions and archival are validated by the backend and preserve history.</p>
      </div>
    </Panel>
  );
}

export function EmployeeDetailScreen() {
  const { user } = useAuth();
  const params = useParams<{ id: string }>();
  const employeeId = params.id;
  const employee = useApiData<Employee>(`/employees/${encodeURIComponent(employeeId)}/`);
  const activity = useApiList<ActivityEvent>(`/employees/${encodeURIComponent(employeeId)}/activity/`);
  const documents = useApiList<EmployeeDocument>("/documents/?page=1");
  if (employee.loading) return <LoadingState label="Loading employee profile..." />;
  if (employee.error || !employee.data) return <ErrorState message={employee.error ?? "Employee record not found."} onRetry={employee.reload} />;
  return (
    <>
      <PageHeader
        eyebrow="Employee directory"
        title={employee.data.full_name}
        description={`${employee.data.job_title} · ${employee.data.department_name}`}
        actions={<Link href="/employees" className="inline-flex min-h-10 items-center rounded-lg border border-bn2-border bg-white px-4 text-sm font-semibold text-slate-700 hover:bg-slate-50">Back to directory</Link>}
      />
      {activity.loading ? <LoadingState label="Loading activity..." /> : activity.error ? (
        <p className="mb-4 text-sm text-bn2-muted">Activity is not available in your current scope.</p>
      ) : <EmployeeDetails employee={employee.data} activity={activity.data?.results ?? []} documents={(documents.data?.results ?? []).filter((document) => document.employee === employee.data?.id)} documentsError={documents.error} canManage={Boolean(user?.permissions.includes("employees.manage"))} onUpdated={employee.reload} />}
    </>
  );
}

export function MyProfileScreen() {
  const profile = useApiData<Employee>("/employees/me/");
  const account = useApiData<AppUser>("/auth/me");
  if (profile.loading || account.loading) return <LoadingState label="Loading your profile..." />;
  if (profile.error || !profile.data) return <ErrorState message={profile.error ?? "No employee profile is linked to this account."} onRetry={profile.reload} />;
  return (
    <>
      <PageHeader title="My profile" description="Your own profile details, limited to information available to your account." actions={<Link href="/settings" className="inline-flex min-h-10 items-center rounded-lg bg-bn2-yellow px-4 text-sm font-semibold text-bn2-navy">Personal settings</Link>} />
      <Panel title={profile.data.full_name} description={profile.data.job_title}>
        <div className="flex items-center gap-4 border-b border-bn2-border px-5 py-4">
          <ProfileAvatar imageUrl={account.data?.profile_image_url} name={profile.data.full_name} size={72} />
          <div>
            <p className="font-semibold text-bn2-navy">{profile.data.full_name}</p>
            <p className="mt-1 text-sm text-bn2-muted">Profile image</p>
          </div>
        </div>
        <dl className="grid gap-x-8 p-5 sm:grid-cols-2 lg:grid-cols-3">
          {[
            ["Employee number", profile.data.employee_number],
            ["Work email", profile.data.work_email],
            ["Department", profile.data.department_name],
            ["Team", profile.data.team?.name],
            ["Manager", profile.data.manager_name],
            ["Employment type", profile.data.employment_type],
            ["Status", profile.data.status],
            ["Work arrangement", profile.data.work_arrangement],
            ["Location", profile.data.location],
            ["Hire date", formatDate(profile.data.hire_date, true)],
            ["Account", account.data?.username],
            ["Role", account.data?.role?.name],
          ].map(([label, value]) => (
            <div key={label} className="border-b border-slate-100 py-4">
              <dt className="text-xs text-bn2-muted">{label}</dt>
              <dd className="mt-1 text-sm font-medium capitalize text-slate-800">{value || "—"}</dd>
            </div>
          ))}
        </dl>
      </Panel>
      <p className="mt-4 text-sm text-bn2-muted">Profile changes are managed through authorised HR workflows. Personal preferences and password are available in <Link className="font-medium text-bn2-blue underline" href="/settings">Personal settings</Link>.</p>
    </>
  );
}

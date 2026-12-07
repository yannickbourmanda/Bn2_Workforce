"use client";

import { useState, type FormEvent, type ReactNode } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import type { Department, Employee } from "@/lib/types";

type Opening = { id: number; department: number; department_name: string; title: string; location: string; employment_type: string; openings: number; status: string; description: string; hiring_manager: number | null; hiring_manager_name: string | null; application_count: number; created_at: string };
type Candidate = { id: number; first_name: string; last_name: string; full_name: string; email: string; phone: string; source: string; status: string; notes: string; created_at: string };
type Application = { id: number; candidate: number; candidate_name: string; job_opening: number; job_title: string; stage: string; status: string; applied_at: string; updated_at: string };
type Interview = { id: number; application: number; scheduled_at: string; interviewer: number | null; interviewer_name: string | null; mode: string; status: string; notes: string };
type Tab = "openings" | "candidates" | "applications" | "interviews";

function AddForm({ title, children, onSubmit }: { title: string; children: ReactNode; onSubmit: (event: FormEvent<HTMLFormElement>) => void }) {
  return (
    <details className="border-b border-bn2-border">
      <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">{title}</summary>
      <form className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2" onSubmit={onSubmit}>{children}</form>
    </details>
  );
}

export function RecruitmentScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const canManage = Boolean(user?.permissions.includes("recruitment.manage"));
  const [tab, setTab] = useState<Tab>("openings");
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const openings = useApiList<Opening>("/recruitment/job-openings/?page=1");
  const candidates = useApiList<Candidate>("/recruitment/candidates/?page=1");
  const applications = useApiList<Application>("/recruitment/applications/?page=1");
  const interviews = useApiList<Interview>("/recruitment/interviews/?page=1");
  const departments = useApiList<Department>("/organisation/departments/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");

  async function submit(
    event: FormEvent<HTMLFormElement>,
    endpoint: string,
    map: (form: FormData) => Record<string, string | number | null>,
    reload: () => void,
  ) {
    event.preventDefault();
    const form = event.currentTarget;
    setError("");
    setFeedback("");
    try {
      await api(endpoint, { method: "POST", body: JSON.stringify(map(new FormData(form))) });
      form.reset();
      setFeedback("Recruitment record created.");
      reload();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The recruitment request failed.");
    }
  }

  async function action(path: string, body: Record<string, string>) {
    setError("");
    setFeedback("");
    try {
      await api(path, { method: "POST", body: JSON.stringify(body) });
      setFeedback("The recruitment record was updated.");
      [openings.reload, candidates.reload, applications.reload, interviews.reload].forEach((reload) => reload());
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The recruitment request failed.");
    }
  }

  const tabs: { value: Tab; label: string }[] = [
    { value: "openings", label: "Job openings" },
    { value: "candidates", label: "Candidates" },
    { value: "applications", label: "Applications" },
    { value: "interviews", label: "Interviews" },
  ];
  const isLoading = tab === "openings" ? openings.loading : tab === "candidates" ? candidates.loading : tab === "applications" ? applications.loading : interviews.loading;
  const listError = tab === "openings" ? openings.error : tab === "candidates" ? candidates.error : tab === "applications" ? applications.error : interviews.error;
  const reload = tab === "openings" ? openings.reload : tab === "candidates" ? candidates.reload : tab === "applications" ? applications.reload : interviews.reload;

  return (
    <>
      <PageHeader title="Recruitment" description="Job openings, candidate profiles, applications and interviews from the recruitment API." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        <div className="flex flex-wrap gap-1 border-b border-bn2-border p-3" role="group" aria-label="Recruitment views">
          {tabs.map((item) => <button key={item.value} type="button" aria-pressed={tab === item.value} onClick={() => setTab(item.value)} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === item.value ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>{item.label}</button>)}
        </div>
        {isLoading ? <LoadingState /> : listError ? <ErrorState message={listError} onRetry={reload} /> : null}
        {tab === "openings" && !isLoading && !listError && (
          <>
            {canManage && <AddForm title="Create job opening" onSubmit={(event) => void submit(event, "/recruitment/job-openings/", (form) => ({
              department: Number(form.get("department")), title: String(form.get("title")).trim(), location: String(form.get("location")).trim(),
              employment_type: String(form.get("employment_type")), openings: Number(form.get("openings")), description: String(form.get("description")).trim(),
              hiring_manager: form.get("hiring_manager") ? Number(form.get("hiring_manager")) : null,
            }), openings.reload)}>
              <Field label="Department"><select required name="department" className={inputClass}><option value="">Select department</option>{(departments.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.name}</option>)}</select></Field>
              <Field label="Title"><input required name="title" maxLength={160} className={inputClass} /></Field>
              <Field label="Location"><input required name="location" maxLength={120} className={inputClass} /></Field>
              <Field label="Employment type"><select name="employment_type" className={inputClass}><option value="permanent">Permanent</option><option value="fixed_term">Fixed term</option><option value="part_time">Part time</option><option value="intern">Intern</option><option value="contractor">Contractor</option></select></Field>
              <Field label="Number of openings"><input required min="1" type="number" name="openings" className={inputClass} />              </Field>
              <Field label="Hiring manager"><select name="hiring_manager" className={inputClass}><option value="">No manager selected</option>{(employees.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.full_name}</option>)}</select></Field>
              <Field label="Description"><textarea required name="description" rows={3} className={inputClass} /></Field>
              <div className="flex items-end"><Button type="submit">Create opening</Button></div>
            </AddForm>}
            <DataTable rows={openings.data?.results ?? []} columns={[
              { key: "title", label: "Role", render: (row) => <span className="font-semibold">{row.title}</span> },
              { key: "department", label: "Department", render: (row) => row.department_name },
              { key: "location", label: "Location", render: (row) => row.location },
              { key: "count", label: "Applications", render: (row) => row.application_count },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
            ]} actions={canManage ? (row) => row.status !== "closed" ? (
              <select aria-label={`Change status for ${row.title}`} className={`${inputClass} min-w-32`} value={row.status} onChange={(event) => void action(`/recruitment/job-openings/${row.id}/transition/`, { status: event.target.value })}>
                <option value={row.status}>{row.status}</option>
                {(row.status === "open" ? ["on_hold", "closed"] : ["open", "closed"]).map((value) => <option key={value} value={value}>{value.replaceAll("_", " ")}</option>)}
              </select>
            ) : null : undefined} emptyTitle="No job openings available" />
          </>
        )}
        {tab === "candidates" && !isLoading && !listError && (
          <>
            {canManage && <AddForm title="Add candidate" onSubmit={(event) => void submit(event, "/recruitment/candidates/", (form) => ({
              first_name: String(form.get("first_name")).trim(), last_name: String(form.get("last_name")).trim(),
              email: String(form.get("email")).trim(), phone: String(form.get("phone")).trim(),
              source: String(form.get("source")).trim(), notes: String(form.get("notes")).trim(),
            }), candidates.reload)}>
              <Field label="First name"><input required name="first_name" maxLength={80} className={inputClass} /></Field>
              <Field label="Last name"><input required name="last_name" maxLength={80} className={inputClass} /></Field>
              <Field label="Email"><input required type="email" name="email" maxLength={254} className={inputClass} /></Field>
              <Field label="Phone"><input name="phone" maxLength={40} className={inputClass} /></Field>
              <Field label="Source"><input name="source" maxLength={80} className={inputClass} /></Field>
              <Field label="Notes"><textarea name="notes" rows={3} className={inputClass} /></Field>
              <div className="flex items-end"><Button type="submit">Add candidate</Button></div>
            </AddForm>}
            <DataTable rows={candidates.data?.results ?? []} columns={[
              { key: "name", label: "Candidate", render: (row) => <span className="font-semibold">{row.full_name}</span> },
              { key: "email", label: "Email", render: (row) => row.email },
              { key: "source", label: "Source", render: (row) => row.source || "—" },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
              { key: "created", label: "Added", render: (row) => dateFormat(row.created_at, true) },
            ]} actions={canManage ? (row) => {
              const next: Record<string, string[]> = { new: ["screening", "rejected", "withdrawn"], screening: ["interview", "rejected", "withdrawn"], interview: ["offer", "rejected", "withdrawn"], offer: ["hired", "rejected", "withdrawn"] };
              return next[row.status]?.length ? <select aria-label={`Change candidate status for ${row.full_name}`} className={`${inputClass} min-w-36`} value={row.status} onChange={(event) => { if (event.target.value !== row.status) void action(`/recruitment/candidates/${row.id}/change-status/`, { status: event.target.value }); }}>
                <option value={row.status}>{row.status}</option>{next[row.status].map((value) => <option key={value} value={value}>{value}</option>)}
              </select> : null;
            } : undefined} emptyTitle="No candidates available" />
          </>
        )}
        {tab === "applications" && !isLoading && !listError && (
          <>
            {canManage && <AddForm title="Create application" onSubmit={(event) => void submit(event, "/recruitment/applications/", (form) => ({
              candidate: Number(form.get("candidate")), job_opening: Number(form.get("job_opening")),
            }), applications.reload)}>
              <Field label="Candidate"><select required name="candidate" className={inputClass}><option value="">Select candidate</option>{(candidates.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.full_name}</option>)}</select></Field>
              <Field label="Open job"><select required name="job_opening" className={inputClass}><option value="">Select open role</option>{(openings.data?.results ?? []).filter((row) => row.status === "open").map((row) => <option key={row.id} value={row.id}>{row.title}</option>)}</select></Field>
              <div className="flex items-end"><Button type="submit">Create application</Button></div>
            </AddForm>}
            <DataTable rows={applications.data?.results ?? []} columns={[
              { key: "candidate", label: "Candidate", render: (row) => <span className="font-semibold">{row.candidate_name}</span> },
              { key: "role", label: "Opening", render: (row) => row.job_title },
              { key: "stage", label: "Stage", render: (row) => <StatusPill value={row.stage} /> },
              { key: "date", label: "Applied", render: (row) => dateFormat(row.applied_at, true) },
            ]} actions={canManage ? (row) => {
              const next: Record<string, string[]> = { applied: ["screening", "rejected"], screening: ["interview", "rejected"], interview: ["offer", "rejected"], offer: ["hired", "rejected"] };
              return next[row.stage]?.length ? <select aria-label={`Change application stage for ${row.candidate_name}`} className={`${inputClass} min-w-36`} value={row.stage} onChange={(event) => { if (event.target.value !== row.stage) void action(`/recruitment/applications/${row.id}/transition/`, { stage: event.target.value }); }}>
                <option value={row.stage}>{row.stage}</option>{next[row.stage].map((value) => <option key={value} value={value}>{value}</option>)}
              </select> : null;
            } : undefined} emptyTitle="No applications available" />
          </>
        )}
        {tab === "interviews" && !isLoading && !listError && (
          <>
            {canManage && <AddForm title="Schedule interview" onSubmit={(event) => void submit(event, "/recruitment/interviews/", (form) => ({
              application: Number(form.get("application")), scheduled_at: new Date(String(form.get("scheduled_at"))).toISOString(),
              interviewer: form.get("interviewer") ? Number(form.get("interviewer")) : null,
              mode: String(form.get("mode")), notes: String(form.get("notes")).trim(),
            }), interviews.reload)}>
              <Field label="Application"><select required name="application" className={inputClass}><option value="">Select application</option>{(applications.data?.results ?? []).map((row) => <option key={row.id} value={row.id}>{row.candidate_name} · {row.job_title}</option>)}</select></Field>
              <Field label="Date and time"><input required name="scheduled_at" type="datetime-local" className={inputClass} /></Field>
              <Field label="Interviewer account ID (optional)"><input name="interviewer" type="number" min="1" className={inputClass} /></Field>
              <Field label="Format"><select name="mode" className={inputClass}><option value="video">Video</option><option value="onsite">On site</option><option value="phone">Phone</option></select></Field>
              <Field label="Notes"><textarea name="notes" rows={2} className={inputClass} /></Field>
              <div className="flex items-end"><Button type="submit">Schedule interview</Button></div>
            </AddForm>}
            <DataTable rows={interviews.data?.results ?? []} columns={[
              { key: "candidate", label: "Application", render: (row) => applications.data?.results.find((item) => item.id === row.application)?.candidate_name ?? `Application ${row.application}` },
              { key: "scheduled", label: "Scheduled", render: (row) => dateFormat(row.scheduled_at) },
              { key: "interviewer", label: "Interviewer", render: (row) => row.interviewer_name ?? "Unassigned" },
              { key: "mode", label: "Format", render: (row) => row.mode },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
            ]} actions={(row) => row.status === "scheduled" && (canManage || row.interviewer === user?.id) ? (
              <select aria-label={`Update interview status for application ${row.application}`} className={inputClass} value={row.status} onChange={(event) => {
                if (event.target.value !== row.status) void action(`/recruitment/interviews/${row.id}/transition/`, { status: event.target.value });
              }}>
                <option value="scheduled">Scheduled</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
              </select>
            ) : null} emptyTitle="No interviews scheduled" />
          </>
        )}
      </Panel>
    </>
  );
}

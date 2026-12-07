"use client";

import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import type { Employee } from "@/lib/types";

type ChecklistTask = { id: number; title: string; category: string; assignee: number | null; due_date: string | null; status: string; completed_at: string | null; required_document?: boolean; document?: number | null };
type Onboarding = { id: number; employee: number; employee_name: string; start_date: string; status: string; owner: number; notes: string; progress: number; tasks: ChecklistTask[]; created_at: string };
type Offboarding = { id: number; employee: number; employee_name: string; last_day: string; reason: string; status: string; owner: number; access_revoked: boolean; notes: string; progress: number; tasks: ChecklistTask[]; created_at: string };
type LifecycleDocument = { id: number; title: string; employee: number | null };

export function OnboardingScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const canManage = Boolean(user?.permissions.includes("onboarding.manage"));
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const cases = useApiList<Onboarding>("/onboarding/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");
  const documents = useApiList<LifecycleDocument>("/documents/?page=1");

  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    await mutate("/onboarding/", "POST", {
      employee: Number(data.get("employee")), start_date: data.get("start_date"), notes: String(data.get("notes")).trim(),
    }, () => { form.reset(); cases.reload(); });
  }

  async function addTask(event: FormEvent<HTMLFormElement>, caseId: number) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    await mutate(`/onboarding/${caseId}/add-task/`, "POST", {
      title: String(data.get("title")).trim(), category: String(data.get("category")).trim(),
    due_date: data.get("due_date") || null, assignee: data.get("assignee") ? Number(data.get("assignee")) : null,
    required_document: data.get("required_document") === "on",
    }, () => { form.reset(); cases.reload(); });
  }

  async function mutate(path: string, method: string, body: Record<string, unknown>, done: () => void) {
    setError(""); setFeedback("");
    try { await api(path, { method, body: JSON.stringify(body) }); setFeedback("Onboarding record updated."); done(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "The onboarding request failed."); }
  }

  return (
    <>
      <PageHeader title="Onboarding" description="Create onboarding cases, manage checklists and track completion using HR workflow records." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel title="Onboarding cases" description="Case progress and checklist status come from the backend.">
        {canManage && <form onSubmit={create} className="grid gap-3 border-b border-bn2-border bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4">
          <Field label="Employee"><select required name="employee" className={inputClass}><option value="">Select employee</option>{(employees.data?.results ?? []).map((employee) => <option key={employee.id} value={employee.id}>{employee.full_name}</option>)}</select></Field>
          <Field label="Start date"><input required type="date" name="start_date" className={inputClass} /></Field>
          <Field label="Notes"><input name="notes" maxLength={1000} className={inputClass} /></Field>
          <div className="flex items-end"><Button type="submit">Create case</Button></div>
        </form>}
        {cases.loading ? <LoadingState /> : cases.error ? <ErrorState message={cases.error} onRetry={cases.reload} /> : (
          <div className="divide-y divide-bn2-border">
            {(cases.data?.results ?? []).length === 0 && <p className="p-6 text-sm text-bn2-muted">No onboarding cases available.</p>}
            {(cases.data?.results ?? []).map((item) => (
              <article key={item.id} className="p-5">
                <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                  <div>
                    <h2 className="font-semibold text-bn2-navy">{item.employee_name}</h2>
                    <p className="mt-1 text-sm text-bn2-muted">Start {dateFormat(item.start_date, true)} · {item.progress}% complete</p>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <StatusPill value={item.status} />
                    {canManage && item.status === "draft" && <Button className="px-3" onClick={() => void mutate(`/onboarding/${item.id}/start/`, "POST", {}, cases.reload)}>Start</Button>}
                    {canManage && item.status === "in_progress" && <Button className="px-3" onClick={() => void mutate(`/onboarding/${item.id}/complete/`, "POST", {}, cases.reload)}>Complete case</Button>}
                  </div>
                </div>
                {item.tasks.length > 0 && (
                  <ul className="mt-4 divide-y divide-slate-100 rounded-lg border border-bn2-border">
                    {item.tasks.map((task) => <li key={task.id} className="flex flex-col justify-between gap-2 px-4 py-3 sm:flex-row sm:items-center">
                      <div><p className="text-sm font-medium">{task.title}{task.required_document ? " · Required document" : ""}</p><p className="text-xs text-bn2-muted">{task.category}{task.due_date ? ` · Due ${dateFormat(task.due_date, true)}` : ""}{task.document ? " · Document attached" : ""}</p></div>
                      <div className="flex flex-wrap items-center gap-2"><StatusPill value={task.status} />
                        {canManage && task.required_document && !task.document && <form className="flex gap-2" onSubmit={(event) => {
                          event.preventDefault();
                          const documentId = Number(new FormData(event.currentTarget).get("document"));
                          void mutate(`/onboarding/${item.id}/attach-document/`, "POST", { task_id: task.id, document_id: documentId }, cases.reload);
                        }}>
                          <label className="sr-only" htmlFor={`onboarding-document-${task.id}`}>Attach required document</label>
                          <select required name="document" id={`onboarding-document-${task.id}`} className={`${inputClass} min-w-36`}><option value="">Select document</option>{(documents.data?.results ?? []).filter((document) => document.employee === null || document.employee === item.employee).map((document) => <option key={document.id} value={document.id}>{document.title}</option>)}</select>
                          <Button type="submit" className="px-3" variant="secondary">Attach</Button>
                        </form>}
                        {task.status !== "done" && (canManage || task.assignee === user?.id) && <Button className="px-3" variant="secondary" onClick={() => void mutate(`/onboarding/${item.id}/complete-task/`, "POST", { task_id: task.id }, cases.reload)}>Mark complete</Button>}
                      </div>
                    </li>)}
                  </ul>
                )}
                {canManage && ["draft", "in_progress"].includes(item.status) && <form onSubmit={(event) => void addTask(event, item.id)} className="mt-4 grid gap-2 rounded-lg bg-slate-50 p-3 sm:grid-cols-4">
                  <Field label="Checklist task"><input required name="title" maxLength={160} className={inputClass} /></Field>
                  <Field label="Category"><input name="category" maxLength={60} defaultValue="general" className={inputClass} /></Field>
                  <Field label="Due date"><input name="due_date" type="date" className={inputClass} /></Field>
                  <label className="flex items-center gap-2 text-sm"><input name="required_document" type="checkbox" className="h-4 w-4 accent-bn2-blue" />Requires document</label>
                  <div className="flex items-end"><Button type="submit" variant="secondary">Add task</Button></div>
                </form>}
              </article>
            ))}
          </div>
        )}
      </Panel>
    </>
  );
}

export function OffboardingScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const canManage = Boolean(user?.permissions.includes("offboarding.manage"));
  const canRevoke = user?.role?.code === "it_admin" && user.permissions.includes("assets.manage");
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const cases = useApiList<Offboarding>("/offboarding/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");

  async function mutate(path: string, body: Record<string, unknown> = {}, done: () => void = cases.reload) {
    setError(""); setFeedback("");
    try { await api(path, { method: "POST", body: JSON.stringify(body) }); setFeedback("Offboarding record updated."); done(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "The offboarding request failed."); }
  }
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    await mutate("/offboarding/", {
      employee: Number(data.get("employee")), last_day: data.get("last_day"),
      reason: String(data.get("reason")).trim(), notes: String(data.get("notes")).trim(),
    }, () => { form.reset(); cases.reload(); });
  }
  async function addTask(event: FormEvent<HTMLFormElement>, caseId: number) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    await mutate(`/offboarding/${caseId}/add-task/`, {
      title: String(data.get("title")).trim(), category: String(data.get("category")).trim(),
      due_date: data.get("due_date") || null,
    }, () => { form.reset(); cases.reload(); });
  }

  return (
    <>
      <PageHeader title="Offboarding" description="Manage exit checklists, returned assets, access revocation and historical employee status." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel title="Offboarding cases" description="Completion is blocked until tasks, assigned assets and access revocation are recorded.">
        {canManage && <form onSubmit={create} className="grid gap-3 border-b border-bn2-border bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4">
          <Field label="Employee"><select required name="employee" className={inputClass}><option value="">Select employee</option>{(employees.data?.results ?? []).filter((employee) => employee.status !== "archived").map((employee) => <option key={employee.id} value={employee.id}>{employee.full_name}</option>)}</select></Field>
          <Field label="Last day"><input required type="date" name="last_day" className={inputClass} /></Field>
          <Field label="Reason"><input name="reason" maxLength={500} className={inputClass} /></Field>
          <Field label="Notes"><input name="notes" maxLength={1000} className={inputClass} /></Field>
          <div className="flex items-end"><Button type="submit">Create case</Button></div>
        </form>}
        {cases.loading ? <LoadingState /> : cases.error ? <ErrorState message={cases.error} onRetry={cases.reload} /> : (
          <div className="divide-y divide-bn2-border">
            {(cases.data?.results ?? []).length === 0 && <p className="p-6 text-sm text-bn2-muted">No offboarding cases available.</p>}
            {(cases.data?.results ?? []).map((item) => (
              <article key={item.id} className="p-5">
                <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                  <div>
                    <h2 className="font-semibold text-bn2-navy">{item.employee_name}</h2>
                    <p className="mt-1 text-sm text-bn2-muted">Last day {dateFormat(item.last_day, true)} · {item.progress}% complete · Access {item.access_revoked ? "revoked" : "not revoked"}</p>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <StatusPill value={item.status} />
                    {canManage && item.status === "draft" && <Button className="px-3" onClick={() => void mutate(`/offboarding/${item.id}/start/`)}>Start</Button>}
                    {canRevoke && !item.access_revoked && ["draft", "in_progress"].includes(item.status) && <Button className="px-3" variant="secondary" onClick={() => void mutate(`/offboarding/${item.id}/revoke-access/`)}>Record access revoked</Button>}
                    {canManage && item.status === "in_progress" && <Button className="px-3" onClick={() => void mutate(`/offboarding/${item.id}/complete/`)}>Complete case</Button>}
                  </div>
                </div>
                {item.tasks.length > 0 && <ul className="mt-4 divide-y divide-slate-100 rounded-lg border border-bn2-border">
                  {item.tasks.map((task) => <li key={task.id} className="flex flex-col justify-between gap-2 px-4 py-3 sm:flex-row sm:items-center">
                    <div><p className="text-sm font-medium">{task.title}</p><p className="text-xs text-bn2-muted">{task.category}{task.due_date ? ` · Due ${dateFormat(task.due_date, true)}` : ""}</p></div>
                    <div className="flex items-center gap-2"><StatusPill value={task.status} />
                      {task.status !== "done" && (canManage || task.assignee === user?.id) && <Button className="px-3" variant="secondary" onClick={() => void mutate(`/offboarding/${item.id}/complete-task/`, { task_id: task.id })}>Mark complete</Button>}
                    </div>
                  </li>)}
                </ul>}
                {canManage && ["draft", "in_progress"].includes(item.status) && <form onSubmit={(event) => void addTask(event, item.id)} className="mt-4 grid gap-2 rounded-lg bg-slate-50 p-3 sm:grid-cols-4">
                  <Field label="Exit checklist task"><input required name="title" maxLength={160} className={inputClass} /></Field>
                  <Field label="Category"><input name="category" maxLength={60} defaultValue="general" className={inputClass} /></Field>
                  <Field label="Due date"><input name="due_date" type="date" className={inputClass} /></Field>
                  <div className="flex items-end"><Button type="submit" variant="secondary">Add task</Button></div>
                </form>}
              </article>
            ))}
          </div>
        )}
      </Panel>
    </>
  );
}

"use client";

import { useState, type FormEvent, type ReactNode } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import type { Department, Employee, TaskRecord } from "@/lib/types";

type DailyReport = { id: number; employee: number; employee_name: string; date: string; summary: string; hours_worked: string; blockers: string; status: string; feedback: string; created_at: string };
type Tab = "tasks" | "reports";

function CreateForm({ title, children }: { title: string; children: ReactNode }) {
  return <details className="border-b border-bn2-border"><summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">{title}</summary>{children}</details>;
}

export function TasksScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const [tab, setTab] = useState<Tab>("tasks");
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const [reviewFeedback, setReviewFeedback] = useState("");
  const tasks = useApiList<TaskRecord>("/tasks/?page=1");
  const reports = useApiList<DailyReport>("/daily-reports/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");
  const departments = useApiList<Department>("/organisation/departments/?page=1");
  const canManage = Boolean(user?.permissions.includes("tasks.manage"));

  async function action(path: string, method = "POST", body: Record<string, unknown> = {}): Promise<boolean> {
    setError(""); setFeedback("");
    try {
      await api(path, { method, body: JSON.stringify(body) });
      setFeedback("Task or report updated.");
      tasks.reload(); reports.reload();
      return true;
    } catch (reason) { setError(reason instanceof Error ? reason.message : "The request failed."); }
    return false;
  }

  async function createTask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const saved = await action("/tasks/", "POST", {
      title: String(data.get("title")).trim(), description: String(data.get("description")).trim(),
      assignee: data.get("assignee") ? Number(data.get("assignee")) : null,
      department: data.get("department") ? Number(data.get("department")) : null,
      due_date: data.get("due_date") || null, priority: String(data.get("priority")),
    });
    if (saved) form.reset();
  }

  async function addComment(event: FormEvent<HTMLFormElement>, taskId: number) {
    event.preventDefault();
    const form = event.currentTarget;
    const content = String(new FormData(form).get("content")).trim();
    const saved = await action(`/tasks/${taskId}/add-comment/`, "POST", { content });
    if (saved) form.reset();
  }

  async function createReport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const saved = await action("/daily-reports/", "POST", {
      date: values.get("date"), summary: String(values.get("summary")).trim(),
      hours_worked: Number(values.get("hours_worked")), blockers: String(values.get("blockers")).trim(),
    });
    if (saved) form.reset();
  }

  return (
    <>
      <PageHeader title="Tasks & reports" description="Assignments, workflow progress, comments and daily reports from the operations API." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        <div className="flex gap-1 border-b border-bn2-border p-3" role="group" aria-label="Task and report views">
          <button type="button" aria-pressed={tab === "tasks"} onClick={() => setTab("tasks")} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === "tasks" ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>Tasks</button>
          <button type="button" aria-pressed={tab === "reports"} onClick={() => setTab("reports")} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === "reports" ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>Daily reports</button>
        </div>
        {tab === "tasks" && canManage && <CreateForm title="Create task">
          <form onSubmit={createTask} className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-3">
            <Field label="Task title"><input required name="title" maxLength={180} className={inputClass} /></Field>
            <Field label="Assign employee"><select name="assignee" className={inputClass}><option value="">Unassigned</option>{(employees.data?.results ?? []).map((employee) => <option key={employee.id} value={employee.id}>{employee.full_name}</option>)}</select></Field>
            <Field label="Department"><select name="department" className={inputClass}><option value="">Derive from assignee</option>{(departments.data?.results ?? []).map((department) => <option key={department.id} value={department.id}>{department.name}</option>)}</select></Field>
            <Field label="Priority"><select name="priority" className={inputClass}><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option></select></Field>
            <Field label="Due date"><input name="due_date" type="date" className={inputClass} /></Field>
            <Field label="Description"><textarea name="description" rows={2} className={inputClass} /></Field>
            <div className="flex items-end"><Button type="submit">Create task</Button></div>
          </form>
        </CreateForm>}
        {tab === "tasks" && (tasks.loading ? <LoadingState /> : tasks.error ? <ErrorState message={tasks.error} onRetry={tasks.reload} /> : (
          <DataTable rows={tasks.data?.results ?? []} columns={[
            { key: "title", label: "Task", render: (row) => <span className="font-semibold">{row.title}</span> },
            { key: "assignee", label: "Assignee", render: (row) => row.assignee_name ?? "Unassigned" },
            { key: "department", label: "Department", render: (row) => row.department_name ?? "—" },
            { key: "priority", label: "Priority", render: (row) => <span className="capitalize">{row.priority}</span> },
            { key: "due", label: "Due", render: (row) => dateFormat(row.due_date, true) },
            { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
          ]} actions={(row) => {
            const assignedToMe = row.assignee === user?.employee_id;
            const next: Record<string, string[]> = { todo: ["in_progress", "cancelled"], in_progress: ["blocked", "review", "done", "cancelled"], blocked: ["in_progress", "cancelled"], review: ["in_progress", "done"] };
            const canUpdate = canManage || assignedToMe;
            return <div className="flex flex-col gap-2">
              {canUpdate && next[row.status]?.length > 0 && <select aria-label={`Update status for ${row.title}`} className={`${inputClass} min-w-36`} defaultValue="" onChange={(event) => { if (event.target.value) void action(`/tasks/${row.id}/transition/`, "POST", { status: event.target.value }); }}>
                <option value="">Update status…</option>{next[row.status].map((status) => <option key={status} value={status}>{status.replaceAll("_", " ")}</option>)}
              </select>}
              <details><summary className="cursor-pointer text-xs font-semibold text-bn2-blue">Comments ({row.comments.length})</summary>
                <ul className="my-2 max-h-32 overflow-y-auto text-xs">{row.comments.map((comment) => <li key={comment.id} className="border-b py-1"><strong>{comment.author_name}:</strong> {comment.content}</li>)}</ul>
                <form onSubmit={(event) => void addComment(event, row.id)} className="flex gap-1">
                  <label className="sr-only" htmlFor={`task-comment-${row.id}`}>Add a comment</label>
                  <input id={`task-comment-${row.id}`} name="content" required maxLength={4000} className={`${inputClass} min-w-32`} />
                  <Button type="submit" className="px-2">Add</Button>
                </form>
              </details>
            </div>;
          }} emptyTitle="No tasks available" />
        ))}
        {tab === "reports" && user?.employee_id && <CreateForm title="Create daily report">
          <form onSubmit={createReport} className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4">
            <Field label="Report date"><input required name="date" type="date" className={inputClass} /></Field>
            <Field label="Hours worked"><input required name="hours_worked" type="number" step="0.5" min="0" max="24" className={inputClass} /></Field>
            <Field label="Summary"><textarea required name="summary" rows={2} className={inputClass} /></Field>
            <Field label="Blockers"><textarea name="blockers" rows={2} className={inputClass} /></Field>
            <div className="flex items-end"><Button type="submit">Save report</Button></div>
          </form>
        </CreateForm>}
        {tab === "reports" && (
          <>
          {canManage && <div className="border-b border-bn2-border p-4"><Field label="Review feedback (required when requesting changes)"><input className={inputClass} value={reviewFeedback} onChange={(event) => setReviewFeedback(event.target.value)} /></Field></div>}
          {reports.loading ? <LoadingState /> : reports.error ? <ErrorState message={reports.error} onRetry={reports.reload} /> : <DataTable rows={reports.data?.results ?? []} columns={[
            { key: "date", label: "Date", render: (row) => dateFormat(row.date, true) },
            { key: "employee", label: "Employee", render: (row) => row.employee_name },
            { key: "summary", label: "Summary", render: (row) => row.summary },
            { key: "hours", label: "Hours", render: (row) => row.hours_worked },
            { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
            { key: "feedback", label: "Feedback", render: (row) => row.feedback || "—" },
          ]} actions={(row) => <div className="flex gap-2">
            {row.employee === user?.employee_id && ["draft", "rejected"].includes(row.status) && <Button className="px-3" onClick={() => void action(`/daily-reports/${row.id}/submit/`)}>Submit</Button>}
            {canManage && row.status === "submitted" && <>
              <Button className="px-3" onClick={() => void action(`/daily-reports/${row.id}/review/`, "POST", { decision: "reviewed", feedback: "" })}>Mark reviewed</Button>
              <Button className="px-3" variant="danger" disabled={!reviewFeedback.trim()} onClick={() => void action(`/daily-reports/${row.id}/review/`, "POST", { decision: "rejected", feedback: reviewFeedback })}>Request changes</Button>
            </>}
          </div>} emptyTitle="No daily reports available" />}
          </>
        )}
      </Panel>
    </>
  );
}

"use client";

import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import type { LeaveRequest } from "@/lib/types";

type LeaveType = { id: number; name: string; code: string; is_paid: boolean; requires_approval: boolean; annual_allowance_days: string | null; is_demo: boolean; is_active: boolean };
type Tab = "requests" | "types";

export function LeaveScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const [tab, setTab] = useState<Tab>("requests");
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const requests = useApiList<LeaveRequest>("/leave/?page=1");
  const types = useApiList<LeaveType>("/leave-types/?page=1");
  const canApprove = Boolean(user?.permissions.includes("leave.approve"));

  async function submitRequest(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setError("");
    setFeedback("");
    try {
      await api("/leave/", { method: "POST", body: JSON.stringify({
        leave_type: Number(values.get("leave_type")),
        start_date: values.get("start_date"),
        end_date: values.get("end_date"),
        days: Number(values.get("days")),
        reason: String(values.get("reason")).trim(),
      }) });
      form.reset();
      setFeedback("Leave request submitted.");
      requests.reload();
    } catch (reasonValue) {
      setError(reasonValue instanceof Error ? reasonValue.message : "The leave request could not be submitted.");
    }
  }

  async function action(path: string, body: Record<string, string> = {}) {
    setError("");
    setFeedback("");
    try {
      await api(path, { method: "POST", body: JSON.stringify(body) });
      setFeedback("Leave request updated.");
      requests.reload();
    } catch (reasonValue) {
      setError(reasonValue instanceof Error ? reasonValue.message : "The leave request could not be updated.");
    }
  }

  return (
    <>
      <PageHeader title="Leave & requests" description="Submit and review leave requests using configured leave categories. No leave balance or statutory entitlement is inferred." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        <div className="flex gap-1 border-b border-bn2-border p-3" role="group" aria-label="Leave views">
          <button type="button" aria-pressed={tab === "requests"} onClick={() => setTab("requests")} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === "requests" ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>Requests</button>
          <button type="button" aria-pressed={tab === "types"} onClick={() => setTab("types")} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === "types" ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>Leave categories</button>
        </div>
        {tab === "requests" && user?.employee_id && (
          <form onSubmit={submitRequest} className="grid gap-3 border-b border-bn2-border bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-3">
            <p className="text-sm font-semibold sm:col-span-2 lg:col-span-3">Submit a leave request</p>
            <Field label="Leave category"><select name="leave_type" required className={inputClass}><option value="">Select category</option>{(types.data?.results ?? []).filter((item) => item.is_active).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></Field>
            <Field label="First day"><input name="start_date" required type="date" className={inputClass} /></Field>
            <Field label="Last day"><input name="end_date" required type="date" className={inputClass} /></Field>
            <Field label="Requested days"><input name="days" required type="number" step="0.5" min="0.5" className={inputClass} /></Field>
            <Field label="Reason"><input name="reason" maxLength={500} className={inputClass} /></Field>
            <div className="flex items-end"><Button type="submit">Submit request</Button></div>
          </form>
        )}
        {tab === "requests" && (
          <>
            <div className="border-b border-bn2-border p-4">
              <Field label="Decision reason (required when rejecting)"><input className={inputClass} value={reason} onChange={(event) => setReason(event.target.value)} /></Field>
            </div>
            {requests.loading ? <LoadingState /> : requests.error ? <ErrorState message={requests.error} onRetry={requests.reload} /> : (
              <DataTable rows={requests.data?.results ?? []} columns={[
                { key: "employee", label: "Employee", render: (row) => row.employee_name },
                { key: "type", label: "Category", render: (row) => row.leave_type_name },
                { key: "dates", label: "Dates", render: (row) => `${dateFormat(row.start_date, true)} – ${dateFormat(row.end_date, true)}` },
                { key: "days", label: "Days", render: (row) => row.days },
                { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
                { key: "decision", label: "Decision comment", render: (row) => row.decision_reason || row.cancellation_reason || "—" },
              ]} actions={(row) => <div className="flex flex-wrap gap-2">
                {canApprove && row.status === "pending" && <>
                  <Button className="px-3" onClick={() => void action(`/leave/${row.id}/approve/`)}>Approve</Button>
                  <Button className="px-3" variant="danger" onClick={() => void action(`/leave/${row.id}/reject/`, { reason })}>Reject</Button>
                </>}
                {canApprove && row.status === "cancellation_requested" && <Button className="px-3" variant="danger" onClick={() => void action(`/leave/${row.id}/confirm-cancellation/`, { reason })}>Confirm cancellation</Button>}
                {row.employee === user?.employee_id && ["pending", "approved"].includes(row.status) && <Button className="px-3" variant="secondary" onClick={() => void action(`/leave/${row.id}/cancel/`, {})}>Cancel request</Button>}
              </div>} emptyTitle="No leave requests" />
            )}
          </>
        )}
        {tab === "types" && (types.loading ? <LoadingState /> : types.error ? <ErrorState message={types.error} onRetry={types.reload} /> : (
          <>
            <DataTable rows={types.data?.results ?? []} columns={[
              { key: "name", label: "Category", render: (row) => <span className="font-semibold">{row.name}</span> },
              { key: "code", label: "Code", render: (row) => row.code },
              { key: "paid", label: "Paid", render: (row) => row.is_paid ? "Yes" : "No" },
              { key: "approval", label: "Approval required", render: (row) => row.requires_approval ? "Yes" : "No" },
              { key: "allowance", label: "Configured annual allowance", render: (row) => row.annual_allowance_days ?? "Not configured" },
              { key: "active", label: "State", render: (row) => <StatusPill value={row.is_active ? "active" : "inactive"} /> },
            ]} emptyTitle="No leave categories configured" />
            <p className="border-t border-bn2-border px-5 py-4 text-xs text-bn2-muted">A configured allowance is displayed only when one exists. No balance or entitlement is calculated in the interface.</p>
          </>
        ))}
      </Panel>
    </>
  );
}

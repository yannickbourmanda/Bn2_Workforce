"use client";

import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import { useApiData } from "@/lib/use-api-data";
import type { AttendanceRecord, Employee } from "@/lib/types";

type Correction = {
  id: number; attendance: number; employee_name: string; proposed_check_in: string | null;
  proposed_check_out: string | null; requested_by: number; reason: string; status: string; decision_reason: string; created_at: string;
};
type Schedule = {
  id: number; employee: number; weekday: number; start_time: string; end_time: string;
  timezone: string; work_arrangement: string; effective_from: string; effective_to: string | null;
};
type Timesheet = { attendance_id: number; employee_id: number; date: string; worked_minutes: number | null; status: string };
type TimesheetData = { entries: Timesheet[]; total_worked_minutes: number };

export function AttendanceScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const [tab, setTab] = useState<"history" | "timesheets" | "corrections" | "schedules">("history");
  const [range, setRange] = useState({ start: "", end: "" });
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const [decisionReason, setDecisionReason] = useState("");
  const params = new URLSearchParams();
  if (range.start) params.set("start_date", range.start);
  if (range.end) params.set("end_date", range.end);
  const query = params.toString() ? `?${params.toString()}` : "";
  const records = useApiList<AttendanceRecord>(`/attendance/${query}`);
  const corrections = useApiList<Correction>("/attendance-corrections/?page=1");
  const schedules = useApiList<Schedule>("/work-schedules/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");
  const timesheets = useApiData<TimesheetData>(`/attendance/timesheets/${query}`);
  const ownAttendance = records.data?.results.find((row) => row.employee === user?.employee_id && row.check_in && !row.check_out);
  const activeBreak = ownAttendance?.breaks.find((row) => !row.end);
  const canCheckIn = Boolean(user?.employee_id && !ownAttendance);
  const canCheckOut = Boolean(ownAttendance);

  async function act(path: string, method = "POST", body: Record<string, unknown> = {}): Promise<boolean> {
    setError("");
    setFeedback("");
    try {
      await api(path, { method, body: JSON.stringify(body) });
      setFeedback("Attendance record updated.");
      records.reload();
      corrections.reload();
      timesheets.reload();
      return true;
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The attendance request failed.");
      return false;
    }
  }

  async function requestCorrection(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    if (!values.get("proposed_check_in") && !values.get("proposed_check_out") && !String(values.get("proposed_notes")).trim()) {
      setError("Enter at least one proposed correction.");
      return;
    }
    const saved = await act("/attendance-corrections/", "POST", {
      attendance: Number(values.get("attendance")),
      proposed_check_in: values.get("proposed_check_in") ? new Date(String(values.get("proposed_check_in"))).toISOString() : null,
      proposed_check_out: values.get("proposed_check_out") ? new Date(String(values.get("proposed_check_out"))).toISOString() : null,
      proposed_notes: String(values.get("proposed_notes")).trim(),
      reason: String(values.get("reason")).trim(),
    });
    if (saved) form.reset();
  }

  const tabs = [
    { value: "history", label: "Attendance history" },
    { value: "timesheets", label: "Timesheets" },
    { value: "corrections", label: "Correction requests" },
    { value: "schedules", label: "Schedules" },
  ] as const;
  const tabList = tab === "history" ? records : tab === "timesheets" ? timesheets : tab === "corrections" ? corrections : schedules;

  return (
    <>
      <PageHeader
        title="Attendance"
        description="Check-in/out, breaks, timesheets, correction requests and schedule records."
        actions={user?.employee_id ? <>
          {canCheckIn && <Button onClick={() => void act("/attendance/check-in/")}>Check in</Button>}
          {canCheckOut && !activeBreak && <Button onClick={() => void act("/attendance/check-out/")}>Check out</Button>}
          {ownAttendance && !activeBreak && <Button variant="secondary" onClick={() => void act(`/attendance/${ownAttendance.id}/start-break/`, "POST", { break_type: "lunch" })}>Start lunch break</Button>}
          {ownAttendance && activeBreak && <Button variant="secondary" onClick={() => void act(`/attendance/${ownAttendance.id}/end-break/`)}>End break</Button>}
        </> : undefined}
      />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        <div className="flex flex-wrap gap-1 border-b border-bn2-border p-3" role="group" aria-label="Attendance views">
          {tabs.map((item) => <button key={item.value} type="button" aria-pressed={tab === item.value} onClick={() => setTab(item.value)} className={`min-h-10 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 ${tab === item.value ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}>{item.label}</button>)}
        </div>
        {(tab === "history" || tab === "timesheets") && (
          <div className="flex flex-wrap items-end gap-3 border-b border-bn2-border p-4">
            <Field label="From"><input type="date" className={inputClass} value={range.start} onChange={(event) => setRange((value) => ({ ...value, start: event.target.value }))} /></Field>
            <Field label="To"><input type="date" className={inputClass} value={range.end} onChange={(event) => setRange((value) => ({ ...value, end: event.target.value }))} /></Field>
            <p className="pb-2 text-xs text-bn2-muted">Dates are interpreted by the backend using the employee schedule timezone.</p>
          </div>
        )}
        {tabList.loading ? <LoadingState /> : tabList.error ? <ErrorState message={tabList.error} onRetry={tabList.reload} /> : null}
        {tab === "history" && !records.loading && !records.error && (
          <DataTable rows={records.data?.results ?? []} columns={[
            { key: "employee", label: "Employee", render: (row) => row.employee_name },
            { key: "date", label: "Date", render: (row) => dateFormat(row.date, true) },
            { key: "checkin", label: "Check in", render: (row) => dateFormat(row.check_in) },
            { key: "checkout", label: "Check out", render: (row) => dateFormat(row.check_out) },
            { key: "minutes", label: "Worked", render: (row) => row.worked_minutes === null ? "In progress" : `${Math.floor(row.worked_minutes / 60)}h ${row.worked_minutes % 60}m` },
            { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
          ]} emptyTitle="No attendance records in this period" />
        )}
        {tab === "timesheets" && !timesheets.loading && !timesheets.error && (
          <>
            <DataTable rows={(timesheets.data?.entries ?? []).map((entry) => ({ id: entry.attendance_id, ...entry }))} columns={[
              { key: "date", label: "Date", render: (row) => dateFormat(row.date, true) },
              { key: "minutes", label: "Worked time", render: (row) => row.worked_minutes === null ? "In progress" : `${Math.floor(row.worked_minutes / 60)}h ${row.worked_minutes % 60}m` },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
            ]} emptyTitle="No timesheet entries in this period" />
            <p className="border-t border-bn2-border px-5 py-4 text-sm font-semibold">Total: {timesheets.data ? `${Math.floor(timesheets.data.total_worked_minutes / 60)}h ${timesheets.data.total_worked_minutes % 60}m` : "—"}</p>
          </>
        )}
        {tab === "corrections" && !corrections.loading && !corrections.error && (
          <>
            {user?.employee_id && <form onSubmit={requestCorrection} className="grid gap-3 border-b border-bn2-border bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-3">
              <p className="text-sm font-semibold sm:col-span-2 lg:col-span-3">Request an attendance correction</p>
              <Field label="Attendance record"><select required name="attendance" className={inputClass}><option value="">Select a record</option>{(records.data?.results ?? []).filter((row) => row.employee === user.employee_id).map((row) => <option key={row.id} value={row.id}>{row.date}</option>)}</select></Field>
              <Field label="Proposed check-in"><input name="proposed_check_in" type="datetime-local" className={inputClass} /></Field>
              <Field label="Proposed check-out"><input name="proposed_check_out" type="datetime-local" className={inputClass} /></Field>
              <Field label="Reason"><input name="reason" required maxLength={500} className={inputClass} /></Field>
              <Field label="Proposed notes"><input name="proposed_notes" maxLength={500} className={inputClass} /></Field>
              <div className="flex items-end"><Button type="submit">Submit correction request</Button></div>
            </form>}
            <div className="border-b border-bn2-border p-4">
              <Field label="Decision comment (required for rejection)"><input className={inputClass} value={decisionReason} onChange={(event) => setDecisionReason(event.target.value)} /></Field>
            </div>
            <DataTable rows={corrections.data?.results ?? []} columns={[
              { key: "employee", label: "Employee", render: (row) => row.employee_name },
              { key: "requested", label: "Requested", render: (row) => dateFormat(row.created_at) },
              { key: "reason", label: "Reason", render: (row) => row.reason },
              { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
              { key: "review", label: "Review comment", render: (row) => row.decision_reason || "—" },
            ]} actions={(row) => row.status === "pending" && row.requested_by !== user?.id ? <div className="flex gap-2">
              <Button className="px-3" onClick={() => void act(`/attendance-corrections/${row.id}/approve/`, "POST", { reason: decisionReason })}>Approve</Button>
              <Button className="px-3" variant="danger" onClick={() => void act(`/attendance-corrections/${row.id}/reject/`, "POST", { reason: decisionReason })}>Reject</Button>
            </div> : null} emptyTitle="No correction requests" />
          </>
        )}
        {tab === "schedules" && !schedules.loading && !schedules.error && (
          <>
            <ScheduleForm employees={employees.data?.results ?? []} canManage={Boolean(user?.permissions.includes("attendance.manage"))} onCreated={() => schedules.reload()} />
            <DataTable rows={schedules.data?.results ?? []} columns={[
              { key: "employee", label: "Employee", render: (row) => employees.data?.results.find((employee) => employee.id === row.employee)?.full_name ?? `Employee ${row.employee}` },
              { key: "weekday", label: "Weekday", render: (row) => ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][row.weekday] ?? row.weekday },
              { key: "hours", label: "Hours", render: (row) => `${row.start_time}–${row.end_time}` },
              { key: "timezone", label: "Timezone", render: (row) => row.timezone },
              { key: "arrangement", label: "Arrangement", render: (row) => row.work_arrangement },
              { key: "effective", label: "Effective", render: (row) => `${row.effective_from} – ${row.effective_to ?? "ongoing"}` },
            ]} emptyTitle="No schedule records available" />
          </>
        )}
      </Panel>
    </>
  );
}

function ScheduleForm({ employees, canManage, onCreated }: { employees: Employee[]; canManage: boolean; onCreated: () => void }) {
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setError("");
    setSuccess("");
    try {
      await api("/work-schedules/", { method: "POST", body: JSON.stringify({
        employee: Number(values.get("employee")), weekday: Number(values.get("weekday")),
        start_time: values.get("start_time"), end_time: values.get("end_time"),
        timezone: String(values.get("timezone")).trim(), work_arrangement: values.get("work_arrangement"),
        effective_from: values.get("effective_from"),
      }) });
      form.reset();
      setSuccess("Work schedule created.");
      onCreated();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Schedule could not be created.");
    }
  }
  if (!canManage) return null;
  return (
    <details className="border-b border-bn2-border">
      <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">Add work schedule</summary>
      <form className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4" onSubmit={submit}>
        {error && <p className="sm:col-span-2 lg:col-span-4"><Feedback tone="error">{error}</Feedback></p>}
        {success && <p className="sm:col-span-2 lg:col-span-4"><Feedback>{success}</Feedback></p>}
        <Field label="Employee"><select required name="employee" className={inputClass}><option value="">Select employee</option>{employees.map((employee) => <option key={employee.id} value={employee.id}>{employee.full_name}</option>)}</select></Field>
        <Field label="Weekday"><select name="weekday" className={inputClass}>{["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"].map((day, index) => <option key={day} value={index}>{day}</option>)}</select></Field>
        <Field label="Start time"><input required type="time" name="start_time" className={inputClass} /></Field>
        <Field label="End time"><input required type="time" name="end_time" className={inputClass} /></Field>
        <Field label="IANA timezone"><input required name="timezone" placeholder="Africa/Abidjan" className={inputClass} /></Field>
        <Field label="Work arrangement"><select name="work_arrangement" className={inputClass}><option value="office">Office</option><option value="remote">Remote</option><option value="hybrid">Hybrid</option></select></Field>
        <Field label="Effective from"><input required type="date" name="effective_from" className={inputClass} /></Field>
        <div className="flex items-end"><Button type="submit">Save schedule</Button></div>
      </form>
    </details>
  );
}

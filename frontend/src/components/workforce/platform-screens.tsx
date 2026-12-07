"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, formatDate, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import { useApiData } from "@/lib/use-api-data";
import { ProfileAvatar } from "@/components/profile-avatar";
import type { AttendanceRecord, DashboardData, LeaveRequest, NotificationRecord } from "@/lib/types";

type AuditEvent = { id: number; actor_name: string; action: string; entity_type: string; entity_id: string; summary: string; metadata: Record<string, unknown>; created_at: string };
type Decision = { id: number; decision_maker_name: string; decision: string; reason: string; decided_at: string };
type Approval = { id: number; request_type: string; requester: number; requester_name: string; subject_type: string; subject_id: string; status: string; context: Record<string, unknown>; submitted_at: string; decisions: Decision[] };
type Opening = { id: number; status: string };

function notificationRoute(link: string) {
  const first = link.split("?")[0].split("/").filter(Boolean)[0];
  const routes: Record<string, string> = {
    approvals: "/approvals",
    "attendance-corrections": "/attendance",
    attendance: "/attendance",
    offboarding: "/offboarding",
    assets: "/assets",
    "leave-requests": "/leave",
    leave: "/leave",
    tasks: "/tasks",
    employees: "/employees",
    documents: "/documents",
  };
  return first ? routes[first] ?? null : null;
}

export function NotificationsScreen() {
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const notifications = useApiList<NotificationRecord>("/notifications/?page=1");
  async function markRead(path: string) {
    setError(""); setFeedback("");
    try { await api(path, { method: "POST" }); setFeedback("Notification state updated."); notifications.reload(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "Notification could not be updated."); }
  }
  return (
    <>
      <PageHeader title="Notifications" description="Your personal notification history and read state." actions={<Button variant="secondary" onClick={() => void markRead("/notifications/mark-all-read/")}>Mark all read</Button>} />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        {notifications.loading ? <LoadingState /> : notifications.error ? <ErrorState message={notifications.error} onRetry={notifications.reload} /> : (
          <DataTable rows={notifications.data?.results ?? []} columns={[
            { key: "title", label: "Notification", render: (row) => <span className="font-semibold">{row.title}</span> },
            { key: "message", label: "Message", render: (row) => row.message },
            { key: "created", label: "Date", render: (row) => formatDate(row.created_at) },
            { key: "state", label: "State", render: (row) => <StatusPill value={row.is_read ? "read" : "unread"} /> },
          ]} actions={(row) => <div className="flex items-center gap-2">
            {!row.is_read && <Button className="px-3" variant="secondary" onClick={() => void markRead(`/notifications/${row.id}/mark-read/`)}>Mark read</Button>}
            {notificationRoute(row.link) && <Link className="text-xs font-semibold text-bn2-blue underline" href={notificationRoute(row.link) ?? "/notifications"}>Open</Link>}
          </div>} emptyTitle="No notifications" />
        )}
      </Panel>
    </>
  );
}

export function ApprovalsScreen() {
  const { user } = useAuth();
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const [reason, setReason] = useState("");
  const approvals = useApiList<Approval>("/approvals/?page=1");
  const canDecide = Boolean(user?.permissions.includes("approvals.decide"));

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setError(""); setFeedback("");
    let context: Record<string, unknown>;
    try {
      const parsed: unknown = JSON.parse(String(values.get("context") || "{}"));
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        setError("Context must be a JSON object.");
        return;
      }
      context = parsed as Record<string, unknown>;
    }
    catch { setError("Context must be valid JSON."); return; }
    try {
      await api("/approvals/", { method: "POST", body: JSON.stringify({
        request_type: String(values.get("request_type")).trim(),
        subject_type: String(values.get("subject_type")).trim(),
        subject_id: String(values.get("subject_id")).trim(),
        context,
      }) });
      form.reset(); setFeedback("Approval request submitted."); approvals.reload();
    } catch (reasonValue) { setError(reasonValue instanceof Error ? reasonValue.message : "Approval request failed."); }
  }

  async function decide(id: number, decision: "approved" | "rejected") {
    setError(""); setFeedback("");
    try {
      await api(`/approvals/${id}/decide/`, { method: "POST", body: JSON.stringify({ decision, reason }) });
      setFeedback("Approval decision recorded."); approvals.reload();
    } catch (reasonValue) { setError(reasonValue instanceof Error ? reasonValue.message : "The approval decision failed."); }
  }

  return (
    <>
      <PageHeader title="Approvals" description="Submit approval requests and review pending requests within your authorised role scope." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        <details className="border-b border-bn2-border">
          <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">Submit an approval request</summary>
          <form onSubmit={submit} className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4">
            <Field label="Request type"><input required name="request_type" maxLength={60} className={inputClass} /></Field>
            <Field label="Subject type"><input required name="subject_type" maxLength={60} className={inputClass} /></Field>
            <Field label="Subject ID"><input required name="subject_id" maxLength={80} className={inputClass} /></Field>
            <Field label="Context (JSON)"><textarea name="context" rows={3} defaultValue="{}" className={inputClass} /></Field>
            <div className="flex items-end"><Button type="submit">Submit request</Button></div>
          </form>
        </details>
        <div className="border-b border-bn2-border p-4">
          <Field label="Decision reason (required when rejecting)"><input className={inputClass} value={reason} onChange={(event) => setReason(event.target.value)} /></Field>
        </div>
        {approvals.loading ? <LoadingState /> : approvals.error ? <ErrorState message={approvals.error} onRetry={approvals.reload} /> : (
          <DataTable rows={approvals.data?.results ?? []} columns={[
            { key: "type", label: "Request", render: (row) => <span className="font-semibold">{row.request_type}</span> },
            { key: "requester", label: "Requester", render: (row) => row.requester_name },
            { key: "subject", label: "Subject", render: (row) => `${row.subject_type} · ${row.subject_id}` },
            { key: "submitted", label: "Submitted", render: (row) => formatDate(row.submitted_at) },
            { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
            { key: "history", label: "Decision history", render: (row) => row.decisions.length ? <ul className="space-y-1">{row.decisions.map((decision) => <li key={decision.id} className="text-xs">{decision.decision_maker_name}: {decision.decision}{decision.reason ? ` · ${decision.reason}` : ""} · {formatDate(decision.decided_at)}</li>)}</ul> : "No decisions" },
          ]} actions={(row) => canDecide && row.requester !== user?.id && row.status === "pending" ? <div className="flex gap-2">
            <Button className="px-3" onClick={() => void decide(row.id, "approved")}>Approve</Button>
            <Button className="px-3" variant="danger" onClick={() => void decide(row.id, "rejected")}>Reject</Button>
          </div> : null} emptyTitle="No approval requests" />
        )}
      </Panel>
    </>
  );
}

export function AuditScreen() {
  const [query, setQuery] = useState("");
  const events = useApiList<AuditEvent>("/audit/?page=1");
  const filtered = (events.data?.results ?? []).filter((row) =>
    `${row.action} ${row.entity_type} ${row.summary} ${row.actor_name}`.toLowerCase().includes(query.toLowerCase()),
  );
  return (
    <>
      <PageHeader title="Audit logs" description="Read-only audit entries visible under your current permissions." />
      <Panel>
        <div className="border-b border-bn2-border p-4"><Field label="Filter visible audit events"><input value={query} onChange={(event) => setQuery(event.target.value)} className={inputClass} placeholder="Actor, event, record type or summary" /></Field></div>
        {events.loading ? <LoadingState /> : events.error ? <ErrorState message={events.error} onRetry={events.reload} /> : (
          <DataTable rows={filtered} columns={[
            { key: "date", label: "Timestamp", render: (row) => formatDate(row.created_at) },
            { key: "actor", label: "Actor", render: (row) => row.actor_name },
            { key: "action", label: "Event", render: (row) => <span className="font-semibold">{row.action}</span> },
            { key: "entity", label: "Record", render: (row) => `${row.entity_type} · ${row.entity_id}` },
            { key: "summary", label: "Summary", render: (row) => row.summary },
          ]} emptyTitle={query ? "No events match this filter" : "No audit events available"} />
        )}
      </Panel>
    </>
  );
}

export function AnalyticsScreen() {
  const dashboard = useApiData<DashboardData>("/dashboard");
  const openings = useApiList<Opening>("/recruitment/job-openings/?page=1");
  const attendance = useApiList<AttendanceRecord>("/attendance/?page=1");
  const leave = useApiList<LeaveRequest>("/leave/?page=1");
  const data = dashboard.data;
  return (
    <>
      <PageHeader title="Analytics" description="Scope-aware summaries derived from the Workforce API. Totals are limited to the data returned by your account permissions." />
      {dashboard.loading ? <LoadingState label="Loading analytics..." /> : dashboard.error || !data ? <ErrorState message={dashboard.error ?? "Analytics data is unavailable."} onRetry={dashboard.reload} /> : (
        <div className="grid gap-5 lg:grid-cols-2">
          <Panel title="Workforce">
            <dl className="grid grid-cols-2 gap-3 p-5">
              <Metric label="Employees in scope" value={data.employee_count} />
              <Metric label="Departments in scope" value={data.departments} />
              <Metric label="Open roles" value={openings.error ? "Unavailable" : data.open_roles} />
              <Metric label="Attendance records visible" value={attendance.error ? "Unavailable" : attendance.data?.count ?? 0} />
            </dl>
          </Panel>
          <Panel title="Recruitment" description="Backend opening totals and visible opening status distribution.">
            <dl className="grid grid-cols-2 gap-3 p-5">
              <Metric label="Open roles" value={openings.error ? "Unavailable" : data.open_roles} />
              <Metric label="Openings in current result page" value={openings.error ? "Unavailable" : openings.data?.results.filter((row) => row.status === "open").length ?? 0} />
            </dl>
            {openings.error && <p className="px-5 pb-5 text-xs text-bn2-muted">Recruitment data is unavailable for this account&apos;s current scope.</p>}
          </Panel>
          <Panel title="Attendance">
            {attendance.error ? <p className="p-5 text-sm text-bn2-muted">Attendance analytics are unavailable in this account scope.</p> : (
              <dl className="grid grid-cols-2 gap-3 p-5">
                <Metric label="Records in current result page" value={attendance.data?.results.length ?? 0} />
                <Metric label="Total visible records" value={attendance.data?.count ?? 0} />
              </dl>
            )}
          </Panel>
          <Panel title="Leave">
            {leave.error ? <p className="p-5 text-sm text-bn2-muted">Leave analytics are unavailable in this account scope.</p> : (
              <dl className="grid grid-cols-2 gap-3 p-5">
                <Metric label="Requests in current result page" value={leave.data?.results.length ?? 0} />
                <Metric label="Pending in current result page" value={leave.data?.results.filter((row) => row.status === "pending").length ?? 0} />
              </dl>
            )}
          </Panel>
          <Panel title="Department distribution" className="lg:col-span-2">
            <DataTable rows={data.department_distribution.map((row, id) => ({ id, ...row }))} columns={[
              { key: "name", label: "Department", render: (row) => row.department || "Unassigned" },
              { key: "count", label: "Employees", render: (row) => row.count },
            ]} emptyTitle="No department data available" />
          </Panel>
        </div>
      )}
    </>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return <div className="rounded-lg bg-slate-50 p-4"><dt className="text-xs text-bn2-muted">{label}</dt><dd className="mt-2 text-xl font-semibold text-bn2-navy">{value}</dd></div>;
}

export function SettingsScreen() {
  const { user, refresh } = useAuth();
  const currentUser = useApiData<typeof user>("/auth/me");
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const [avatarPreview, setAvatarPreview] = useState<string | null>(null);

  async function saveProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    setError(""); setFeedback("");
    try {
      await api("/auth/me", { method: "PATCH", body: JSON.stringify({
        first_name: String(values.get("first_name")).trim(),
        last_name: String(values.get("last_name")).trim(),
        job_title: String(values.get("job_title")).trim(),
      }) });
      setFeedback("Profile settings saved.");
      await refresh();
      currentUser.reload();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Profile settings could not be saved."); }
  }

  async function savePreferences(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    setError(""); setFeedback("");
    try {
      await api("/auth/preferences", { method: "PATCH", body: JSON.stringify({
        language: String(values.get("language")),
        timezone: String(values.get("timezone")).trim(),
        in_app_notifications: values.get("in_app_notifications") === "on",
        email_notifications: values.get("email_notifications") === "on",
        weekly_digest: values.get("weekly_digest") === "on",
      }) });
      setFeedback("Preferences saved.");
      currentUser.reload();
      await refresh();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Preferences could not be saved."); }
  }

  async function saveAvatar(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const image = values.get("avatar");
    const imageUrl = String(values.get("avatar_url") ?? "").trim();
    if (image instanceof File && image.size > 0 && imageUrl) {
      setError("Choose either an image file or an image URL, not both.");
      return;
    }
    if (!(image instanceof File && image.size > 0) && !imageUrl) {
      setError("Choose an image file or provide an image URL.");
      return;
    }
    setError(""); setFeedback("");
    try {
      const body = image instanceof File && image.size > 0
        ? (() => { const data = new FormData(); data.set("avatar", image); return data; })()
        : JSON.stringify({ avatar_url: imageUrl });
      await api("/auth/avatar", { method: "POST", body });
      await refresh();
      form.reset();
      setFeedback("Profile image saved.");
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Profile image could not be saved."); }
  }

  async function removeAvatar() {
    if (!window.confirm("Remove your profile image?")) return;
    setError(""); setFeedback("");
    try {
      await api("/auth/avatar", { method: "DELETE" });
      await refresh();
      setAvatarPreview(null);
      setFeedback("Profile image removed.");
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Profile image could not be removed."); }
  }

  async function changePassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const nextPassword = String(values.get("new_password"));
    if (nextPassword !== String(values.get("confirm_password"))) { setError("New password and confirmation do not match."); return; }
    setError(""); setFeedback("");
    try {
      const result = await api<{ message: string }>("/auth/password/change", { method: "POST", body: JSON.stringify({
        current_password: String(values.get("current_password")), new_password: nextPassword,
      }) });
      form.reset();
      setFeedback(result.message);
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Password could not be changed."); }
  }

  const profile = currentUser.data ?? user;
  return (
    <>
      <PageHeader title="Personal settings" description="Manage your profile, preferences and password." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <div className="grid gap-5 xl:grid-cols-2">
        <Panel title="Profile">
          <form onSubmit={saveProfile} className="space-y-4 p-5">
            <Field label="First name"><input required name="first_name" defaultValue={profile?.first_name ?? ""} maxLength={150} className={inputClass} /></Field>
            <Field label="Last name"><input required name="last_name" defaultValue={profile?.last_name ?? ""} maxLength={150} className={inputClass} /></Field>
            <Field label="Job title"><input name="job_title" defaultValue={profile?.job_title ?? ""} maxLength={120} className={inputClass} /></Field>
            <Button type="submit">Save profile</Button>
          </form>
        </Panel>
        <Panel title="Profile image" description="Upload a JPEG, PNG or WebP image up to 5 MB, or provide an image URL.">
          <div className="flex items-center gap-4 px-5 pt-5">
            <ProfileAvatar imageUrl={avatarPreview ?? user?.profile_image_url} name={`${user?.first_name ?? ""} ${user?.last_name ?? ""}`} size={64} />
            <p className="text-sm text-bn2-muted">Your image is shown in your profile and employee views.</p>
          </div>
          <form onSubmit={saveAvatar} className="space-y-4 p-5">
            <Field label="Image file">
              <input
                name="avatar"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={(event) => {
                  const file = event.target.files?.[0];
                  setAvatarPreview((previous) => {
                    if (previous?.startsWith("blob:")) URL.revokeObjectURL(previous);
                    return file ? URL.createObjectURL(file) : null;
                  });
                }}
                className={`${inputClass} file:mr-3 file:rounded-md file:border-0 file:bg-slate-100 file:px-3 file:py-1.5`}
              />
            </Field>
            <Field label="Image URL">
              <input
                name="avatar_url"
                type="url"
                maxLength={500}
                placeholder="https://example.com/avatar.png"
                onChange={(event) => setAvatarPreview(event.target.value.trim() || null)}
                className={inputClass}
              />
            </Field>
            <div className="flex flex-wrap gap-2">
              <Button type="submit">Save image</Button>
              {user?.profile_image_url && <Button type="button" variant="secondary" onClick={() => void removeAvatar()}>Remove image</Button>}
            </div>
          </form>
        </Panel>
        <Panel title="Preferences">
          <form onSubmit={savePreferences} className="space-y-4 p-5">
            <Field label="Language"><select name="language" defaultValue={profile?.preferences?.language ?? "en"} className={inputClass}><option value="en">English</option><option value="fr">Français</option><option value="ar">العربية</option><option value="es">Español</option><option value="pt">Português</option><option value="de">Deutsch</option><option value="zh-CN">简体中文</option><option value="ha">Hausa</option></select></Field>
            <Field label="Time-zone (IANA)"><input name="timezone" defaultValue={profile?.preferences?.timezone ?? "UTC"} placeholder="Africa/Abidjan" className={inputClass} /></Field>
            {[
              ["in_app_notifications", "In-app notifications", profile?.preferences?.in_app_notifications ?? true],
              ["email_notifications", "Email notifications", profile?.preferences?.email_notifications ?? false],
              ["weekly_digest", "Weekly digest", profile?.preferences?.weekly_digest ?? false],
            ].map(([name, label, checked]) => <label key={String(name)} className="flex items-center gap-3 text-sm text-slate-700"><input name={String(name)} type="checkbox" defaultChecked={Boolean(checked)} className="h-4 w-4 accent-bn2-blue" />{label}</label>)}
            <Button type="submit">Save preferences</Button>
          </form>
        </Panel>
        <Panel title="Password" description="The backend applies its configured password validators and keeps this session active.">
          <form onSubmit={changePassword} className="space-y-4 p-5">
            <Field label="Current password"><input required name="current_password" type="password" autoComplete="current-password" className={inputClass} /></Field>
            <Field label="New password"><input required name="new_password" type="password" autoComplete="new-password" className={inputClass} /></Field>
            <Field label="Confirm new password"><input required name="confirm_password" type="password" autoComplete="new-password" className={inputClass} /></Field>
            <Button type="submit">Change password</Button>
          </form>
        </Panel>
      </div>
    </>
  );
}

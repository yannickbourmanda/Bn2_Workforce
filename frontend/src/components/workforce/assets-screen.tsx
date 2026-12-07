"use client";

import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import type { Employee } from "@/lib/types";

type Assignment = { id: number; asset: number; asset_name: string; employee: number; employee_name: string; assigned_at: string; returned_at: string | null; condition_out: string; condition_in: string | null; notes: string };
type Asset = { id: number; name: string; category: string; serial_number: string; status: string; condition: string; purchase_date: string | null; notes: string; current_holder: string | null; assignments: Assignment[]; created_at: string };

export function AssetsScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const params = new URLSearchParams({ page: "1" });
  if (query.trim()) params.set("q", query.trim());
  if (status) params.set("status", status);
  const assets = useApiList<Asset>(`/assets/?${params.toString()}`);
  const employees = useApiList<Employee>("/employees/?page=1");
  const canManage = Boolean(user?.permissions.includes("assets.manage"));

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setError(""); setFeedback("");
    try {
      await api("/assets/", { method: "POST", body: JSON.stringify({
        name: String(values.get("name")).trim(), category: String(values.get("category")).trim(),
        serial_number: String(values.get("serial_number")).trim(), condition: values.get("condition"),
        purchase_date: values.get("purchase_date") || null, notes: String(values.get("notes")).trim(),
      }) });
      form.reset();
      setFeedback("Asset record created.");
      assets.reload();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Asset could not be created."); }
  }

  async function mutate(path: string, body: Record<string, unknown> = {}) {
    setError(""); setFeedback("");
    try {
      await api(path, { method: "POST", body: JSON.stringify(body) });
      setFeedback("Asset record updated.");
      assets.reload();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Asset action failed."); }
  }

  return (
    <>
      <PageHeader title="Assets" description="Asset inventory, assignments, returns and assignment history." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        {canManage && <details className="border-b border-bn2-border">
          <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">Register asset</summary>
          <form onSubmit={submit} className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-3">
            <Field label="Asset name"><input required name="name" maxLength={140} className={inputClass} /></Field>
            <Field label="Category"><input required name="category" maxLength={60} className={inputClass} /></Field>
            <Field label="Serial number"><input required name="serial_number" maxLength={80} className={inputClass} /></Field>
            <Field label="Condition"><select name="condition" className={inputClass}><option value="good">Good</option><option value="new">New</option><option value="fair">Fair</option><option value="poor">Poor</option></select></Field>
            <Field label="Purchase date"><input name="purchase_date" type="date" className={inputClass} /></Field>
            <Field label="Notes"><input name="notes" className={inputClass} /></Field>
            <div className="flex items-end"><Button type="submit">Register asset</Button></div>
          </form>
        </details>}
        <div className="grid gap-3 border-b border-bn2-border p-4 sm:grid-cols-2">
          <Field label="Search asset"><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Name or serial number" className={inputClass} /></Field>
          <Field label="Status"><select value={status} onChange={(event) => setStatus(event.target.value)} className={inputClass}><option value="">All statuses</option>{["available", "assigned", "maintenance", "retired"].map((item) => <option key={item} value={item}>{item}</option>)}</select></Field>
        </div>
        {assets.loading ? <LoadingState /> : assets.error ? <ErrorState message={assets.error} onRetry={assets.reload} /> : (
          <DataTable rows={assets.data?.results ?? []} columns={[
            { key: "name", label: "Asset", render: (row) => <span className="font-semibold">{row.name}</span> },
            { key: "serial", label: "Serial", render: (row) => row.serial_number },
            { key: "category", label: "Category", render: (row) => row.category },
            { key: "holder", label: "Current holder", render: (row) => row.current_holder ?? "—" },
            { key: "condition", label: "Condition", render: (row) => row.condition },
            { key: "status", label: "Status", render: (row) => <StatusPill value={row.status} /> },
          ]} actions={canManage ? (row) => <div className="min-w-[220px] space-y-2">
            {row.status === "available" && <form onSubmit={(event) => {
              event.preventDefault();
              const values = new FormData(event.currentTarget);
              void mutate(`/assets/${row.id}/assign/`, {
                employee: Number(values.get("employee")), condition_out: values.get("condition_out"),
                notes: String(values.get("notes")).trim(),
              });
            }} className="flex flex-col gap-2">
              <label className="sr-only" htmlFor={`asset-assign-${row.id}`}>Assign employee for {row.name}</label>
              <select id={`asset-assign-${row.id}`} name="employee" required className={inputClass}><option value="">Assign employee…</option>{(employees.data?.results ?? []).map((employee) => <option key={employee.id} value={employee.id}>{employee.full_name}</option>)}</select>
              <div className="flex gap-2"><select name="condition_out" aria-label="Condition when assigned" className={inputClass}><option value="good">Good</option><option value="new">New</option><option value="fair">Fair</option><option value="poor">Poor</option></select><Button type="submit" className="px-3">Assign</Button></div>
            </form>}
            {row.status === "assigned" && <form onSubmit={(event) => {
              event.preventDefault();
              const values = new FormData(event.currentTarget);
              const condition = String(values.get("condition_in"));
              if (!condition) { setError("Choose the returned asset condition."); return; }
              void mutate(`/assets/${row.id}/return/`, { condition_in: condition, notes: String(values.get("notes")).trim() });
            }} className="flex flex-col gap-2">
              <label className="sr-only" htmlFor={`asset-return-${row.id}`}>Returned condition for {row.name}</label>
              <select id={`asset-return-${row.id}`} name="condition_in" required className={inputClass}><option value="">Return condition…</option>{["new", "good", "fair", "poor"].map((value) => <option key={value} value={value}>{value}</option>)}</select>
              <Button type="submit" variant="secondary">Record return</Button>
            </form>}
            {["available", "maintenance"].includes(row.status) && <select aria-label={`Update status for ${row.name}`} className={inputClass} defaultValue="" onChange={(event) => { if (event.target.value) void mutate(`/assets/${row.id}/transition/`, { status: event.target.value }); }}>
              <option value="">Change status…</option>{(row.status === "available" ? ["maintenance", "retired"] : ["available", "retired"]).map((value) => <option key={value} value={value}>{value}</option>)}
            </select>}
            {row.assignments.length > 0 && <details><summary className="cursor-pointer text-xs font-semibold text-bn2-blue">History ({row.assignments.length})</summary><ul className="mt-2 space-y-1 text-xs">{row.assignments.map((entry) => <li key={entry.id}>{entry.employee_name} · {dateFormat(entry.assigned_at, true)}{entry.returned_at ? ` – ${dateFormat(entry.returned_at, true)}` : " – active"}</li>)}</ul></details>}
          </div> : (row) => row.assignments.length > 0 ? <details><summary className="cursor-pointer text-xs font-semibold text-bn2-blue">History ({row.assignments.length})</summary><ul className="mt-2 space-y-1 text-xs">{row.assignments.map((entry) => <li key={entry.id}>{entry.employee_name} · {dateFormat(entry.assigned_at, true)}</li>)}</ul></details> : null} emptyTitle="No assets available" />
        )}
      </Panel>
    </>
  );
}

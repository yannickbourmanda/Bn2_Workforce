"use client";

import { useState, type FormEvent } from "react";
import { useAuth } from "@/components/auth-provider";
import { Button, DataTable, ErrorState, Field, Feedback, LoadingState, PageHeader, Panel, StatusPill, useDateFormatter, inputClass } from "@/components/workforce/ui";
import { api, apiFile } from "@/lib/api";
import { useApiList } from "@/lib/use-api-list";
import type { Employee } from "@/lib/types";

type Version = { id: number; document: number; version: number; file: null; original_name: string; mime_type: string; size: number; uploaded_by: number | null; uploaded_by_name: string | null; notes: string; created_at: string };
type DocumentRecord = { id: number; title: string; category: string; classification: string; employee: number | null; employee_name: string | null; owner: number | null; owner_name: string | null; current_version: number; versions: Version[]; created_at: string; updated_at: string };

const acceptedExtensions = [".pdf", ".png", ".jpg", ".jpeg", ".txt"];

export function DocumentsScreen() {
  const dateFormat = useDateFormatter();
  const { user } = useAuth();
  const [query, setQuery] = useState("");
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const documents = useApiList<DocumentRecord>("/documents/?page=1");
  const employees = useApiList<Employee>("/employees/?page=1");
  const canManage = Boolean(user?.permissions.includes("documents.manage"));
  const visible = (documents.data?.results ?? []).filter((document) =>
    `${document.title} ${document.category} ${document.employee_name ?? ""}`.toLowerCase().includes(query.toLowerCase()),
  );

  async function createMetadata(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    setError(""); setFeedback("");
    try {
      await api("/documents/", { method: "POST", body: JSON.stringify({
        title: String(values.get("title")).trim(), category: String(values.get("category")).trim(),
        classification: String(values.get("classification")),
        employee: values.get("employee") ? Number(values.get("employee")) : null,
      }) });
      form.reset();
      setFeedback("Document metadata created. Upload a version to make the file available.");
      documents.reload();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "Document metadata could not be created."); }
  }

  async function uploadVersion(event: FormEvent<HTMLFormElement>, documentId: number) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const file = values.get("file");
    if (!(file instanceof File) || !file.name) {
      setError("Choose a file to upload.");
      return;
    }
    const extension = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!acceptedExtensions.includes(extension)) {
      setError("Only PDF, PNG, JPEG and plain-text files are accepted.");
      return;
    }
    if (file.size < 1 || file.size > 5 * 1024 * 1024) {
      setError("File size must be between 1 byte and 5 MB.");
      return;
    }
    setError(""); setFeedback("");
    try {
      const body = new FormData();
      body.set("file", file);
      body.set("notes", String(values.get("notes") ?? ""));
      await api(`/documents/${documentId}/upload-version/`, { method: "POST", body });
      form.reset();
      setFeedback("Document version uploaded.");
      documents.reload();
    } catch (reason) { setError(reason instanceof Error ? reason.message : "The file upload failed."); }
  }

  async function download(documentId: number, version?: number) {
    setError(""); setFeedback("");
    try {
      const suffix = version ? `?version=${version}` : "";
      const result = await apiFile(`/documents/${documentId}/download/${suffix}`);
      const url = URL.createObjectURL(result.blob);
      const anchor = window.document.createElement("a");
      anchor.href = url;
      anchor.download = result.filename;
      anchor.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
      setFeedback("Download started.");
    } catch (reason) { setError(reason instanceof Error ? reason.message : "The document could not be downloaded."); }
  }

  return (
    <>
      <PageHeader title="Documents" description="Restricted document metadata, version history and permission-checked downloads. Files are never exposed through public storage URLs." />
      {feedback && <div className="mb-4"><Feedback>{feedback}</Feedback></div>}
      {error && <div className="mb-4"><Feedback tone="error">{error}</Feedback></div>}
      <Panel>
        {canManage && <details className="border-b border-bn2-border">
          <summary className="cursor-pointer px-5 py-4 text-sm font-semibold text-bn2-blue focus-visible:outline-2">Add document metadata</summary>
          <form onSubmit={createMetadata} className="grid gap-3 bg-slate-50 p-5 sm:grid-cols-2 lg:grid-cols-4">
            <Field label="Title"><input required name="title" maxLength={180} className={inputClass} /></Field>
            <Field label="Category"><input required name="category" maxLength={60} defaultValue="general" className={inputClass} /></Field>
            <Field label="Classification"><select name="classification" className={inputClass}><option value="internal">Internal</option><option value="confidential">Confidential</option><option value="highly_confidential">Highly confidential</option></select></Field>
            <Field label="Associated employee"><select name="employee" className={inputClass}><option value="">No employee association</option>{(employees.data?.results ?? []).map((employee) => <option key={employee.id} value={employee.id}>{employee.full_name}</option>)}</select></Field>
            <div className="flex items-end"><Button type="submit">Create metadata</Button></div>
          </form>
        </details>}
        <div className="border-b border-bn2-border p-4">
          <Field label="Search visible documents"><input value={query} onChange={(event) => setQuery(event.target.value)} className={inputClass} placeholder="Title, category or employee" /></Field>
        </div>
        {documents.loading ? <LoadingState /> : documents.error ? <ErrorState message={documents.error} onRetry={documents.reload} /> : (
          <DataTable rows={visible} columns={[
            { key: "title", label: "Document", render: (row) => <span className="font-semibold">{row.title}</span> },
            { key: "category", label: "Category", render: (row) => row.category },
            { key: "classification", label: "Classification", render: (row) => <StatusPill value={row.classification} /> },
            { key: "employee", label: "Employee", render: (row) => row.employee_name ?? "—" },
            { key: "version", label: "Version", render: (row) => `v${row.current_version} · ${row.versions.length} stored` },
            { key: "updated", label: "Updated", render: (row) => dateFormat(row.updated_at) },
          ]} actions={(row) => <div className="min-w-[220px] space-y-2">
            {row.versions.length > 0 && <Button variant="secondary" className="px-3" onClick={() => void download(row.id)}>Download current</Button>}
            {row.versions.length > 1 && <details><summary className="cursor-pointer text-xs font-semibold text-bn2-blue">Version history</summary><ul className="mt-2 space-y-1 text-xs">{row.versions.map((version) => <li key={version.id} className="flex justify-between gap-2"><span>v{version.version} · {version.original_name} · {dateFormat(version.created_at, true)}</span><button type="button" className="font-semibold text-bn2-blue underline" onClick={() => void download(row.id, version.version)}>Download</button></li>)}</ul></details>}
            {canManage && <form onSubmit={(event) => void uploadVersion(event, row.id)} className="space-y-2 border-t border-slate-100 pt-2">
              <label className="block text-xs font-medium text-slate-600" htmlFor={`upload-${row.id}`}>Upload next version</label>
              <input id={`upload-${row.id}`} name="file" type="file" required accept=".pdf,.png,.jpg,.jpeg,.txt" className="block w-full text-xs file:mr-2 file:rounded-md file:border-0 file:bg-slate-100 file:px-2 file:py-1" />
              <label className="sr-only" htmlFor={`notes-${row.id}`}>Version notes</label>
              <input id={`notes-${row.id}`} name="notes" maxLength={500} placeholder="Version notes (optional)" className={inputClass} />
              <Button type="submit" variant="secondary" className="px-3">Upload version</Button>
              <p className="text-[11px] text-bn2-muted">PDF, PNG, JPEG or TXT · 5 MB maximum</p>
            </form>}
          </div>} emptyTitle="No documents available" />
        )}
      </Panel>
    </>
  );
}

export const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api/v1"
).replace(/\/+$/, "");

export type ApiPage<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

export class ApiError extends Error {
  status: number;
  payload: unknown;

  constructor(message: string, status: number, payload: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.payload = payload;
  }
}

function messageFromPayload(payload: unknown): string {
  if (typeof payload === "string") return payload;
  if (Array.isArray(payload)) return payload.map(messageFromPayload).join(" ");
  if (payload && typeof payload === "object") {
    const record = payload as Record<string, unknown>;
    const direct = record.detail ?? record.message ?? record.error;
    if (typeof direct === "string") return direct;
    return Object.entries(record)
      .map(([key, value]) => `${key.replaceAll("_", " ")}: ${messageFromPayload(value)}`)
      .join(" ");
  }
  return "The request could not be completed.";
}

function networkMessage(error: unknown): string {
  const reason = error instanceof Error ? ` (${error.message})` : "";
  return `The Workforce API at ${API_URL} is unreachable or blocked by CORS. Confirm Django is running and local CORS/CSRF origins include this frontend${reason}`;
}

async function fetchApi(url: string, options: RequestInit): Promise<Response> {
  try {
    return await fetch(url, options);
  } catch (error) {
    throw new ApiError(networkMessage(error), 0, { reason: error instanceof Error ? error.name : "NetworkError" });
  }
}

async function getCsrfToken(): Promise<string> {
  const response = await fetchApi(`${API_URL}/auth/csrf`, {
    credentials: "include",
    headers: { Accept: "application/json" },
    cache: "no-store",
  });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(messageFromPayload(payload), response.status, payload);
  }
  if (!payload || typeof payload !== "object" || !("csrfToken" in payload)) {
    throw new ApiError("The server did not provide a CSRF token.", response.status, payload);
  }
  return String(payload.csrfToken);
}

async function request(
  path: string,
  options: RequestInit = {},
): Promise<Response> {
  const method = (options.method ?? "GET").toUpperCase();
  const headers = new Headers(options.headers);
  headers.set("Accept", "application/json");
  if (method !== "GET" && method !== "HEAD" && method !== "OPTIONS") {
    headers.set("X-CSRFToken", await getCsrfToken());
  }
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  return fetchApi(`${API_URL}${path}`, {
    ...options,
    method,
    headers,
    credentials: "include",
    cache: "no-store",
  });
}

export async function api<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await request(path, options);
  if (response.status === 204) return undefined as T;
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(messageFromPayload(payload), response.status, payload);
  }
  return payload as T;
}

export async function apiFile(
  path: string,
  options: RequestInit = {},
): Promise<{ blob: Blob; filename: string }> {
  const response = await request(path, options);
  if (!response.ok) {
    const payload: unknown = await response.json().catch(() => null);
    throw new ApiError(messageFromPayload(payload), response.status, payload);
  }
  const disposition = response.headers.get("Content-Disposition") ?? "";
  const filename = disposition.match(/filename="?([^";]+)"?/i)?.[1] ?? "download";
  return { blob: await response.blob(), filename };
}

export function apiPage<T>(payload: ApiPage<T> | T[]): ApiPage<T> {
  if (Array.isArray(payload)) {
    return { count: payload.length, next: null, previous: null, results: payload };
  }
  return payload;
}

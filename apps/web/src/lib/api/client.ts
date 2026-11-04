import "server-only";
import { env } from "@/lib/env";
import type { Result } from "@/lib/result.types";
import type { components, paths } from "./schema";

// Types come from the API's OpenAPI (`npm run gen:api-types`), never by hand.
export type ApiError = components["schemas"]["ErrorDetail"];
type ErrorResponse = components["schemas"]["ErrorResponse"];

type JsonPost<Body> = { post: { requestBody: { content: { "application/json": Body } } } };
type PostPath = { [P in keyof paths]: paths[P] extends JsonPost<unknown> ? P : never }[keyof paths];
type PostBody<P extends PostPath> = paths[P] extends JsonPost<infer Body> ? Body : never;

type JsonGet<Data> = { get: { responses: { 200: { content: { "application/json": Data } } } } };
type GetPath = { [P in keyof paths]: paths[P] extends JsonGet<unknown> ? P : never }[keyof paths];
type GetData<P extends GetPath> = paths[P] extends JsonGet<infer Data> ? Data : never;

type RequestOptions = {
  // The visitor's IP, for the API's rate limits. Only sent server-to-server.
  clientIp?: string;
};

const TIMEOUT_MS = 10_000;
const NETWORK_ERROR: ApiError = { code: "NETWORK_ERROR" };
const UNEXPECTED_ERROR: ApiError = { code: "UNEXPECTED_ERROR" };

function isErrorResponse(data: unknown): data is ErrorResponse {
  if (typeof data !== "object" || data === null || !("error" in data)) return false;
  const { error } = data;
  return typeof error === "object" && error !== null && "code" in error && typeof error.code === "string";
}

// The single HTTP client to apps/api. Never throws for HTTP or network
// failures: callers get a Result with a stable error code (rules, 15).
async function send(path: string, init: RequestInit): Promise<Result<unknown, ApiError>> {
  let response: Response;
  try {
    response = await fetch(new URL(path, env.NEXT_PUBLIC_API_URL), {
      ...init,
      cache: "no-store",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    return { ok: false, error: NETWORK_ERROR };
  }

  // Some endpoints answer with an empty body (e.g. 202 from the waitlist).
  const data: unknown = await response.json().catch(() => null);
  if (response.ok) return { ok: true, value: data };
  return { ok: false, error: isErrorResponse(data) ? data.error : UNEXPECTED_ERROR };
}

// Server-to-server calls from the web itself (the waitlist).
export async function apiPost<P extends PostPath>(
  path: P,
  body: PostBody<P>,
  options: RequestOptions = {},
): Promise<Result<unknown, ApiError>> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "X-Internal-Secret": env.INTERNAL_API_SECRET,
  };
  if (options.clientIp) headers["X-Client-IP"] = options.clientIp;
  return send(path, { method: "POST", headers, body: JSON.stringify(body) });
}

// Dashboard reads, on behalf of the signed-in owner: `token` is their Clerk
// session token, which the API verifies (src/lib/auth/session.ts).
export async function apiGet<P extends GetPath>(
  path: P,
  token: string,
): Promise<Result<GetData<P>, ApiError>> {
  const result = await send(path, { method: "GET", headers: { Authorization: `Bearer ${token}` } });
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<GetData<P>, ApiError>;
}

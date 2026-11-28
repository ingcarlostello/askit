import "server-only";
import { env } from "@/lib/env";
import type { Result } from "@/lib/result.types";
import { errorFrom, NETWORK_ERROR, type ApiError } from "./errors";
import type { paths } from "./schema";

// Types come from the API's OpenAPI (`npm run gen:api-types`), never by hand.
export type { ApiError };

type JsonPost<Body> = { post: { requestBody: { content: { "application/json": Body } } } };
type PostPath = { [P in keyof paths]: paths[P] extends JsonPost<unknown> ? P : never }[keyof paths];
type PostBody<P extends PostPath> = paths[P] extends JsonPost<infer Body> ? Body : never;
type JsonContent<Data> = { content: { "application/json": Data } };
type PostData<P extends PostPath> = paths[P] extends { post: { responses: { 200: JsonContent<infer Data> } } }
  ? Data
  : paths[P] extends { post: { responses: { 201: JsonContent<infer Data> } } }
    ? Data
    : never;

// The values of a POST path's {placeholders}, `never` for one without them.
type PostParams<P extends PostPath> = paths[P] extends {
  post: { parameters: { path: infer Params extends object } };
}
  ? Params
  : never;

type JsonPut<Body> = { put: { requestBody: { content: { "application/json": Body } } } };
type PutPath = { [P in keyof paths]: paths[P] extends JsonPut<unknown> ? P : never }[keyof paths];
type PutBody<P extends PutPath> = paths[P] extends JsonPut<infer Body> ? Body : never;
type PutData<P extends PutPath> = paths[P] extends { put: { responses: { 200: JsonContent<infer Data> } } }
  ? Data
  : never;
// A PUT of one file, as a form sends it, on a path without {placeholders}.
type FilePut = { put: { requestBody: { content: { "multipart/form-data": { file: string } } } } };
type FilePutPath = Exclude<
  { [P in keyof paths]: paths[P] extends FilePut ? P : never }[keyof paths],
  `${string}{${string}`
>;
type FilePutData<P extends FilePutPath> = paths[P] extends { put: { responses: { 200: JsonContent<infer Data> } } }
  ? Data
  : never;

type JsonGet<Data> = { get: { responses: { 200: { content: { "application/json": Data } } } } };
type GetPath = { [P in keyof paths]: paths[P] extends JsonGet<unknown> ? P : never }[keyof paths];
type GetData<P extends GetPath> = paths[P] extends JsonGet<infer Data> ? Data : never;
// The query a path takes, `never` for one that takes none.
type GetQuery<P extends GetPath> = paths[P] extends {
  get: { parameters: { query?: infer Query extends object } };
}
  ? Query
  : never;
// The values of a path's {placeholders}, `never` for one without them.
type GetParams<P extends GetPath> = paths[P] extends {
  get: { parameters: { path: infer Params extends object } };
}
  ? Params
  : never;
type GetRequest<P extends GetPath> = { params?: GetParams<P>; query?: GetQuery<P> };

type RequestOptions = {
  // The visitor's IP, for the API's rate limits. Only sent server-to-server.
  clientIp?: string;
};

type OwnerOptions = {
  // For calls that take longer than most, like an answer written by the LLM.
  timeoutMs?: number;
};

const TIMEOUT_MS = 10_000;

// The API's response, or null when it couldn't be reached in time.
async function fetchApi(path: string, init: RequestInit, timeoutMs: number): Promise<Response | null> {
  try {
    return await fetch(new URL(path, env.NEXT_PUBLIC_API_URL), {
      ...init,
      cache: "no-store",
      signal: AbortSignal.timeout(timeoutMs),
    });
  } catch {
    return null;
  }
}

// The single HTTP client to apps/api. Never throws for HTTP or network
// failures: callers get a Result with a stable error code (rules, 15).
async function send(
  path: string,
  init: RequestInit,
  timeoutMs: number = TIMEOUT_MS,
): Promise<Result<unknown, ApiError>> {
  const response = await fetchApi(path, init, timeoutMs);
  if (response === null) return { ok: false, error: NETWORK_ERROR };

  // Some endpoints answer with an empty body (e.g. 202 from the waitlist).
  const data: unknown = await response.json().catch(() => null);
  if (response.ok) return { ok: true, value: data };
  return { ok: false, error: errorFrom(data) };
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

// The path with its {placeholders} filled, each value URL-encoded, and the
// query's values that are set: "/conversations/0b6f…?answer=refused".
function withParams(path: string, { params, query }: { params?: object; query?: object }): string {
  let filled = path;
  for (const [name, value] of Object.entries(params ?? {})) {
    filled = filled.replace(`{${name}}`, encodeURIComponent(String(value)));
  }
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== undefined && value !== null) search.set(key, String(value));
  }
  return search.size > 0 ? `${filled}?${search}` : filled;
}

// Dashboard calls, on behalf of the signed-in owner: `token` is their Clerk
// session token, which the API verifies (src/lib/auth/session.ts).
export async function apiGet<P extends GetPath>(
  path: P,
  token: string,
  request: GetRequest<P> = {},
  options: OwnerOptions = {},
): Promise<Result<GetData<P>, ApiError>> {
  const result = await send(
    withParams(path, request),
    { method: "GET", headers: { Authorization: `Bearer ${token}` } },
    options.timeoutMs,
  );
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<GetData<P>, ApiError>;
}

export async function apiPostAsOwner<P extends PostPath>(
  path: P,
  body: PostBody<P>,
  token: string,
  options: OwnerOptions & { params?: PostParams<P> } = {},
): Promise<Result<PostData<P>, ApiError>> {
  const result = await send(
    withParams(path, { params: options.params }),
    {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify(body),
    },
    options.timeoutMs,
  );
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<PostData<P>, ApiError>;
}

// Replaces what a path holds with `body`, as the owner (the Assistant's form).
export async function apiPutAsOwner<P extends PutPath>(
  path: P,
  body: PutBody<P>,
  token: string,
): Promise<Result<PutData<P>, ApiError>> {
  const result = await send(path, {
    method: "PUT",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify(body),
  });
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<PutData<P>, ApiError>;
}

// Replaces the file a path holds with `file`, as the owner (the widget's
// logo). Only small files pass through the web's server, since server actions
// take at most 1 MB; documents go straight from the browser (upload.ts).
export async function apiPutFileAsOwner<P extends FilePutPath>(
  path: P,
  file: File,
  token: string,
): Promise<Result<FilePutData<P>, ApiError>> {
  const body = new FormData();
  body.set("file", file);
  const result = await send(path, { method: "PUT", headers: { Authorization: `Bearer ${token}` }, body });
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<FilePutData<P>, ApiError>;
}

// Calls for a signed-in visitor (the demo): their Clerk session token, and
// their IP for the API's per-IP limit, which the API only trusts from us,
// with the internal secret.
export async function apiPostAsVisitor<P extends PostPath>(
  path: P,
  body: PostBody<P>,
  token: string,
  options: RequestOptions & OwnerOptions = {},
): Promise<Result<PostData<P>, ApiError>> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
    "X-Internal-Secret": env.INTERNAL_API_SECRET,
  };
  if (options.clientIp) headers["X-Client-IP"] = options.clientIp;
  const result = await send(path, { method: "POST", headers, body: JSON.stringify(body) }, options.timeoutMs);
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<PostData<P>, ApiError>;
}

// Calls for a visitor without a session (a business's public link, ADR 0008):
// only our server makes them, with the internal secret, and the visitor's IP
// for the API's limits. Never with a Clerk token. src/proxy.ts waits less.
export async function apiGetAsServer<P extends GetPath>(
  path: P,
  request: GetRequest<P> = {},
  options: OwnerOptions = {},
): Promise<Result<GetData<P>, ApiError>> {
  const result = await send(
    withParams(path, request),
    { method: "GET", headers: { "X-Internal-Secret": env.INTERNAL_API_SECRET } },
    options.timeoutMs,
  );
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<GetData<P>, ApiError>;
}

export async function apiPostAsServer<P extends PostPath>(
  path: P,
  body: PostBody<P>,
  options: RequestOptions & OwnerOptions & { params?: PostParams<P> } = {},
): Promise<Result<PostData<P>, ApiError>> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    "X-Internal-Secret": env.INTERNAL_API_SECRET,
  };
  if (options.clientIp) headers["X-Client-IP"] = options.clientIp;
  const result = await send(
    withParams(path, { params: options.params }),
    { method: "POST", headers, body: JSON.stringify(body) },
    options.timeoutMs,
  );
  // Safe: a successful body has the shape the API's OpenAPI declares for
  // this path, the single source of truth for the types (rules, 7).
  return result as Result<PostData<P>, ApiError>;
}

// A file the API serves, as it came, for a route of ours that passes it on (a
// business's logo, 8.3f): only our server asks, with the internal secret and
// the visitor's IP. A failure reads as the other calls' do.
export async function apiGetFileAsServer(
  path: keyof paths,
  request: { params?: object; query?: object },
  options: RequestOptions = {},
): Promise<Result<Response, ApiError>> {
  const headers: Record<string, string> = { "X-Internal-Secret": env.INTERNAL_API_SECRET };
  if (options.clientIp) headers["X-Client-IP"] = options.clientIp;
  const response = await fetchApi(withParams(path, request), { method: "GET", headers }, TIMEOUT_MS);
  if (response === null) return { ok: false, error: NETWORK_ERROR };
  if (response.ok) return { ok: true, value: response };
  return { ok: false, error: errorFrom(await response.json().catch(() => null)) };
}

// `path` carries its ids already, each one URL-encoded.
export async function apiDeleteAsOwner(path: string, token: string): Promise<Result<unknown, ApiError>> {
  return send(path, { method: "DELETE", headers: { Authorization: `Bearer ${token}` } });
}

import "server-only";
import { z } from "zod";
import { env } from "@/lib/env";
import type { Result } from "@/lib/result.types";

export type ApiError = { code: string; params?: Record<string, unknown> };

// Error body every API endpoint returns for expected errors (rules, section 15).
const apiErrorBodySchema = z.object({
  error: z.object({
    code: z.string(),
    params: z.record(z.string(), z.unknown()).optional(),
  }),
});

const NETWORK_ERROR: ApiError = { code: "NETWORK_ERROR" };
const UNEXPECTED_ERROR: ApiError = { code: "UNEXPECTED_ERROR" };

// The single HTTP client to apps/api. Never throws for HTTP or network
// failures: callers get a Result with a stable error code.
export async function apiPost(
  path: string,
  body: unknown,
): Promise<Result<unknown, ApiError>> {
  let response: Response;
  try {
    response = await fetch(new URL(path, env.NEXT_PUBLIC_API_URL), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      cache: "no-store",
    });
  } catch {
    return { ok: false, error: NETWORK_ERROR };
  }

  const data: unknown = await response.json().catch(() => null);
  if (response.ok) return { ok: true, value: data };

  const parsed = apiErrorBodySchema.safeParse(data);
  return { ok: false, error: parsed.success ? parsed.data.error : UNEXPECTED_ERROR };
}

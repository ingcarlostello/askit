import "server-only";
import { apiGet, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import type { MonthlyQuestions, Usage } from "./usage.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The plan's three limits and the period's breakdowns, with its days in the
// owner's time zone. The session is checked again here (ADR 0004).
export async function getUsage(timeZone: string): Promise<Result<Usage, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/usage", token, { query: { tz: timeZone } });
}

// The period's questions against the limit, for the header's bell.
export async function getUsageNotice(): Promise<Result<MonthlyQuestions, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/usage/notice", token);
}

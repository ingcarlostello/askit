import "server-only";
import { apiGet, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import type { Overview } from "./overview.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The dashboard's home, for the customers only, with its days in the owner's
// time zone. The session is checked again here, next to the data (ADR 0004).
export async function getOverview(timeZone: string): Promise<Result<Overview, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/overview", token, { query: { tz: timeZone } });
}

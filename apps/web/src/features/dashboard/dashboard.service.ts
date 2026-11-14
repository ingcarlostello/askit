import "server-only";
import { cache } from "react";
import { apiGet } from "@/lib/api/client";
import type { ApiError } from "@/lib/api/errors";
import type { components } from "@/lib/api/schema";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { type DashboardAccess, dashboardAccess } from "./dashboard.helpers";

type Business = components["schemas"]["BusinessOut"];

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The signed-in account's business, read once per request: the layout checks
// access with it, and the header and Test my bot show its name. The API
// creates an owner's business on the first visit (plan, 7g).
export const getMyBusiness = cache(async (): Promise<Result<Business, ApiError>> => {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/businesses/me", token);
});

// Whether the signed-in account may use the dashboard. The API decides (plan,
// 7g): it turns away accounts off its owner list. Without a session it stays
// open, and the pages handle the session.
export async function getDashboardAccess(): Promise<DashboardAccess> {
  return dashboardAccess(await getMyBusiness());
}

import "server-only";
import { apiGet } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import { type DashboardAccess, dashboardAccess } from "./dashboard.helpers";

// Whether the signed-in account may use the dashboard. The API decides (plan,
// 7g): it turns away accounts off its owner list, and creates an owner's
// business on the first visit. Without a token the pages handle the session.
export async function getDashboardAccess(): Promise<DashboardAccess> {
  const token = await getSessionToken();
  if (token === null) return "open";
  return dashboardAccess(await apiGet("/businesses/me", token));
}

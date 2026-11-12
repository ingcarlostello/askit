import type { ApiError } from "@/lib/api/errors";
import type { Result } from "@/lib/result.types";

export type DashboardAccess = "open" | "notOwner";

// What the API's answer to GET /businesses/me means for the dashboard (plan,
// 7g). Only its "not on the owner list" closes it: on any other failure the
// dashboard opens, and each page says what it couldn't load.
export function dashboardAccess(result: Result<unknown, ApiError>): DashboardAccess {
  return !result.ok && result.error.code === "DASHBOARD_NOT_AVAILABLE" ? "notOwner" : "open";
}

// Whether a dashboard link points at the open page or one under it
// ("/conversations" for "/conversations/0b6c"). Paths without the locale.
export function isCurrentPath(pathname: string, href: string): boolean {
  return pathname === href || pathname.startsWith(`${href}/`);
}

// The locale of a dashboard page's path ("/es/documents" → "es"), including the
// pages under a section ("/en/conversations/0b6c"), or null for any other path.
// src/proxy.ts also uses it for the demo's pages.
export function dashboardPathLocale(
  pathname: string,
  locales: readonly string[],
  dashboardPaths: readonly string[],
): string | null {
  const [, locale, ...rest] = pathname.split("/");
  if (!locale || !locales.includes(locale)) return null;

  const path = `/${rest.join("/")}`;
  const isDashboard = dashboardPaths.some((base) => path === base || path.startsWith(`${base}/`));
  return isDashboard ? locale : null;
}

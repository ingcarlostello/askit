import type { ApiError } from "@/lib/api/errors";
import type { Result } from "@/lib/result.types";
import type { DashboardLink } from "./dashboard.constants";

export type DashboardAccess = "open" | "notOwner" | "pending" | "limited";

// What the API's answer to GET /businesses/me means for the dashboard (plans
// 7g and 8.4): an account without access goes to the demo, one whose payment
// is on its way to "Setting up your assistant", and a plan that ended or
// stopped paying keeps only Billing open (the limited dashboard). On any other
// failure the dashboard opens, and each page says what it couldn't load.
export function dashboardAccess(result: Result<unknown, ApiError>): DashboardAccess {
  if (result.ok) return "open";
  if (result.error.code === "DASHBOARD_NOT_AVAILABLE") return "notOwner";
  if (result.error.code === "SUBSCRIPTION_PENDING") return "pending";
  if (result.error.code === "SUBSCRIPTION_ENDED") return "limited";
  return "open";
}

// Whether a section or tool shows its lock (design 2g): in the limited
// dashboard, every page but Billing and Account. One still to come keeps its
// "coming soon".
export function isLockedLink(link: Pick<DashboardLink, "href" | "isOpenWhenLimited">, isLimited: boolean): boolean {
  return isLimited && link.href !== null && !link.isOpenWhenLimited;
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

// Where a dashboard page goes when the account's language isn't the one in its
// path (plan, 8.7b): the same page and query, as an href without the locale
// ("/en/conversations?c=1" for "es" → "/conversations?c=1"). Null when the
// page is already in `locale`, or for anything but a dashboard page's path on
// this site.
export function hrefForLocale(
  path: string,
  locale: string,
  locales: readonly string[],
  dashboardPaths: readonly string[],
): string | null {
  if (!path.startsWith("/") || path.startsWith("//") || !locales.includes(locale)) return null;
  const pathname = path.split(/[?#]/)[0];
  const current = dashboardPathLocale(pathname, locales, dashboardPaths);
  if (current === null || current === locale) return null;
  return path.slice(current.length + 1);
}

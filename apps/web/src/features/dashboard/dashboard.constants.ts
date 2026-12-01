import type { AppIconName } from "@/components/ui";
import { BILLING_PATH } from "@/features/billing/billing.constants";
import { DEMO_PATH } from "@/lib/site.constants";

// Where the dashboard sends an account without one (plans 7g and 8.4): the
// demo's businesses, whose card leads to Pro (design 2g).
export const NOT_OWNER_HREF = DEMO_PATH;

export type DashboardLink = {
  // Message key under dashboard.sections or dashboard.tools.
  key: string;
  icon: AppIconName;
  // Null until the phase that builds it (plan, Phase 2): shown as coming soon.
  href: string | null;
  // Open in the limited dashboard too (ADR 0010); the rest show a lock there.
  isOpenWhenLimited?: true;
};

// Sections 1–5: top tabs on desktop and tablet, the bottom bar on mobile.
export const DASHBOARD_SECTIONS: readonly DashboardLink[] = [
  { key: "overview", icon: "overview", href: "/overview" },
  { key: "documents", icon: "documents", href: "/documents" },
  { key: "conversations", icon: "conversations", href: "/conversations" },
  { key: "assistant", icon: "assistant", href: "/assistant" },
  { key: "widget", icon: "widget", href: "/widget" },
];

// Tools 6–10: the side rail on desktop, the side menu on tablet and mobile.
export const DASHBOARD_TOOLS: readonly DashboardLink[] = [
  { key: "test", icon: "test", href: "/test" },
  { key: "uncovered", icon: "uncovered", href: "/uncovered" },
  { key: "usage", icon: "usage", href: "/usage" },
  { key: "billing", icon: "billing", href: BILLING_PATH, isOpenWhenLimited: true },
  { key: "account", icon: "account", href: "/account", isOpenWhenLimited: true },
];

// Where a page puts its own actions in the mobile bottom bar (BottomBar).
export const BOTTOM_BAR_ACTIONS_ID = "bottom-bar-actions";

// The desktop side bar of tools, which its toggle in the header names (plan, v194).
export const TOOLS_SIDEBAR_ID = "tools-sidebar";

// The dashboard pages that exist so far, without the locale. src/proxy.ts sends
// a signed-out visitor from any of them to the sign-in page (ADR 0005).
export const DASHBOARD_PATHS: readonly string[] = [...DASHBOARD_SECTIONS, ...DASHBOARD_TOOLS]
  .map(({ href }) => href)
  .filter((href) => href !== null);

// The page a dashboard request asks for, its path and query with the locale,
// which src/proxy.ts hands the dashboard's layout: only the request knows it,
// and the layout sends a page in another language to the account's (plan, 8.7b).
export const PAGE_PATH_HEADER = "x-askit-page-path";

import type { AppIconName } from "@/components/ui";
import { BILLING_PATH } from "@/features/billing/billing.constants";
import { DEMO_PATH, FROM_DASHBOARD } from "@/lib/site.constants";

// Where the dashboard sends an account that isn't on its owner list (plan,
// 7g): the demo's businesses, which say the dashboard comes with Pro.
export const NOT_OWNER_HREF = { pathname: DEMO_PATH, query: { from: FROM_DASHBOARD } };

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
  { key: "overview", icon: "overview", href: null },
  { key: "documents", icon: "documents", href: "/documents" },
  { key: "conversations", icon: "conversations", href: "/conversations" },
  { key: "assistant", icon: "assistant", href: "/assistant" },
  { key: "widget", icon: "widget", href: "/widget" },
];

// Tools 6–10: the side rail on desktop, the side menu on tablet and mobile.
export const DASHBOARD_TOOLS: readonly DashboardLink[] = [
  { key: "test", icon: "test", href: "/test" },
  { key: "uncovered", icon: "uncovered", href: null },
  { key: "usage", icon: "usage", href: null },
  { key: "billing", icon: "billing", href: BILLING_PATH, isOpenWhenLimited: true },
  { key: "account", icon: "account", href: null, isOpenWhenLimited: true },
];

// Where a page puts its own actions in the mobile bottom bar (BottomBar).
export const BOTTOM_BAR_ACTIONS_ID = "bottom-bar-actions";

// The dashboard pages that exist so far, without the locale. src/proxy.ts sends
// a signed-out visitor from any of them to the sign-in page (ADR 0005).
export const DASHBOARD_PATHS: readonly string[] = [...DASHBOARD_SECTIONS, ...DASHBOARD_TOOLS]
  .map(({ href }) => href)
  .filter((href) => href !== null);

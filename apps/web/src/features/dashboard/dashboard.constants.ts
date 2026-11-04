import type { AppIconName } from "@/components/ui";

type DashboardLink = {
  // Message key under dashboard.sections or dashboard.tools.
  key: string;
  icon: AppIconName;
  // Null until the phase that builds it (plan, Phase 2): shown as coming soon.
  href: string | null;
};

// Sections 1–5: top tabs on desktop and tablet, the bottom bar on mobile.
export const DASHBOARD_SECTIONS: readonly DashboardLink[] = [
  { key: "overview", icon: "overview", href: null },
  { key: "documents", icon: "documents", href: "/documents" },
  { key: "conversations", icon: "conversations", href: null },
  { key: "assistant", icon: "assistant", href: null },
  { key: "widget", icon: "widget", href: null },
];

// Tools 6–10: the side rail on desktop, the side menu on tablet and mobile.
export const DASHBOARD_TOOLS: readonly DashboardLink[] = [
  { key: "test", icon: "test", href: null },
  { key: "uncovered", icon: "uncovered", href: null },
  { key: "usage", icon: "usage", href: null },
  { key: "billing", icon: "billing", href: null },
  { key: "account", icon: "account", href: null },
];

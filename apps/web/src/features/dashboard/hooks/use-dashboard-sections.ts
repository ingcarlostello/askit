"use client";

import type { LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { usePathname } from "@/i18n/navigation";
import { DASHBOARD_SECTIONS } from "../dashboard.constants";
import { isCurrentPath } from "../dashboard.helpers";

export type DashboardSection = {
  key: string;
  label: string;
  // The shorter label of the mobile bottom bar.
  shortLabel: string;
  icon: LucideIcon;
  href: string | null;
  isActive: boolean;
};

// The five main sections with their labels and which one is open, shared by
// the tabs and the bottom bar.
export function useDashboardSections(): DashboardSection[] {
  const t = useTranslations("dashboard.sections");
  const pathname = usePathname();

  return DASHBOARD_SECTIONS.map(({ key, icon, href }) => ({
    key,
    label: t(`${key}.label`),
    shortLabel: t(`${key}.short`),
    icon: appIcons[icon],
    href,
    isActive: href !== null && isCurrentPath(pathname, href),
  }));
}

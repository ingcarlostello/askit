"use client";

import type { LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { usePathname } from "@/i18n/navigation";
import { DASHBOARD_SECTIONS } from "../dashboard.constants";
import { isCurrentPath, isLockedLink } from "../dashboard.helpers";

export type DashboardSection = {
  key: string;
  label: string;
  // The shorter label of the mobile bottom bar.
  shortLabel: string;
  icon: LucideIcon;
  href: string | null;
  isActive: boolean;
  // In the limited dashboard: the lock in place of its icon (design 2g).
  isLocked: boolean;
};

// The five main sections with their labels and which one is open, shared by
// the tabs and the bottom bar.
export function useDashboardSections(isLimited: boolean): DashboardSection[] {
  const t = useTranslations("dashboard.sections");
  const pathname = usePathname();

  return DASHBOARD_SECTIONS.map((section) => {
    const isLocked = isLockedLink(section, isLimited);
    return {
      key: section.key,
      label: t(`${section.key}.label`),
      shortLabel: t(`${section.key}.short`),
      icon: isLocked ? appIcons.lock : appIcons[section.icon],
      href: section.href,
      isActive: section.href !== null && isCurrentPath(pathname, section.href),
      isLocked,
    };
  });
}

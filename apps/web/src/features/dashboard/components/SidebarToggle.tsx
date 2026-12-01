"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { cx } from "@/lib/cx";
import { TOOLS_SIDEBAR_ID } from "../dashboard.constants";
import { useToolsSidebar } from "../hooks/use-tools-sidebar";

// Desktop: the header's button that widens the side bar of tools in place, with
// their names, and narrows it back to its icons (plan, v194).
export function SidebarToggle({ className }: { className?: string }) {
  const t = useTranslations("dashboard.nav");
  const { isExpanded, toggle } = useToolsSidebar();
  const label = isExpanded ? t("closeMenu") : t("openMenu");

  return (
    <button
      type="button"
      onClick={toggle}
      aria-expanded={isExpanded}
      aria-controls={TOOLS_SIDEBAR_ID}
      aria-label={label}
      title={label}
      className={cx(
        "size-11 shrink-0 cursor-pointer place-items-center rounded-full text-fg transition-colors duration-120 hover:bg-control",
        className,
      )}
    >
      <appIcons.sidebar size={20} aria-hidden />
    </button>
  );
}

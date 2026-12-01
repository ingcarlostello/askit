"use client";

import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { appIcons, SideMenu } from "@/components/ui";
import { getPathname, usePathname } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { DASHBOARD_TOOLS } from "../dashboard.constants";
import { isCurrentPath, isLockedLink } from "../dashboard.helpers";
import { HeaderPreferences } from "./HeaderPreferences";

// Tablet and mobile: the hamburger button and the side menu with the tools
// (6–10) and Support at the bottom; on a phone,
// the language and theme switchers above Support, which the header has no room
// for. The menu's links are plain anchors, so each one carries the locale
// itself. In the limited dashboard a tool other than Billing and Account shows
// the lock (design 2g).
export function ToolsMenu({ isLimited, className }: { isLimited: boolean; className?: string }) {
  const t = useTranslations("dashboard");
  const locale = useLocale();
  const pathname = usePathname();
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <button
        type="button"
        aria-label={t("nav.openMenu")}
        aria-expanded={isOpen}
        onClick={() => setIsOpen(true)}
        className={cx(
          "grid size-11 shrink-0 cursor-pointer place-items-center rounded-full text-fg transition-colors duration-120 hover:bg-control",
          className,
        )}
      >
        <appIcons.menu size={22} aria-hidden />
      </button>
      <SideMenu
        open={isOpen}
        onClose={() => setIsOpen(false)}
        label={t("nav.tools")}
        closeLabel={t("nav.closeMenu")}
        header={<AskitLogo title="Askit" className="h-7" />}
        items={DASHBOARD_TOOLS.map((tool) => {
          const { key, icon, href } = tool;
          const isLocked = isLockedLink(tool, isLimited);
          return {
            href: href === null ? null : getPathname({ href, locale }),
            label: t(`tools.${key}`),
            icon: isLocked ? appIcons.lock : appIcons[icon],
            active: href !== null && isCurrentPath(pathname, href),
            hint: href === null ? t("nav.soon") : isLocked ? t("nav.locked") : undefined,
          };
        })}
        footer={<HeaderPreferences className="flex justify-between px-2 py-1 sm:hidden" />}
        footerItem={{
          href: `mailto:${CONTACT_EMAIL}`,
          label: t("tools.support"),
          icon: appIcons.support,
        }}
      />
    </>
  );
}

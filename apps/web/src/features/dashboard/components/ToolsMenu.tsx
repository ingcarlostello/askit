"use client";

import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { AskitLogo } from "@/components/brand/AskitLogo";
import { appIcons, SideMenu } from "@/components/ui";
import { getPathname, usePathname } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { DASHBOARD_TOOLS } from "../dashboard.constants";
import { isCurrentPath } from "../dashboard.helpers";

// Tablet and mobile: the hamburger button and the side menu with the tools
// (6–10) and Support at the bottom. The menu's links are plain anchors, so
// each one carries the locale itself.
export function ToolsMenu({ className }: { className?: string }) {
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
        items={DASHBOARD_TOOLS.map(({ key, icon, href }) => ({
          href: href === null ? null : getPathname({ href, locale }),
          label: t(`tools.${key}`),
          icon: appIcons[icon],
          active: href !== null && isCurrentPath(pathname, href),
          hint: href === null ? t("nav.soon") : undefined,
        }))}
        footerItem={{
          href: `mailto:${CONTACT_EMAIL}`,
          label: t("tools.support"),
          icon: appIcons.support,
        }}
      />
    </>
  );
}

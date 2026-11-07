"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { Link, usePathname } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { DASHBOARD_TOOLS } from "../dashboard.constants";
import { isCurrentPath } from "../dashboard.helpers";

const BUTTON = "grid size-11 place-items-center rounded-full";
const LINK = cx(BUTTON, "bg-control text-fg transition-colors duration-120 hover:bg-inset");

// Desktop: the tools (6–10) as round icon buttons beside the content, and
// Support a little apart below them. The open one is dark (design 2b).
export function ToolsRail({ className }: { className?: string }) {
  const t = useTranslations("dashboard");
  const pathname = usePathname();

  return (
    <nav aria-label={t("nav.tools")} className={cx("shrink-0 flex-col gap-3", className)}>
      <ul className="flex flex-col gap-3">
        {DASHBOARD_TOOLS.map(({ key, icon, href }) => {
          const Icon = appIcons[icon];
          const label = t(`tools.${key}`);
          if (href === null) {
            return (
              <li key={key}>
                <span
                  aria-disabled
                  title={`${label} · ${t("nav.soon")}`}
                  className={cx(BUTTON, "bg-control text-fg opacity-40")}
                >
                  <Icon size={18} aria-hidden />
                  <span className="sr-only">
                    {label}, {t("nav.soon")}
                  </span>
                </span>
              </li>
            );
          }
          const isActive = isCurrentPath(pathname, href);
          return (
            <li key={key}>
              <Link
                href={href}
                aria-label={label}
                title={label}
                aria-current={isActive ? "page" : undefined}
                className={isActive ? cx(BUTTON, "bg-inverse text-on-inverse") : LINK}
              >
                <Icon size={18} aria-hidden />
              </Link>
            </li>
          );
        })}
      </ul>
      <a
        href={`mailto:${CONTACT_EMAIL}`}
        aria-label={t("tools.support")}
        title={t("tools.support")}
        className={cx(LINK, "mt-8")}
      >
        <appIcons.support size={18} aria-hidden />
      </a>
    </nav>
  );
}

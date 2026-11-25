"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { Link, usePathname } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { DASHBOARD_TOOLS } from "../dashboard.constants";
import { isCurrentPath, isLockedLink } from "../dashboard.helpers";

const BUTTON = "grid size-11 place-items-center rounded-full";
const LINK = cx(BUTTON, "bg-control text-fg transition-colors duration-120 hover:bg-inset");

// Desktop: the tools (6–10) as round icon buttons beside the content, and
// Support a little apart below them. The open one is dark (design 2b). In the
// limited dashboard a tool other than Billing and Account wears a lock (2g).
export function ToolsRail({ isLimited, className }: { isLimited: boolean; className?: string }) {
  const t = useTranslations("dashboard");
  const pathname = usePathname();

  return (
    <nav aria-label={t("nav.tools")} className={cx("shrink-0 flex-col gap-3", className)}>
      <ul className="flex flex-col gap-3">
        {DASHBOARD_TOOLS.map((tool) => {
          const { key, icon, href } = tool;
          const Icon = appIcons[icon];
          const isLocked = isLockedLink(tool, isLimited);
          const label = isLocked ? `${t(`tools.${key}`)}, ${t("nav.locked")}` : t(`tools.${key}`);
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
                className={cx(
                  isActive ? cx(BUTTON, "bg-inverse text-on-inverse") : LINK,
                  isLocked && "relative text-fg-muted",
                )}
              >
                <Icon size={18} aria-hidden />
                {isLocked && (
                  <span
                    aria-hidden
                    className="absolute -right-0.5 -bottom-0.5 grid size-4.5 place-items-center rounded-full bg-inverse text-on-inverse ring-2 ring-canvas"
                  >
                    <appIcons.lock size={10} strokeWidth={2.5} />
                  </span>
                )}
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

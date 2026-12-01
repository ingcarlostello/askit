"use client";

import { useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { Link, usePathname } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { DASHBOARD_TOOLS, TOOLS_SIDEBAR_ID } from "../dashboard.constants";
import { isCurrentPath, isLockedLink } from "../dashboard.helpers";
import { useToolsSidebar } from "../hooks/use-tools-sidebar";

// Each tool is a round button that stretches into a pill with its name; the
// pill's own width hides the name while the bar is narrow.
const ITEM =
  "flex h-11 w-full items-center overflow-hidden rounded-full text-body-sm whitespace-nowrap transition-colors duration-120";
const IDLE = "bg-control hover:bg-inset";
const ICON = "relative grid size-11 shrink-0 place-items-center";
const NAME = "min-w-0 truncate pr-4";

// Desktop: the tools (6–10) beside the content, and Support a little apart
// below them. Narrow, they're round icon buttons; the header's toggle widens
// the bar in place, pushing the content, to show their names (plan, v194). The
// open one is dark (design 2b). In the limited dashboard a tool other than
// Billing and Account wears a lock (2g).
export function ToolsRail({ isLimited, className }: { isLimited: boolean; className?: string }) {
  const t = useTranslations("dashboard");
  const pathname = usePathname();
  const { isExpanded } = useToolsSidebar();

  return (
    <nav
      id={TOOLS_SIDEBAR_ID}
      aria-label={t("nav.tools")}
      className={cx(
        "shrink-0 flex-col gap-3 transition-[width] duration-200 ease-out motion-reduce:transition-none",
        isExpanded ? "w-56" : "w-11",
        className,
      )}
    >
      <ul className="flex flex-col gap-3">
        {DASHBOARD_TOOLS.map((tool) => {
          const { key, icon, href } = tool;
          const Icon = appIcons[icon];
          const name = t(`tools.${key}`);
          const isLocked = isLockedLink(tool, isLimited);
          const label = isLocked ? `${name}, ${t("nav.locked")}` : name;
          if (href === null) {
            return (
              <li key={key}>
                <span
                  aria-disabled
                  title={isExpanded ? undefined : `${label} · ${t("nav.soon")}`}
                  className={cx(ITEM, "bg-control text-fg opacity-40")}
                >
                  <span className={ICON}>
                    <Icon size={18} aria-hidden />
                  </span>
                  <span className={NAME}>{name}</span>
                  <span className="sr-only">, {t("nav.soon")}</span>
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
                title={isExpanded ? undefined : label}
                aria-current={isActive ? "page" : undefined}
                className={cx(
                  ITEM,
                  isActive ? "bg-inverse text-on-inverse" : cx(IDLE, isLocked ? "text-fg-muted" : "text-fg"),
                )}
              >
                <span className={ICON}>
                  <Icon size={18} aria-hidden />
                  {isLocked && (
                    <span
                      aria-hidden
                      className="absolute -right-0.5 -bottom-0.5 grid size-4.5 place-items-center rounded-full bg-inverse text-on-inverse ring-2 ring-canvas"
                    >
                      <appIcons.lock size={10} strokeWidth={2.5} />
                    </span>
                  )}
                </span>
                <span aria-hidden className={NAME}>
                  {name}
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
      <a
        href={`mailto:${CONTACT_EMAIL}`}
        aria-label={t("tools.support")}
        title={isExpanded ? undefined : t("tools.support")}
        className={cx(ITEM, IDLE, "mt-8 text-fg")}
      >
        <span className={ICON}>
          <appIcons.support size={18} aria-hidden />
        </span>
        <span aria-hidden className={NAME}>
          {t("tools.support")}
        </span>
      </a>
    </nav>
  );
}

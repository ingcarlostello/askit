"use client";

import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { BOTTOM_BAR_ACTIONS_ID } from "../dashboard.constants";
import { useDashboardSections } from "../hooks/use-dashboard-sections";

const ITEM = "flex min-h-14 flex-col items-center justify-center gap-1 text-caption";
const ICON = "grid h-8 w-14 place-items-center rounded-full";
// Never cut: on a 360 px phone "Documentos" is a few pixels wider than its
// fifth of the bar, and the centered text borrows them from its neighbors.
const LABEL = "whitespace-nowrap";

// Mobile: the five main sections in a bar fixed to the bottom of the screen.
// The open one has a pale lime pill behind its icon. A page can put its own
// actions above them, in the same bar (the Assistant's Save, design 2d). In
// the limited dashboard each one shows a lock (design 2g).
export function BottomBar({ isLimited, className }: { isLimited: boolean; className?: string }) {
  const t = useTranslations("dashboard.nav");
  const sections = useDashboardSections(isLimited);

  return (
    <div className={cx("sticky bottom-0 z-10 mt-3 rounded-t-xl bg-card shadow-bottom-bar", className)}>
      <div id={BOTTOM_BAR_ACTIONS_ID} />
      <nav
        aria-label={t("sections")}
        className="px-2 pt-2 pb-[max(--spacing(3.5),env(safe-area-inset-bottom))]"
      >
        <ul className="flex">
          {sections.map(({ key, shortLabel, icon: Icon, href, isActive, isLocked }) => (
            <li key={key} className="min-w-0 flex-1">
              {href === null ? (
                <span aria-disabled title={t("soon")} className={cx(ITEM, "text-fg-muted opacity-40")}>
                  <span className={ICON}>
                    <Icon size={20} aria-hidden />
                  </span>
                  <span className={LABEL}>{shortLabel}</span>
                  <span className="sr-only">, {t("soon")}</span>
                </span>
              ) : (
                <Link
                  href={href}
                  aria-current={isActive ? "page" : undefined}
                  className={cx(ITEM, isActive ? "font-medium text-fg" : "text-fg-muted")}
                >
                  <span className={cx(ICON, isActive && "bg-lime-pale")}>
                    <Icon size={20} aria-hidden />
                  </span>
                  <span className={LABEL}>{shortLabel}</span>
                  {isLocked && <span className="sr-only">, {t("locked")}</span>}
                </Link>
              )}
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );
}

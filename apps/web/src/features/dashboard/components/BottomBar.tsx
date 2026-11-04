"use client";

import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { useDashboardSections } from "../hooks/use-dashboard-sections";

const ITEM = "flex min-h-14 flex-col items-center justify-center gap-1 text-caption";
const ICON = "grid h-8 w-14 place-items-center rounded-full";

// Mobile: the five main sections in a bar fixed to the bottom of the screen.
// The open one has a pale lime pill behind its icon.
export function BottomBar({ className }: { className?: string }) {
  const t = useTranslations("dashboard.nav");
  const sections = useDashboardSections();

  return (
    <nav
      aria-label={t("sections")}
      className={cx(
        "sticky bottom-0 z-10 mt-3 rounded-t-xl bg-card px-2 pt-2 pb-[max(--spacing(3.5),env(safe-area-inset-bottom))] shadow-bottom-bar",
        className,
      )}
    >
      <ul className="flex">
        {sections.map(({ key, shortLabel, icon: Icon, href, isActive }) => (
          <li key={key} className="min-w-0 flex-1">
            {href === null ? (
              <span aria-disabled title={t("soon")} className={cx(ITEM, "text-fg-muted opacity-40")}>
                <span className={ICON}>
                  <Icon size={20} aria-hidden />
                </span>
                <span className="max-w-full truncate">{shortLabel}</span>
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
                <span className="max-w-full truncate">{shortLabel}</span>
              </Link>
            )}
          </li>
        ))}
      </ul>
    </nav>
  );
}

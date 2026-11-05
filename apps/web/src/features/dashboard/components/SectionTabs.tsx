"use client";

import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { useDashboardSections } from "../hooks/use-dashboard-sections";

const TAB = "flex h-11 shrink-0 items-center gap-1.5 rounded-full px-4.5 text-body-sm whitespace-nowrap";

// Desktop and tablet: the five main sections as pills in the header.
export function SectionTabs({ className }: { className?: string }) {
  const t = useTranslations("dashboard.nav");
  const sections = useDashboardSections();

  return (
    <nav aria-label={t("sections")} className={cx("min-w-0 overflow-x-auto", className)}>
      <ul className="flex gap-1">
        {sections.map(({ key, label, icon: Icon, href, isActive }) => (
          <li key={key}>
            {href === null ? (
              <span aria-disabled title={t("soon")} className={cx(TAB, "bg-control text-fg opacity-40")}>
                <Icon size={16} aria-hidden />
                {label}
                <span className="sr-only">, {t("soon")}</span>
              </span>
            ) : (
              <Link
                href={href}
                aria-current={isActive ? "page" : undefined}
                className={cx(
                  TAB,
                  "transition-colors duration-120",
                  isActive ? "bg-inverse text-on-inverse" : "bg-control text-fg hover:bg-inset",
                )}
              >
                <Icon size={16} aria-hidden />
                {label}
              </Link>
            )}
          </li>
        ))}
      </ul>
    </nav>
  );
}

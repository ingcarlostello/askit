import { getTranslations } from "next-intl/server";
import { appIcons } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { CONTACT_EMAIL } from "@/lib/site.constants";
import { DASHBOARD_TOOLS } from "../dashboard.constants";

const BUTTON = "grid size-11 place-items-center rounded-full bg-control text-fg";
const LINK = cx(BUTTON, "transition-colors duration-120 hover:bg-inset");

// Desktop: the tools (6–10) as round icon buttons beside the content, and
// Support a little apart below them.
export async function ToolsRail({ className }: { className?: string }) {
  const t = await getTranslations("dashboard");

  return (
    <nav aria-label={t("nav.tools")} className={cx("shrink-0 flex-col gap-3", className)}>
      <ul className="flex flex-col gap-3">
        {DASHBOARD_TOOLS.map(({ key, icon, href }) => {
          const Icon = appIcons[icon];
          const label = t(`tools.${key}`);
          return (
            <li key={key}>
              {href === null ? (
                <span aria-disabled title={`${label} · ${t("nav.soon")}`} className={cx(BUTTON, "opacity-40")}>
                  <Icon size={18} aria-hidden />
                  <span className="sr-only">
                    {label}, {t("nav.soon")}
                  </span>
                </span>
              ) : (
                <Link href={href} aria-label={label} title={label} className={LINK}>
                  <Icon size={18} aria-hidden />
                </Link>
              )}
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

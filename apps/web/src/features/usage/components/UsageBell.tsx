import { getTranslations } from "next-intl/server";
import { appIcons } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { getUsageNotice } from "../usage.service";
import type { LimitLevel } from "../usage.types";

// In the header while the dashboard is open (design 2i): a link to Usage, with
// an amber dot past 80 % of the period's questions and a red one at the limit.
// Any error reading it means no dot.
export async function UsageBell() {
  const notice = await getUsageNotice();
  return <BellLink level={notice.ok ? notice.value.level : null} />;
}

// The bell itself; without a level while it loads.
export async function BellLink({ level }: { level: LimitLevel | null }) {
  const t = await getTranslations("usage.bell");
  // Its name says what the dot shows, and the tooltip too.
  const label = level === null ? t("label") : t(level);

  return (
    <Link
      href="/usage"
      aria-label={label}
      title={label}
      className="relative inline-grid size-11 shrink-0 place-items-center rounded-full bg-control text-fg transition-colors duration-120 hover:bg-inset"
    >
      <appIcons.notifications size={18} aria-hidden />
      {level !== null && (
        <span
          aria-hidden
          className={cx(
            "absolute top-2.5 right-2.5 size-2 rounded-full ring-2 ring-control",
            level === "reached" ? "bg-danger" : "bg-warning",
          )}
        />
      )}
    </Link>
  );
}

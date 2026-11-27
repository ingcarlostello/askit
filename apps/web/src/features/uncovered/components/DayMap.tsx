import { useFormatter, useTranslations } from "next-intl";
import { cx } from "@/lib/cx";
import type { DayCount } from "../uncovered.types";

// The list's questions per day over the period (design 2h): dark bars, so the
// view's lime stays on the chosen row; the period's total beside the title;
// and the first, middle and last days below. Kept in the feature until 8.6's
// charts.
export function DayMap({ days, titleId }: { days: DayCount[]; titleId: string }) {
  const t = useTranslations("uncovered.map");
  const tDays = useTranslations("uncovered.days");
  const format = useFormatter();
  const total = days.reduce((sum, day) => sum + day.count, 0);
  const most = Math.max(1, ...days.map((day) => day.count));
  const first = days.at(0);
  const middle = days.at(Math.floor((days.length - 1) / 2));
  // A calendar day, written in UTC so that no time zone moves it.
  const date = (day: DayCount) => format.dateTime(new Date(`${day.key}T12:00:00Z`), {
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  });

  return (
    <div className="flex flex-col gap-3.5">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <div className="flex flex-col gap-0.5">
          <h2 id={titleId} className="text-card-title">
            {t("title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("caption")}</p>
        </div>
        <p className="text-label text-fg-muted tabular-nums">{t("total", { count: total, days: days.length })}</p>
      </div>
      <div role="img" aria-label={t("label", { count: total, days: days.length })} className="flex flex-col gap-2">
        <div
          aria-hidden
          className={cx(
            "flex h-24 items-end border-b border-separator sm:h-30",
            // Ninety bars need thinner gaps to stay visible on a phone.
            days.length > 30 ? "gap-px" : "gap-0.75 sm:gap-1",
          )}
        >
          {days.map((day) => (
            <span
              key={day.key}
              className={cx("min-w-0 flex-1 rounded-t-sm", day.count > 0 ? "bg-inverse" : "h-1 bg-separator")}
              // Each day's height is its share of the busiest day's.
              style={day.count > 0 ? { height: `${Math.max(10, Math.round((day.count / most) * 100))}%` } : undefined}
            />
          ))}
        </div>
        <div aria-hidden className="flex justify-between gap-2 text-caption text-fg-muted tabular-nums">
          <span>{first && date(first)}</span>
          <span>{middle && date(middle)}</span>
          <span>{tDays("today")}</span>
        </div>
      </div>
    </div>
  );
}

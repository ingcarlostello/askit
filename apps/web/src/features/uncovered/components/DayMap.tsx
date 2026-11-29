import { useFormatter, useTranslations } from "next-intl";
import { BarChart } from "@/components/ui";
import type { DayCount } from "../uncovered.types";

// The list's questions per day over the period (design 2h): the bar chart,
// the period's total beside the title, and the first, middle and last days
// below.
export function DayMap({ days, titleId }: { days: DayCount[]; titleId: string }) {
  const t = useTranslations("uncovered.map");
  const tDays = useTranslations("uncovered.days");
  const format = useFormatter();
  const total = days.reduce((sum, day) => sum + day.count, 0);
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
      <BarChart
        label={t("label", { count: total, days: days.length })}
        bars={days.map((day) => ({ key: day.key, value: day.count }))}
        ticks={[first && date(first), middle && date(middle), tDays("today")]}
      />
    </div>
  );
}

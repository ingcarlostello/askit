import { useFormatter, useTranslations } from "next-intl";
import { BarChart, Card, ValueTag } from "@/components/ui";
import { cx } from "@/lib/cx";
import { firstMiddleLast } from "@/utils/list.utils";
import { periodBars } from "../overview.helpers";
import type { DayCount } from "../overview.types";

const TITLE_ID = "overview-days-title";

type QuestionsPerDayProps = { days: DayCount[]; today: string; className?: string };

// The customers' questions on each day of the period, in the owner's time
// zone (design 2i): today hatched, the days to come empty, and each day's
// count while the pointer is over it.
export function QuestionsPerDay({ days, today, className }: QuestionsPerDayProps) {
  const t = useTranslations("overview.days");
  const format = useFormatter();
  const total = days.reduce((sum, day) => sum + day.questions, 0);
  const todayCount = days.find((day) => day.day === today)?.questions ?? 0;
  // A calendar day, written in UTC so that no time zone moves it.
  const date = (key: string) =>
    format.dateTime(new Date(`${key}T12:00:00Z`), { day: "numeric", month: "short", timeZone: "UTC" });

  return (
    <Card aria-labelledby={TITLE_ID} className={cx("flex flex-col gap-3.5", className)}>
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <div className="flex flex-col gap-0.5">
          <h2 id={TITLE_ID} className="text-card-title">
            {t("title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("caption")}</p>
        </div>
        <p className="text-label text-fg-muted tabular-nums">{t("total", { count: total })}</p>
      </div>
      <BarChart
        className="h-32 sm:h-40"
        label={t("label", { count: total, today: todayCount })}
        bars={periodBars(days, today).map((bar) => ({
          ...bar,
          tag: bar.isPending ? undefined : <ValueTag>{format.number(bar.value)}</ValueTag>,
        }))}
        ticks={firstMiddleLast(days).map(({ day }) => date(day))}
      />
    </Card>
  );
}

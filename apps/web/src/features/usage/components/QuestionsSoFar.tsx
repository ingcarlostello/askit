import { useFormatter, useTranslations } from "next-intl";
import { BarChart, Card, ValueTag } from "@/components/ui";
import { cx } from "@/lib/cx";
import { firstMiddleLast } from "@/utils/list.utils";
import { cumulativeBars, nearThreshold } from "../usage.helpers";
import type { DayCount } from "../usage.types";

const TITLE_ID = "usage-curve-title";

type QuestionsSoFarProps = { days: DayCount[]; today: string; limit: number; className?: string };

// The period's customer questions so far, day by day, against the plan's
// limit (design 2i): the same bars as Overview, added up, with a line at the
// limit and a dashed one at 80 %.
export function QuestionsSoFar({ days, today, limit, className }: QuestionsSoFarProps) {
  const t = useTranslations("usage.curve");
  const format = useFormatter();
  const bars = cumulativeBars(days, today);
  const soFar = bars.findLast((bar) => !bar.isPending)?.value ?? 0;
  const near = nearThreshold(limit);
  // A calendar day, written in UTC so that no time zone moves it.
  const date = (key: string) =>
    format.dateTime(new Date(`${key}T12:00:00Z`), { day: "numeric", month: "short", timeZone: "UTC" });

  return (
    <Card aria-labelledby={TITLE_ID} className={cx("flex flex-col gap-3.5", className)}>
      <div className="flex flex-col gap-0.5">
        <h2 id={TITLE_ID} className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("caption", { limit: format.number(limit) })}</p>
      </div>
      <BarChart
        className="h-36 sm:h-44"
        label={t("label", { count: soFar, limit })}
        max={limit}
        lines={[
          { value: limit, label: format.number(limit) },
          { value: near, label: format.number(near), isDashed: true },
        ]}
        bars={bars.map((bar) => ({
          ...bar,
          tag: bar.isPending ? undefined : <ValueTag>{format.number(bar.value)}</ValueTag>,
        }))}
        ticks={firstMiddleLast(days).map(({ day }) => date(day))}
      />
    </Card>
  );
}

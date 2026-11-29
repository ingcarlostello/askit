import { useFormatter, useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { Kpi, KpiRow, ProgressBar } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { type Clock, dayKey } from "@/utils/day.utils";
import { toMegabytes } from "@/utils/megabytes.utils";
import { meterLevel } from "../usage.helpers";
import type { LimitLevel, Usage } from "../usage.types";

type UsageMetersProps = Clock & { usage: Usage };

// The plan's three limits (design 2i), each with when it starts again in the
// owner's time zone: the period's customer questions (the view's one dark
// card), the space the documents take, and Test my bot's day. The bars stay
// neutral; past 80 % an amber dot, at the limit a red one, with its words.
export function UsageMeters({ usage, timeZone, now }: UsageMetersProps) {
  const t = useTranslations("usage.meters");
  const format = useFormatter();
  const { questions, storage, test_today: test } = usage;
  const moment = (instant: string) =>
    format.dateTime(new Date(instant), { day: "numeric", month: "short", hour: "numeric", minute: "2-digit", timeZone });
  const limit = format.number(questions.limit);
  const testUsed = test.questions_per_day - test.questions_left;
  // Test my bot starts again at 00:00 UTC: today or tomorrow in the owner's zone.
  const isTestResetToday = dayKey(new Date(test.resets_at), timeZone) === dayKey(now, timeZone);
  const testTime = format.dateTime(new Date(test.resets_at), { timeStyle: "short", timeZone });

  return (
    <KpiRow>
      <Kpi
        tone="dark"
        aria-label={t("questions")}
        label={<MeterLabel text={t("questions")} level={questions.level} />}
        value={format.number(questions.used)}
        caption={
          questions.period.renews
            ? t("questionsResets", { limit, when: moment(questions.period.end) })
            : t.rich("questionsEnds", {
                limit,
                when: moment(questions.period.end),
                billing: (chunks) => (
                  <Link href="/billing" className="underline underline-offset-2">
                    {chunks}
                  </Link>
                ),
              })
        }
        footer={<ProgressBar value={questions.used / questions.limit} on="dark" />}
      />
      <Kpi
        aria-label={t("storage")}
        label={<MeterLabel text={t("storage")} level={meterLevel(storage.used_bytes, storage.limit_bytes)} />}
        value={t.rich("storageValue", {
          value: toMegabytes(storage.used_bytes),
          unit: (chunks) => <span className="ml-1.5 text-unit">{chunks}</span>,
        })}
        caption={t("storageCaption", { limit: toMegabytes(storage.limit_bytes) })}
        footer={<ProgressBar value={storage.used_bytes / storage.limit_bytes} on="card" />}
      />
      <Kpi
        aria-label={t("test")}
        label={<MeterLabel text={t("test")} level={meterLevel(testUsed, test.questions_per_day)} />}
        value={format.number(testUsed)}
        caption={t(isTestResetToday ? "testResetsToday" : "testResetsTomorrow", {
          limit: test.questions_per_day,
          time: testTime,
        })}
        footer={<ProgressBar value={testUsed / test.questions_per_day} on="card" />}
      />
    </KpiRow>
  );
}

// A meter's name, with its dot and the dot's words past 80 %.
function MeterLabel({ text, level }: { text: string; level: LimitLevel | null }) {
  const t = useTranslations("usage.meters");
  let dot: ReactNode = null;
  if (level !== null) {
    dot = (
      <span aria-hidden className={cx("size-2 shrink-0 rounded-full", level === "reached" ? "bg-danger" : "bg-warning")} />
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5">
      {dot}
      {text}
      {level !== null && <span className="sr-only">{` · ${t(`level.${level}`)}`}</span>}
    </span>
  );
}

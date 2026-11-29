import { useFormatter, useTranslations } from "next-intl";
import { Kpi, KpiRow, ProgressBar } from "@/components/ui";
import { answeredShare } from "../overview.helpers";
import type { MonthlyQuestions, ResultCounts } from "../overview.types";

type OverviewKpisProps = { questions: MonthlyQuestions; results: ResultCounts; timeZone: string };

// The period's three figures (design 2i): its customer questions against the
// plan (the view's one dark card), those answered with a source, and those
// the documents don't cover.
export function OverviewKpis({ questions, results, timeZone }: OverviewKpisProps) {
  const t = useTranslations("overview.kpis");
  const format = useFormatter();
  const share = answeredShare(results);
  const { period } = questions;
  const limit = format.number(questions.limit);
  const day = (instant: string) => format.dateTime(new Date(instant), { day: "numeric", month: "short", timeZone });
  // The comp accounts' calendar month in UTC; a subscriber's billing cycle;
  // or, for a plan canceled for its end, when it ends.
  let periodCaption: string;
  if (!period.renews) {
    periodCaption = t("periodEnds", { limit, end: day(period.end) });
  } else if (period.kind === "calendar_month") {
    const month = format.dateTime(new Date(period.start), { month: "long", timeZone: "UTC" });
    periodCaption = t("periodMonth", { limit, month });
  } else {
    periodCaption = t("periodCycle", { limit, start: day(period.start), end: day(period.end) });
  }

  return (
    <KpiRow>
      <Kpi
        tone="dark"
        aria-label={t("questions")}
        label={t("questions")}
        value={format.number(questions.used)}
        caption={periodCaption}
        footer={<ProgressBar value={questions.used / questions.limit} on="dark" />}
      />
      <Kpi
        aria-label={t("answered")}
        label={t("answered")}
        value={format.number(results.answered)}
        caption={share === null ? t("noQuestions") : t("answeredShare", { share })}
      />
      <Kpi
        aria-label={t("notDocumented")}
        label={t("notDocumented")}
        value={format.number(results.not_documented)}
        caption={t("notDocumentedCaption")}
      />
    </KpiRow>
  );
}

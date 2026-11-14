import { getFormatter, getTranslations } from "next-intl/server";
import { isLowOnQuestions } from "@/components/chat/chat.helpers";
import { LoadError } from "@/components/LoadError";
import { appIcons, Card } from "@/components/ui";
import { FROM_DASHBOARD } from "@/lib/site.constants";
import { getTimeZone } from "@/lib/time-zone";
import { DEMO_BUSINESS_SLUGS } from "../demo.constants";
import { demoPageSearchSchema } from "../demo.schemas";
import { getDemo } from "../demo.service";
import type { DemoQuota } from "../demo.types";
import { DemoBusinessCard } from "./DemoBusinessCard";
import { DemoBusinessesTitle } from "./DemoBusinessesTitle";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

// The businesses' page (design 2c), read with the visitor's session: the
// questions left today, a card for each business the web has texts for and
// the API marks as a demo, and the room for more (Phase 9).
export async function DemoBusinessesOverview({ searchParams }: { searchParams: SearchParams }) {
  const { from } = demoPageSearchSchema.parse(await searchParams);
  const [result, t] = await Promise.all([getDemo(), getTranslations("demo")]);
  const marked = new Set(result.ok ? result.value.businesses.map(({ slug }) => slug) : []);

  return (
    <>
      {from === FROM_DASHBOARD && (
        <Card role="status" className="flex items-start gap-3 px-4 py-3.5">
          <span aria-hidden className="grid size-9 shrink-0 place-items-center rounded-full bg-control">
            <appIcons.lock size={18} />
          </span>
          <div className="flex min-w-0 flex-col gap-0.5 text-body-sm">
            <p className="font-medium">{t("selector.noticeTitle")}</p>
            <p className="text-fg-muted">{t("selector.noticeDetail")}</p>
          </div>
        </Card>
      )}
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-4">
        <DemoBusinessesTitle />
        {result.ok && <QuestionsToday quota={result.value.quota} />}
      </div>
      {result.ok ? (
        <div className="flex flex-wrap items-stretch gap-4">
          {DEMO_BUSINESS_SLUGS.filter((slug) => marked.has(slug)).map((slug) => (
            <DemoBusinessCard key={slug} business={slug} />
          ))}
          <Card aria-labelledby="demo-soon-title" className="flex min-w-0 grow basis-70 flex-col gap-4 sm:p-7">
            <div aria-hidden className="h-35 rounded-lg bg-hatch opacity-50" />
            <h2 id="demo-soon-title" className="text-card-title">
              {t("selector.soonTitle")}
            </h2>
            <p className="text-body-sm text-fg-muted">{t("selector.soonDetail")}</p>
          </Card>
        </div>
      ) : (
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      )}
      <p className="text-caption text-fg-muted">{t("selector.footnote")}</p>
    </>
  );
}

// The account's questions for today, beside the heading (design 2c).
async function QuestionsToday({ quota }: { quota: DemoQuota }) {
  const [t, format, timeZone] = await Promise.all([
    getTranslations("demo.quota"),
    getFormatter(),
    getTimeZone(),
  ]);
  const { questions_left: left, questions_per_day: total } = quota;
  const time = format.dateTime(new Date(quota.resets_at), { timeStyle: "short", timeZone });
  let text = t("left", { left, total, time });
  if (left === 0) text = t("none", { time });
  else if (isLowOnQuestions(left)) text = t("low", { left, time });

  return (
    <p className="flex min-h-11 w-full items-center gap-2.5 rounded-lg bg-card px-4 py-2.5 text-body-sm tabular-nums sm:w-auto">
      <appIcons.conversations size={18} aria-hidden className="shrink-0" />
      {text}
    </p>
  );
}

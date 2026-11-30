import { getFormatter, getTranslations } from "next-intl/server";
import { isLowOnQuestions } from "@/components/chat/chat.helpers";
import { LoadError } from "@/components/LoadError";
import { appIcons } from "@/components/ui";
import { getTimeZone } from "@/lib/time-zone";
import { DEMO_BUSINESS_SLUGS } from "../demo.constants";
import { getDemo } from "../demo.service";
import type { DemoQuota } from "../demo.types";
import { DemoBusinessCard } from "./DemoBusinessCard";
import { DemoBusinessesTitle } from "./DemoBusinessesTitle";
import { DemoProCard } from "./DemoProCard";

// The businesses' page (designs 2c and 2k), read with the visitor's session:
// for an account without a dashboard, the way to its own assistant (2g); the
// questions left today, and a card for each business the web has texts for
// and the API marks as a demo, side by side from xl.
export async function DemoBusinessesOverview() {
  const [result, t] = await Promise.all([getDemo(), getTranslations("demo")]);
  const marked = new Set(result.ok ? result.value.businesses.map(({ slug }) => slug) : []);

  return (
    <>
      <DemoProCard />
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-4">
        <DemoBusinessesTitle />
        {result.ok && <QuestionsToday quota={result.value.quota} />}
      </div>
      {result.ok ? (
        <div className="grid gap-4 xl:grid-cols-3">
          {DEMO_BUSINESS_SLUGS.filter((slug) => marked.has(slug)).map((slug) => (
            <DemoBusinessCard key={slug} business={slug} />
          ))}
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

import { useFormatter, useTranslations } from "next-intl";
import { appIcons, buttonStyles, Card } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { type Clock, dayOf } from "@/utils/day.utils";
import { RESULTS } from "../overview.constants";
import type { LatestQuestion } from "../overview.types";

const TITLE_ID = "overview-latest-title";

type LatestQuestionsProps = Clock & { questions: LatestQuestion[]; className?: string };

// The customers' latest questions (design 2i), each opening its conversation:
// when, where and how it went, in the owner's time zone. Before the first one,
// the way to share the assistant.
export function LatestQuestions({ questions, timeZone, now, className }: LatestQuestionsProps) {
  const t = useTranslations("overview.latest");
  const format = useFormatter();

  // Today and yesterday by name, else the date, with its year when another.
  function when(instant: string): string {
    const date = new Date(instant);
    const { day, isPastYear } = dayOf(date, { timeZone, now });
    const dayName =
      day === "earlier"
        ? format.dateTime(date, { day: "numeric", month: "short", year: isPastYear ? "numeric" : undefined, timeZone })
        : t(day);
    return t("when", { day: dayName, time: format.dateTime(date, { timeStyle: "short", timeZone }) });
  }

  return (
    <Card aria-labelledby={TITLE_ID} className={cx("flex flex-col gap-4", className)}>
      <h2 id={TITLE_ID} className="text-card-title">
        {t("title")}
      </h2>
      {questions.length === 0 ? (
        <div className="flex flex-col items-start gap-3 rounded-lg bg-inset p-4">
          <p className="text-body-sm text-fg-muted">{t("empty")}</p>
          <Link href="/widget" className={buttonStyles({ variant: "secondary", on: "inset" })}>
            <appIcons.widget size={16} aria-hidden />
            {t("share")}
          </Link>
        </div>
      ) : (
        <>
          <ul className="flex flex-col gap-2">
            {questions.map((question) => {
              const result = RESULTS[question.refusal_kind ?? "answered"];
              const ChannelIcon = appIcons[question.channel === "widget" ? "website" : "link"];
              return (
                <li key={question.message_id}>
                  <Link
                    href={{ pathname: "/conversations", query: { conversation: question.conversation_id } }}
                    className="flex flex-col gap-2 rounded-lg bg-inset px-4 py-3 transition-colors duration-120 hover:bg-control"
                  >
                    <span lang={question.language} className="text-body-sm wrap-anywhere">
                      {question.question}
                    </span>
                    <span className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 text-caption text-fg-muted">
                      <time dateTime={question.asked_at} className="tabular-nums">
                        {when(question.asked_at)}
                      </time>
                      <span className="inline-flex h-6 items-center gap-1.5 rounded-full bg-raised px-2.5 text-fg">
                        <ChannelIcon size={12} aria-hidden />
                        {t(`channel.${question.channel}`)}
                      </span>
                      {/* A dot with its words, never color alone (rules, 13). */}
                      <span className="inline-flex items-center gap-1.5">
                        <span aria-hidden className={cx("size-2 shrink-0 rounded-full", result.dot)} />
                        {t(`result.${result.key}`)}
                      </span>
                    </span>
                  </Link>
                </li>
              );
            })}
          </ul>
          <Link href="/conversations" className={cx(buttonStyles({ variant: "secondary" }), "self-start")}>
            {t("all")}
          </Link>
        </>
      )}
    </Card>
  );
}

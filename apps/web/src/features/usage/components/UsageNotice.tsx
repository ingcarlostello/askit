import { getFormatter, getTranslations } from "next-intl/server";
import { buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import type { MonthlyQuestions } from "../usage.types";

type UsageNoticeProps = {
  questions: MonthlyQuestions;
  timeZone: string;
  /** On Overview: the way to Usage. */
  withLink?: boolean;
};

// Above Overview and Usage once the period's customer questions pass 80 % or
// reach the limit (design 2i): an amber or red 3 px left border, always with
// its words (rules, 13), and until when, in the owner's time zone. It can't
// be closed: it says how things are.
export async function UsageNotice({ questions, timeZone, withLink = false }: UsageNoticeProps) {
  const { level, period } = questions;
  if (level === null) return null;
  const [t, format] = await Promise.all([getTranslations("usage.notice"), getFormatter()]);
  const until = format.dateTime(new Date(period.end), {
    day: "numeric",
    month: "short",
    hour: "numeric",
    minute: "2-digit",
    timeZone,
  });
  const values = { used: format.number(questions.used), limit: format.number(questions.limit), until };

  return (
    <section
      role="status"
      className="flex flex-wrap items-center gap-x-6 gap-y-3 rounded-xl bg-card p-4 shadow-card sm:p-5"
    >
      <p
        className={cx(
          "min-w-0 flex-1 basis-80 border-l-3 pl-4 text-body-sm",
          level === "reached" ? "border-danger" : "border-warning",
        )}
      >
        {t(period.renews ? level : `${level}Ends`, values)}
      </p>
      {withLink && (
        <Link href="/usage" className={buttonStyles({ variant: "secondary" })}>
          {t("action")}
        </Link>
      )}
    </section>
  );
}

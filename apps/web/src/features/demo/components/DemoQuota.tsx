"use client";

import { useTranslations } from "next-intl";
import { buttonStyles } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { isLowOnQuestions } from "../demo.helpers";
import type { DemoQuota } from "../demo.types";

// When the day's questions come back, already in the visitor's time.
type QuotaProps = { quota: DemoQuota; resetTime: string };

// Under the question box (design 2c): the questions left today and when they
// come back, with an amber dot when few are left. Every question sent counts,
// refusals included.
export function QuestionsLeft({ quota, resetTime }: QuotaProps) {
  const t = useTranslations("demo.quota");
  const { questions_left: left, questions_per_day: total } = quota;
  const isLow = isLowOnQuestions(left);

  return (
    <p role="status" className="flex items-center gap-2 px-1 text-caption text-fg-muted tabular-nums">
      {isLow && <span aria-hidden className="size-2 shrink-0 rounded-full bg-warning" />}
      {t(isLow ? "low" : "left", { left, total, time: resetTime })}
    </p>
  );
}

// In place of the question box once the day's questions are used (design 2c).
// The chat can still be read, sources included; a page opened at the limit has
// no answers, so it doesn't offer them.
export function LimitReached({ quota, resetTime, hasAnswers }: QuotaProps & { hasAnswers: boolean }) {
  const t = useTranslations("demo.quota");

  return (
    <div
      role="status"
      className="flex flex-wrap items-center justify-between gap-x-4 gap-y-3 rounded-lg bg-control px-5 py-4"
    >
      <div className="flex min-w-0 flex-1 basis-65 flex-col gap-1">
        <p className="font-medium">{t("limitTitle", { total: quota.questions_per_day })}</p>
        <p className="text-body-sm text-fg-muted">
          {t(hasAnswers ? "limitDetail" : "limitDetailNoAnswers", { time: resetTime })}
        </p>
      </div>
      <Link href="/" className={buttonStyles({ variant: "secondary", on: "inset" })}>
        {t("limitAction")}
      </Link>
    </div>
  );
}

"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { isLowOnQuestions } from "./chat.helpers";
import type { ChatNamespace, ChatQuota } from "./chat.types";

type QuotaProps = {
  namespace: ChatNamespace;
  quota: ChatQuota;
  // When the day's questions come back, already in the person's time.
  resetTime: string;
};

// Under the question box (design 2c): the questions left today and when they
// come back, with an amber dot when few are left. Every question sent counts,
// refusals included.
export function QuestionsLeft({ namespace, quota, resetTime }: QuotaProps) {
  const t = useTranslations(`${namespace}.quota`);
  const { questions_left: left, questions_per_day: total } = quota;
  const isLow = isLowOnQuestions(left);

  return (
    <p role="status" className="flex items-center gap-2 px-1 text-caption text-fg-muted tabular-nums">
      {isLow && <span aria-hidden className="size-2 shrink-0 rounded-full bg-warning" />}
      {t(isLow ? "low" : "left", { left, total, time: resetTime })}
    </p>
  );
}

// In place of the question box once the day's questions are used (designs 2c
// and 2d). The chat can still be read, sources included; a page opened at the
// limit has no answers, so it doesn't offer them. `action` is where to go
// meanwhile: to Pro or the account's dashboard from the demo, to Documents
// from Test my bot.
export function LimitReached({
  namespace,
  quota,
  resetTime,
  hasAnswers,
  action,
}: QuotaProps & { hasAnswers: boolean; action: ReactNode }) {
  const t = useTranslations(`${namespace}.quota`);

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
      {action}
    </div>
  );
}

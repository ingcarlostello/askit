"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { appIcons, Button, buttonStyles, Textarea, TextInput } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { PRO_PLAN } from "@/lib/plan.constants";
import { useGroupActions } from "../hooks/use-group-actions";
import { ANSWER_MAX_CHARS, ANSWER_QUESTION_MAX_CHARS } from "../uncovered.constants";
import { faqTitle, megabytes } from "../uncovered.helpers";
import type { UncoveredList, UncoveredView } from "../uncovered.types";

const ANSWER_TITLE_ID = "uncovered-group-answer";
const OTHER_TITLE_ID = "uncovered-group-other";
const ERROR_LINE = "flex items-start gap-2 text-label";

type OpenGroupActionsProps = {
  groupId: string;
  view: UncoveredView;
  isChosen: boolean;
  /** The group's first question, which "Answer it" starts from. */
  question: string;
  questionLanguage: string;
  /** The list it's in, so it can move to the other one. */
  kind: UncoveredList;
};

// What the owner does with an open group (design 2h): "Answer it", which saves
// an FAQ and resolves the group, and the other options. While one runs, the
// rest wait.
export function OpenGroupActions({ groupId, view, isChosen, question, questionLanguage, kind }: OpenGroupActionsProps) {
  const t = useTranslations("uncovered.detail");
  const { answerState, answer, isAnswering, change, changeError, isChanging } = useGroupActions({
    groupId,
    view,
    isChosen,
  });
  // The question can be edited before saving; the FAQ's name follows it.
  const [questionText, setQuestionText] = useState(question);
  const isBusy = isAnswering || isChanging;
  const errors = answerState.status === "error" ? answerState.fieldErrors : {};
  const values = answerState.status === "error" ? answerState.values : undefined;
  const formError = answerState.status === "error" ? answerState.formError : undefined;
  const limits = { max: ANSWER_QUESTION_MAX_CHARS, maxChars: ANSWER_MAX_CHARS };
  const otherList: UncoveredList = kind === "off_topic" ? "not_documented" : "off_topic";

  return (
    <>
      <section aria-labelledby={ANSWER_TITLE_ID} className="flex flex-col gap-3.5 border-t border-separator pt-6">
        <div className="flex flex-col gap-1">
          <h3 id={ANSWER_TITLE_ID} className="text-card-title">
            {t("answer.title")}
          </h3>
          <p className="text-body-sm text-fg-muted">{t("answer.lead")}</p>
        </div>
        <form action={answer} noValidate className="flex flex-col gap-3.5">
          <TextInput
            name="question"
            label={t("answer.question")}
            lang={questionLanguage}
            value={questionText}
            onChange={(event) => setQuestionText(event.target.value)}
            disabled={isBusy}
            error={errors.question && t(`answer.errors.${errors.question}`, limits)}
          />
          <Textarea
            name="answer"
            label={t("answer.answer")}
            placeholder={t("answer.placeholder")}
            rows={5}
            defaultValue={values?.answer}
            disabled={isBusy}
            error={errors.answer && t(`answer.errors.${errors.answer}`, limits)}
            hint={t("answer.hint", { name: faqTitle(questionText.trim() || question), limit: PRO_PLAN.storageMb })}
          />
          {formError?.kind === "noRoom" && (
            <div
              role="alert"
              className="flex flex-col gap-3 rounded-lg bg-control p-4 sm:flex-row sm:flex-wrap sm:items-center"
            >
              <p className={cx(ERROR_LINE, "text-body-sm sm:min-w-0 sm:grow sm:basis-65")}>
                <span aria-hidden className="mt-1.5 size-2 shrink-0 rounded-full bg-danger" />
                {t("answer.noRoom", { used: megabytes(formError.usedBytes), limit: megabytes(formError.limitBytes) })}
              </p>
              <Link href="/documents" className={buttonStyles({ variant: "secondary", on: "inset" })}>
                {t("answer.goDocuments")}
              </Link>
            </div>
          )}
          {formError && formError.kind !== "noRoom" && (
            <p role="alert" className={ERROR_LINE}>
              <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-danger" />
              {t(`errors.${formError.kind}`)}
            </p>
          )}
          <Button type="submit" disabled={isBusy} className="w-full sm:w-auto sm:self-start">
            {isAnswering ? t("answer.saving") : t("answer.save")}
          </Button>
        </form>
      </section>
      <section aria-labelledby={OTHER_TITLE_ID} className="flex flex-col gap-3 border-t border-separator pt-6">
        <h3 id={OTHER_TITLE_ID} className="text-body font-medium">
          {t("other.title")}
        </h3>
        <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
          <Link
            href="/documents"
            aria-disabled={isBusy || undefined}
            tabIndex={isBusy ? -1 : undefined}
            className={cx(buttonStyles({ variant: "secondary" }), isBusy && "pointer-events-none opacity-40")}
          >
            <appIcons.upload size={16} aria-hidden />
            {t("other.upload")}
          </Link>
          <Button variant="secondary" icon={appIcons.resolved} disabled={isBusy} onClick={() => change({ action: "cover" })}>
            {t("other.cover")}
          </Button>
          <Button
            variant="secondary"
            icon={appIcons.move}
            disabled={isBusy}
            onClick={() => change({ action: "move", kind: otherList })}
          >
            {t(`other.moveTo.${otherList}`)}
          </Button>
          <Button variant="secondary" icon={appIcons.close} disabled={isBusy} onClick={() => change({ action: "dismiss" })}>
            {t("other.dismiss")}
          </Button>
        </div>
        {changeError && (
          <p role="alert" className={ERROR_LINE}>
            <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-danger" />
            {t(`errors.${changeError}`)}
          </p>
        )}
        <p className="text-caption text-fg-muted">{t("other.caption")}</p>
      </section>
    </>
  );
}

"use client";

import { useLocale, useTranslations } from "next-intl";
import { Suspense, use, useId } from "react";
import { appIcons, Button, buttonStyles, Card, EmptyState, FieldMessage, Skeleton, TextInput } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { QUESTION_MAX_CHARS } from "../assistant.constants";
import { missingLanguage, withOwnQuestions } from "../assistant.helpers";
import type { GeneratedQuestion, Locale, QuestionError, SuggestionsForm } from "../assistant.types";
import { SectionTitle } from "./SectionTitle";

type SuggestionsCardProps = {
  suggestions: SuggestionsForm;
  // Askit's own, read where they show; null if they couldn't load.
  generated: Promise<GeneratedQuestion[] | null>;
  // One per slot, only after a first try to save.
  errors: (QuestionError | null)[];
  onChange: (suggestions: SuggestionsForm) => void;
};

const TITLE_ID = "assistant-suggestions";

// The suggested questions (design 2d): Askit's, read-only, or four slots of the
// owner's own that replace them.
export function SuggestionsCard(props: SuggestionsCardProps) {
  const t = useTranslations("assistant.suggestions");

  return (
    <Card aria-labelledby={TITLE_ID} className="flex flex-col gap-4">
      <Suspense
        fallback={
          <>
            <SectionTitle id={TITLE_ID} title={t("title")} subtitle={t("subtitleAskit")} />
            <div role="status" aria-label={t("loading")} className="flex flex-col gap-2">
              {[0, 1, 2].map((row) => (
                <Skeleton key={row} className="h-11 w-full rounded-lg" />
              ))}
            </div>
          </>
        }
      >
        {props.suggestions.mode === "own" ? <OwnQuestions {...props} /> : <AskitQuestions {...props} />}
      </Suspense>
    </Card>
  );
}

function AskitQuestions({ suggestions, generated, onChange }: SuggestionsCardProps) {
  const t = useTranslations("assistant.suggestions");
  const languages = useLanguages();
  const askits = use(generated);

  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-3">
        <SectionTitle id={TITLE_ID} title={t("title")} subtitle={t("subtitleAskit")} />
        <Button variant="secondary" icon={appIcons.newChat} onClick={() => onChange(withOwnQuestions(suggestions, askits))}>
          {t("writeOwn")}
        </Button>
      </div>
      {askits === null && <p className="text-label text-fg-muted">{t("loadError")}</p>}
      {askits?.length === 0 && (
        <EmptyState
          message={t("noDocuments")}
          detail={t("noDocumentsDetail")}
          action={
            <Link href="/documents" className={buttonStyles({ variant: "secondary", on: "inset" })}>
              <appIcons.documents size={16} aria-hidden />
              {t("goToDocuments")}
            </Link>
          }
        />
      )}
      {askits && askits.length > 0 && (
        <div className="flex flex-col gap-2">
          <p className="flex items-center gap-1.5 text-caption text-fg-muted">
            <appIcons.test size={14} aria-hidden />
            {t("fromAskit")}
          </p>
          <ol className="flex flex-col gap-2">
            {askits.map((question) => (
              <li key={question.en} className="flex flex-wrap gap-x-4 gap-y-1.5 rounded-lg bg-control px-4 py-3">
                {languages.map((language) => (
                  <span key={language} className="flex min-w-0 flex-1 basis-60 gap-2.5 text-body-sm">
                    <span className="w-5 shrink-0 text-caption font-medium text-fg-muted uppercase">{language}</span>
                    <span lang={language} className="min-w-0">
                      {question[language]}
                    </span>
                  </span>
                ))}
              </li>
            ))}
          </ol>
        </div>
      )}
    </>
  );
}

function OwnQuestions({ suggestions, errors, onChange }: SuggestionsCardProps) {
  const t = useTranslations("assistant");
  const languages = useLanguages();
  const messageId = useId();

  function message(error: QuestionError, number: number): string {
    if (error.reason === "repeated") return t("suggestions.repeated", { first: error.first, second: number });
    if (error.reason === "tooLong") return t("errors.tooLong", { max: QUESTION_MAX_CHARS });
    return t("errors.hiddenCharacters");
  }

  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-3">
        <SectionTitle id={TITLE_ID} title={t("suggestions.title")} subtitle={t("suggestions.subtitleOwn")} />
        <Button variant="secondary" icon={appIcons.test} onClick={() => onChange({ ...suggestions, mode: "askit" })}>
          {t("suggestions.useAskit")}
        </Button>
      </div>
      <div className="flex flex-col gap-5 sm:gap-3">
        <div aria-hidden className="hidden gap-3 text-label sm:flex">
          <span className="w-6 shrink-0" />
          {languages.map((language) => (
            <span key={language} className="min-w-0 flex-1">
              {t(`languages.${language}`)}
            </span>
          ))}
        </div>
        {suggestions.slots.map((slot, index) => {
          const number = index + 1;
          const error = errors[index] ?? null;
          const missing = missingLanguage(slot);
          return (
            <div key={number} role="group" aria-label={t("suggestions.question", { number })} className="flex flex-col gap-2">
              <span aria-hidden className="text-label font-medium sm:hidden">
                {t("suggestions.question", { number })}
              </span>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-3">
                <span aria-hidden className="hidden w-6 shrink-0 text-center text-label text-fg-muted tabular-nums sm:block">
                  {number}
                </span>
                {languages.map((language) => (
                  <TextInput
                    key={language}
                    lang={language}
                    className="min-w-0 flex-1"
                    label={t(`languages.${language}`)}
                    hideLabel="fromTablet"
                    value={slot[language]}
                    maxLength={QUESTION_MAX_CHARS}
                    aria-invalid={error ? true : undefined}
                    aria-describedby={`${messageId}-${number}`}
                    onChange={(e) =>
                      onChange({
                        ...suggestions,
                        slots: suggestions.slots.map((other, at) =>
                          at === index ? { ...other, [language]: e.target.value } : other,
                        ),
                      })
                    }
                  />
                ))}
              </div>
              <div className="sm:pl-9">
                <FieldMessage
                  id={`${messageId}-${number}`}
                  error={error ? message(error, number) : undefined}
                  hint={missing ? t(`suggestions.missing.${missing}`) : undefined}
                  warning
                />
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
}

// The dashboard's language first (design 2d).
function useLanguages(): Locale[] {
  return useLocale() === "es" ? ["es", "en"] : ["en", "es"];
}

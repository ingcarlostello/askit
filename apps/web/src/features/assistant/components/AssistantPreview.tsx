"use client";

import { createTranslator, useLocale, useTranslations } from "next-intl";
import { Suspense, use, useMemo, type ReactNode } from "react";
import { appIcons, BotBubble, CustomerBubble, SegmentedControl, SuggestedQuestions } from "@/components/ui";
import { cx } from "@/lib/cx";
import { initialsOf } from "@/utils/initials.utils";
import { greetingFor, normalizeText, previewQuestions } from "../assistant.helpers";
import type {
  Assistant,
  AssistantForm,
  GeneratedQuestion,
  Locale,
  PreviewSamples,
  SuggestionsForm,
} from "../assistant.types";
import { SectionTitle } from "./SectionTitle";

type AssistantPreviewProps = {
  form: AssistantForm;
  saved: Assistant;
  samples: PreviewSamples;
  generated: Promise<GeneratedQuestion[] | null>;
  locale: Locale;
  onLocaleChange: (locale: Locale) => void;
  titleId: string;
  // The sheet's close button, below desktop.
  action?: ReactNode;
};

// Askit's greeting in a language, with the business's name as typed.
export function defaultGreeting(samples: PreviewSamples, locale: Locale, name: string): string {
  const sample = createTranslator({ locale, messages: samples[locale] });
  return name ? sample("greeting", { business: name }) : sample("greetingUnnamed");
}

function Note({ tone, lang, children }: { tone: "warning" | "neutral"; lang?: string; children: ReactNode }) {
  return (
    <p lang={lang} className="flex items-start gap-2 text-label">
      <span aria-hidden className={cx("mt-1.25 size-2 shrink-0 rounded-full", tone === "warning" ? "bg-warning" : "bg-neutral")} />
      {children}
    </p>
  );
}

type PreviewQuestionsProps = {
  suggestions: SuggestionsForm;
  generated: Promise<GeneratedQuestion[] | null>;
  locale: Locale;
};

// The suggested questions as pills: the owner's as typed, or Askit's once
// they've loaded.
function PreviewQuestions({ suggestions, generated, locale }: PreviewQuestionsProps) {
  const t = useTranslations("assistant");
  const dashboardLocale = useLocale();
  // Only Askit's wait: the owner's show as they're typed.
  const askits = suggestions.mode === "askit" ? use(generated) : null;
  const { questions, hasFallback } = previewQuestions(suggestions, askits, locale);
  if (questions.length === 0) return null;

  return (
    <>
      <SuggestedQuestions label={t("suggestions.title")} questions={questions} layout="wrap" align="start" />
      {hasFallback && (
        <Note tone="warning" lang={dashboardLocale}>
          {t(`preview.questionsFallback.${locale}`)}
        </Note>
      )}
    </>
  );
}

// How the chat greets a visitor in the language picked, and what it says when
// it can't answer (design 2d). The greeting and the suggested questions follow
// the form as it's typed; the replies come from the API, as saved.
export function AssistantPreview(props: AssistantPreviewProps) {
  const { form, saved, samples, generated, locale, onLocaleChange, titleId, action } = props;
  const t = useTranslations("assistant");
  const dashboardLocale = useLocale();
  const sample = useMemo(() => createTranslator({ locale, messages: samples[locale] }), [locale, samples]);
  const name = normalizeText(form.name);
  const greeting = greetingFor(form, locale);
  const replies = saved.replies[locale];
  const isStale = name !== (saved.name ?? "") || form.contact.kind !== (saved.contact?.kind ?? "none") ||
    (form.contact.kind !== "none" && normalizeText(form.contact.value) !== saved.contact?.value);

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <SectionTitle id={titleId} title={t("preview.title")} subtitle={t("preview.subtitle")} />
        <div className="flex items-center gap-2">
          <SegmentedControl
            label={t("preview.language")}
            options={(["en", "es"] as const).map((value) => ({ value, label: t(`languages.${value}`) }))}
            value={locale}
            onValueChange={onLocaleChange}
          />
          {action}
        </div>
      </div>

      <div role="log" aria-label={t("preview.chat")} lang={locale} className="flex flex-col gap-3 rounded-lg bg-control p-4">
        <div className="flex items-center gap-2.5 border-b border-separator pb-3">
          <span aria-hidden className="grid size-8 shrink-0 place-items-center rounded-full bg-card text-caption font-medium">
            {name ? initialsOf(name) : <appIcons.business size={16} />}
          </span>
          <span className={cx("min-w-0 text-body-sm [overflow-wrap:anywhere]", !name && "text-fg-muted")}>
            {name || t("preview.unnamed")}
          </span>
        </div>
        <BotBubble onGray className="whitespace-pre-line">
          {greeting.text ?? defaultGreeting(samples, locale, name)}
        </BotBubble>
        <div lang={dashboardLocale} className="contents">
          {greeting.isFallback && <Note tone="warning">{t(`preview.greetingFallback.${locale}`)}</Note>}
          {greeting.text === null && <p className="text-caption text-fg-muted">{t("preview.defaultGreeting")}</p>}
        </div>
        <Suspense fallback={null}>
          <PreviewQuestions suggestions={form.suggestions} generated={generated} locale={locale} />
        </Suspense>
        <CustomerBubble>{sample("notDocumented")}</CustomerBubble>
        <BotBubble onGray tone="refusal">{replies.not_documented}</BotBubble>
        <div lang={dashboardLocale} className="contents">
          <Note tone="warning">{t(saved.contact ? "preview.notDocumented" : "preview.notDocumentedWithoutChannel")}</Note>
        </div>
        <CustomerBubble>{sample("offTopic")}</CustomerBubble>
        <BotBubble onGray tone="refusal">{replies.off_topic}</BotBubble>
        <div lang={dashboardLocale} className="contents">
          <Note tone="neutral">{t("preview.offTopic")}</Note>
        </div>
      </div>
      {isStale && <p className="text-caption text-fg-muted">{t("preview.savedReplies")}</p>}
    </div>
  );
}

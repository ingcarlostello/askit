"use client";

import { createTranslator, useLocale, useTranslations } from "next-intl";
import { useMemo, type ReactNode } from "react";
import { appIcons, BotBubble, CustomerBubble, SegmentedControl } from "@/components/ui";
import { cx } from "@/lib/cx";
import { greetingFor, initialsOf, normalizeText } from "../assistant.helpers";
import type { Assistant, AssistantForm, Locale, PreviewSamples } from "../assistant.types";
import { SectionTitle } from "./SectionTitle";

type AssistantPreviewProps = {
  form: AssistantForm;
  saved: Assistant;
  samples: PreviewSamples;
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

function Note({ tone, children }: { tone: "warning" | "neutral"; children: ReactNode }) {
  return (
    <p className="flex items-start gap-2 text-label">
      <span aria-hidden className={cx("mt-1.25 size-2 shrink-0 rounded-full", tone === "warning" ? "bg-warning" : "bg-neutral")} />
      {children}
    </p>
  );
}

// How the chat greets a visitor in the language picked, and what it says when
// it can't answer (design 2d). The greeting follows the form as it's typed;
// the replies come from the API, as saved.
export function AssistantPreview({ form, saved, samples, locale, onLocaleChange, titleId, action }: AssistantPreviewProps) {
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

"use client";

import Image from "next/image";
import { useTranslations } from "next-intl";
import { Suspense, use, type ReactNode } from "react";
import { sendButtonColors } from "@/components/chat/chat.helpers";
import { appIcons, Card } from "@/components/ui";
import { cx } from "@/lib/cx";
import { initialsOf } from "@/utils/initials.utils";
import { shownSite } from "../widget-settings.helpers";
import { useWidgetSettings } from "./WidgetSettingsForm";

// The preview's card beside the form, on a desktop (design 2f).
export function PreviewCard() {
  return (
    <Card aria-labelledby="preview-card-title" className="hidden flex-col gap-4 lg:flex">
      <WidgetPreview titleId="preview-card-title" />
    </Card>
  );
}

type WidgetPreviewProps = {
  titleId: string;
  // Below a desktop, the sheet's close button.
  action?: ReactNode;
};

// How the widget looks on the owner's site as it's set, saved or not (design
// 2f): a sketch of the first site, the chat open on its side with the logo or
// initials, the greeting, the questions and the send button, and the bubble in
// the business's color. Static: answers are tried in Test my bot. Always
// light, as the widget.
export function WidgetPreview({ titleId, action }: WidgetPreviewProps) {
  const t = useTranslations("widgetLink");
  const { form, logoSrc, preview } = useWidgetSettings();
  const { className: colors, style } = sendButtonColors(form.color);
  const side = form.position === "left" ? "left-3.5" : "right-3.5";
  const firstSite = form.allowed_origins[0];

  return (
    <>
      <div className="flex items-start gap-3">
        <div className="flex min-w-0 flex-1 flex-col gap-1">
          <h2 id={titleId} className="text-card-title">
            {t("preview.title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("preview.subtitle")}</p>
        </div>
        {action}
      </div>
      <div
        data-theme="light"
        role="img"
        aria-label={t("preview.alt")}
        className="relative h-108 shrink-0 overflow-hidden rounded-lg border border-separator bg-canvas text-fg"
      >
        <div className="flex h-7.5 items-center justify-center bg-inset text-caption text-fg-muted">
          {firstSite ? shownSite(firstSite) : t("sites.placeholder")}
        </div>
        <div className="flex flex-col gap-2.5 p-4.5">
          <span className="h-3 w-1/2 rounded-sm bg-inset" />
          <span className="h-5 w-3/4 rounded-sm bg-control" />
          <span className="h-2.5 w-3/5 rounded-sm bg-inset" />
          <span className="h-27 rounded-md bg-card" />
        </div>
        <div className={cx("absolute bottom-17.5 flex w-56 flex-col overflow-hidden rounded-lg bg-card shadow-widget", side)}>
          <div className="flex items-center gap-2 border-b border-separator py-2 pr-2 pl-2.5">
            {logoSrc ? (
              <Image src={logoSrc} alt="" width={24} height={24} unoptimized className="size-6 rounded-full bg-control object-cover" />
            ) : (
              <span className="grid size-6 shrink-0 place-items-center rounded-full bg-control text-micro">
                {preview.name ? initialsOf(preview.name) : ""}
              </span>
            )}
            <span className="min-w-0 flex-1 truncate text-caption font-medium">{preview.name}</span>
            <span className="grid size-5.5 place-items-center rounded-full bg-control">
              <appIcons.close size={10} strokeWidth={3} />
            </span>
          </div>
          <div className="flex flex-col gap-2 p-2.5">
            <p className="mr-5 rounded-md rounded-tl-none bg-control px-2.5 py-2 text-micro font-normal">
              {preview.greeting}
            </p>
            <Suspense fallback={null}>
              <PreviewQuestions questions={preview.questions} />
            </Suspense>
          </div>
          <div className="border-t border-separator px-2.5 pt-2 pb-2.5">
            <span className="relative block h-7.5 rounded-full bg-inset">
              <span className={cx("absolute top-1 right-1 grid size-5.5 place-items-center rounded-full", colors)} style={style}>
                <appIcons.send size={11} strokeWidth={3} />
              </span>
            </span>
          </div>
        </div>
        <span className={cx("absolute bottom-3.5 grid size-11 place-items-center rounded-full shadow-widget", side, colors)} style={style}>
          <appIcons.chevron size={20} />
        </span>
      </div>
      <p className="text-caption text-fg-muted">{t("preview.light")}</p>
    </>
  );
}

// The first two questions visitors can click, as 2f's miniature shows them;
// none until they've loaded.
function PreviewQuestions({ questions }: { questions: Promise<string[]> }) {
  const shown = use(questions).slice(0, 2);
  if (shown.length === 0) return null;

  return (
    <span className="flex flex-col items-start gap-1">
      {shown.map((question) => (
        <span key={question} className="max-w-full truncate rounded-full border border-separator px-2 py-1 text-micro font-normal">
          {question}
        </span>
      ))}
    </span>
  );
}

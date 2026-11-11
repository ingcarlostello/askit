"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { appIcons, BotBubble } from "@/components/ui";
import type { TestAnswer } from "../test-bot.types";
import { AnswerUsage } from "./AnswerUsage";

const COLUMN_LABEL = "flex items-center gap-1.5 text-caption text-fg-muted";

// The answer with documents beside what the model makes up without them
// (design 2b; two columns from tablet up).
export function SideBySide({
  withDocuments,
  withoutDocuments,
}: {
  withDocuments: ReactNode;
  withoutDocuments: TestAnswer["without_documents"];
}) {
  const t = useTranslations("testBot.chat");
  return (
    <div className="grid items-start gap-x-3 gap-y-5 sm:grid-cols-2">
      <div className="flex min-w-0 flex-col gap-2">
        <span className={COLUMN_LABEL}>
          <appIcons.documents size={14} aria-hidden />
          {t("withDocuments")}
        </span>
        {withDocuments}
      </div>
      <WithoutDocuments result={withoutDocuments} />
    </div>
  );
}

// What the model says with no documents, only to compare: red border and its
// warning. Null when that call failed; the real answer came back anyway.
function WithoutDocuments({ result }: { result: TestAnswer["without_documents"] }) {
  const t = useTranslations("testBot.chat");
  return (
    <div className="flex min-w-0 flex-col gap-2">
      <span className={COLUMN_LABEL}>
        <span aria-hidden className="size-2 rounded-full bg-danger" />
        {t("withoutDocuments")}
      </span>
      {result ? (
        <>
          <BotBubble tone="invented">
            <p>{result.answer}</p>
          </BotBubble>
          <p className="flex items-start gap-2 text-label">
            <span aria-hidden className="mt-1.5 size-2 shrink-0 rounded-full bg-danger" />
            {t("inventedHint")}
          </p>
          <AnswerUsage usage={result.usage} />
        </>
      ) : (
        <p className="text-label text-fg-muted">{t("withoutDocumentsFailed")}</p>
      )}
    </div>
  );
}

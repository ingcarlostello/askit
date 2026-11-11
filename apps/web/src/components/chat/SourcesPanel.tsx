"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { EmptyState } from "@/components/ui";
import { citedFirst } from "./chat.helpers";
import type { ChatNamespace, SourcesView } from "./chat.types";
import { PassageItem } from "./PassageItem";

type SourcesPanelProps = {
  namespace: ChatNamespace;
  titleId: string;
  view: SourcesView | null;
  onToggle?: (index: number) => void;
  /** Next to the title: the sheet's close button. */
  action?: ReactNode;
};

// Where an answer comes from (design 2b): every passage the search found for
// one question, the cited ones first. Empty until a source is clicked; from
// then on it follows each new answer.
export function SourcesPanel({ namespace, titleId, view, onToggle, action }: SourcesPanelProps) {
  const t = useTranslations(`${namespace}.sources`);
  const cited = view?.passages.filter((passage) => passage.cited).length ?? 0;

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-start justify-between gap-3">
        <div className="flex min-w-0 flex-col gap-1">
          <h2 id={titleId} className="text-card-title">
            {t("title")}
          </h2>
          <p className="text-caption text-fg-muted wrap-anywhere">
            {view ? t("for", { question: view.question }) : t("subtitle")}
          </p>
          {view && (
            <p className="text-caption text-fg-muted">
              {t("found", { found: view.passages.length, cited })}
            </p>
          )}
        </div>
        {action}
      </div>
      {view ? (
        <>
          {(!view.answerable || view.isCompared) && (
            <p className="rounded-md bg-control px-4 py-3 text-label">
              {t(view.answerable ? "compareNote" : "refusalNote")}
            </p>
          )}
          <ul className="flex flex-col gap-2">
            {citedFirst(view.passages).map(({ passage, index }) => (
              <PassageItem
                key={passage.chunk_id}
                namespace={namespace}
                passage={passage}
                isOpen={view.open === index}
                onToggle={() => onToggle?.(index)}
              />
            ))}
          </ul>
          <p className="text-caption text-fg-muted">{t("footnote")}</p>
        </>
      ) : (
        <EmptyState message={t("empty")} />
      )}
    </div>
  );
}

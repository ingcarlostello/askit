"use client";

import { useFormatter, useTranslations } from "next-intl";
import { useId } from "react";
import { appIcons, CitedPassage } from "@/components/ui";
import { cx } from "@/lib/cx";
import { locationLabel, splitAroundQuote } from "@/utils/citations.helpers";
import type { ChatNamespace, ChatPassage } from "./chat.types";

type PassageItemProps = {
  namespace: ChatNamespace;
  passage: ChatPassage;
  isOpen: boolean;
  onToggle: () => void;
};

// One passage the search found (design 2b): its document's format and name,
// where it is, whether the answer cites it and, when the passage has it, how
// close it is to the question. Open, its text, with the sentence the answer
// relies on highlighted.
export function PassageItem({ namespace, passage, isOpen, onToggle }: PassageItemProps) {
  const t = useTranslations(`${namespace}.sources`);
  const tc = useTranslations("citations");
  const format = useFormatter();
  const contentId = useId();
  const label = locationLabel(passage.location);
  const parts = splitAroundQuote(passage.content, passage.quote);
  const Chevron = appIcons.chevron;
  const { relevance } = passage;

  return (
    <li className="rounded-lg bg-control p-1">
      <button
        type="button"
        aria-expanded={isOpen}
        aria-controls={contentId}
        onClick={onToggle}
        className="flex min-h-14 w-full cursor-pointer items-center gap-3 rounded-md px-2.5 py-2 text-left transition-colors duration-120 hover:bg-inset"
      >
        {/* Uppercase in the text, not only in CSS, so a screen reader also says "PDF". */}
        <span className="grid h-7 w-11 shrink-0 place-items-center rounded-sm bg-raised text-caption font-medium">
          {passage.format.toUpperCase()}
        </span>
        <span className="flex min-w-0 grow flex-col gap-1">
          <span className="text-body-sm wrap-anywhere">{passage.source_name}</span>
          {label && (
            <span className="text-caption text-fg-muted wrap-anywhere">
              {tc(`long.${label.key}`, label.values)}
            </span>
          )}
          {relevance !== undefined && <RelevanceBar relevance={relevance} isCited={passage.cited} />}
        </span>
        {(relevance !== undefined || passage.cited) && (
          <span className="flex shrink-0 flex-col items-end gap-1">
            {relevance !== undefined && (
              <span className="text-label tabular-nums">
                <span className="sr-only">{t("relevance")} </span>
                {format.number(relevance, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </span>
            )}
            {passage.cited && (
              <span className="inline-flex h-5.5 items-center rounded-sm bg-lime-pale px-2 text-caption font-medium">
                {t("cited")}
              </span>
            )}
          </span>
        )}
        <Chevron
          size={18}
          aria-hidden
          className={cx(
            "shrink-0 transition-transform duration-200 motion-reduce:transition-none",
            isOpen && "rotate-180",
          )}
        />
      </button>
      <div id={contentId} hidden={!isOpen} className="px-1.5 pt-0.5 pb-2">
        <CitedPassage on="control">
          {parts ? (
            <>
              {parts.before}
              <mark>{parts.quote}</mark>
              {parts.after}
            </>
          ) : (
            passage.content
          )}
        </CitedPassage>
      </div>
    </li>
  );
}

// Relevance goes from 0 to 1, but a cosine can dip below 0: the bar stays in its track.
function RelevanceBar({ relevance, isCited }: { relevance: number; isCited: boolean }) {
  const width = Math.round(Math.min(Math.max(relevance, 0), 1) * 100);
  return (
    <span aria-hidden className="mt-0.5 block h-1.5 overflow-hidden rounded-full bg-raised">
      <span
        className={cx("block h-full rounded-full", isCited ? "bg-fg" : "bg-neutral")}
        style={{ width: `${width}%` }}
      />
    </span>
  );
}

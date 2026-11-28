"use client";

import { useTranslations } from "next-intl";
import { useState } from "react";
import { appIcons, BotBubble, CitedPassage, CustomerBubble, SourceChip } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { locationLabel, splitAroundQuote } from "@/utils/citations.helpers";
import { uncoveredHref } from "../conversations.helpers";
import type { Citation, Message } from "../conversations.types";

type OpenCitation = { messageId: string; index: number };

// The conversation's questions in order (design 2b). Each answer with its
// citations, which open their passage below it, one at a time; a refusal's
// tag, and the note that opens its group in Uncovered questions (design 2h);
// and, folded, what the model said without documents when the question was
// asked side by side.
export function ConversationMessages({ messages }: { messages: Message[] }) {
  const [open, setOpen] = useState<OpenCitation | null>(null);

  function toggle(messageId: string, index: number) {
    setOpen((current) =>
      current?.messageId === messageId && current.index === index ? null : { messageId, index },
    );
  }

  return (
    <ol className="flex flex-col gap-6">
      {messages.map((message) => (
        <MessageItem
          key={message.id}
          message={message}
          openIndex={open?.messageId === message.id ? open.index : null}
          onToggle={(index) => toggle(message.id, index)}
        />
      ))}
    </ol>
  );
}

type MessageItemProps = { message: Message; openIndex: number | null; onToggle: (index: number) => void };

function MessageItem({ message, openIndex, onToggle }: MessageItemProps) {
  const t = useTranslations("conversations.detail");
  const tc = useTranslations("citations");
  const opened = openIndex === null ? undefined : message.citations[openIndex];

  return (
    <li className="flex flex-col gap-2.5">
      <CustomerBubble>{message.question}</CustomerBubble>
      <div className="flex flex-col gap-2">
        <BotBubble tone={message.answerable ? "answer" : "refusal"}>
          <p>{message.answer}</p>
          {message.citations.length > 0 && (
            <ul aria-label={t("sources")} className="flex flex-wrap gap-1.5">
              {message.citations.map((citation, index) => {
                const label = locationLabel(citation.location);
                return (
                  <li key={citation.chunk_id} className="max-w-full">
                    <SourceChip
                      file={citation.source_name}
                      location={label ? tc(`short.${label.key}`, label.values) : undefined}
                      active={openIndex === index}
                      onClick={() => onToggle(index)}
                    />
                  </li>
                );
              })}
            </ul>
          )}
        </BotBubble>
        {message.refusal_kind && (
          <p className="flex items-start gap-2 text-label">
            <span
              aria-hidden
              className={cx(
                "mt-1.5 size-2 shrink-0 rounded-full",
                message.refusal_kind === "off_topic" ? "bg-neutral" : "bg-warning",
              )}
            />
            {t(message.refusal_kind === "off_topic" ? "offTopic" : "notDocumented")}
          </p>
        )}
        {message.uncovered && (
          <Link
            href={uncoveredHref(message.uncovered)}
            className="flex min-h-12 items-center gap-2.5 rounded-lg bg-control px-4 py-2 text-body-sm transition-colors duration-120 hover:bg-inset"
          >
            <appIcons.uncovered size={16} aria-hidden className="shrink-0" />
            <span className="min-w-0 grow">{t("uncoveredNote", { count: message.uncovered.times })}</span>
            <appIcons.send size={16} aria-hidden className="shrink-0" />
          </Link>
        )}
      </div>
      {opened && <OpenPassage citation={opened} />}
      {message.without_documents_answer && <WithoutDocuments answer={message.without_documents_answer} />}
    </li>
  );
}

// The cited passage as it was when the answer was written, with the sentence
// the answer relies on highlighted.
function OpenPassage({ citation }: { citation: Citation }) {
  const t = useTranslations("conversations.detail");
  const tc = useTranslations("citations");
  const label = locationLabel(citation.location);
  const parts = splitAroundQuote(citation.content, citation.quote);

  return (
    <figure className="flex flex-col gap-2 rounded-lg bg-control p-4">
      <figcaption className="flex items-center gap-1.5 text-label">
        <appIcons.documents size={14} aria-hidden className="shrink-0" />
        <span className="min-w-0 wrap-anywhere">
          {label
            ? t("passageFrom", { file: citation.source_name, location: tc(`long.${label.key}`, label.values) })
            : citation.source_name}
        </span>
      </figcaption>
      <CitedPassage on="control">
        {parts ? (
          <>
            {parts.before}
            <mark>{parts.quote}</mark>
            {parts.after}
          </>
        ) : (
          citation.content
        )}
      </CitedPassage>
    </figure>
  );
}

// Only the owner saw it, in Test my bot: folded, with its warning.
function WithoutDocuments({ answer }: { answer: string }) {
  const t = useTranslations("conversations.detail");
  const Chevron = appIcons.chevron;

  return (
    <details className="smooth-details group rounded-lg bg-control px-4">
      <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 text-label [&::-webkit-details-marker]:hidden">
        <span className="inline-flex items-center gap-2">
          <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />
          {t("alsoWithout")}
        </span>
        <Chevron
          size={18}
          aria-hidden
          className="shrink-0 transition-transform duration-200 motion-reduce:transition-none group-open:rotate-180"
        />
      </summary>
      <div className="flex flex-col gap-2 pt-1 pb-4">
        <BotBubble tone="invented" onGray>
          <p>{answer}</p>
        </BotBubble>
        <p className="text-caption text-fg-muted">{t("inventedHint")}</p>
      </div>
    </details>
  );
}

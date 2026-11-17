"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { appIcons, BotBubble, Button, CustomerBubble, SourceChip } from "@/components/ui";
import { cx } from "@/lib/cx";
import { locationLabel } from "@/utils/citations.helpers";
import { canRetry } from "./chat.helpers";
import type {
  AnswerMode,
  AskError,
  ChatAnswer,
  ChatNamespace,
  ChatTextValues,
  ChatTurn,
  SourcesSelection,
} from "./chat.types";

type Texts = {
  /** Where the texts are: Test my bot speaks to the owner, the demo to a visitor. */
  namespace: ChatNamespace;
  values?: ChatTextValues;
};

type ChatTurnViewProps<A extends ChatAnswer> = Texts & {
  turn: ChatTurn<A>;
  /** What the sources panel shows, to mark the open source. */
  selection: SourcesSelection | null;
  /** A passage, by its index among those found; null for all of them. */
  onShowSources: (open: number | null) => void;
  onRetry: () => void;
  /** Wraps the answer with documents: Test my bot's side by side. */
  renderAnswer?: (answer: A, mode: AnswerMode, withDocuments: ReactNode) => ReactNode;
  /** Under the answer: Test my bot's latency, tokens and cost. */
  renderUsage?: (answer: A) => ReactNode;
  /** Beside "See passages found" under a "not in the documents" refusal. */
  gapAction?: ReactNode;
  /** An off-topic refusal also offers the passages found (Test my bot). */
  offersPassagesWhenOffTopic?: boolean;
};

// One question and what became of it: searching, the answer, or the error.
export function ChatTurnView<A extends ChatAnswer>({
  namespace,
  values,
  turn,
  selection,
  onShowSources,
  onRetry,
  renderAnswer,
  ...answerOptions
}: ChatTurnViewProps<A>) {
  const isShown = selection?.turnId === turn.id;
  let answer: ReactNode = null;
  if (turn.status === "answered") {
    const withDocuments = (
      <WithDocuments
        namespace={namespace}
        values={values}
        answer={turn.answer}
        isShown={isShown}
        open={selection?.open ?? null}
        onShowSources={onShowSources}
        {...answerOptions}
      />
    );
    answer = renderAnswer ? renderAnswer(turn.answer, turn.mode, withDocuments) : withDocuments;
  }
  return (
    <div className="flex flex-col gap-2.5">
      <CustomerBubble>{turn.question}</CustomerBubble>
      {turn.status === "pending" && <Searching namespace={namespace} values={values} />}
      {answer}
      {turn.status === "failed" &&
        (turn.error === "spamBlocked" ? (
          <NotSent namespace={namespace} values={values} />
        ) : (
          <Failure namespace={namespace} values={values} error={turn.error} onRetry={onRetry} />
        ))}
    </div>
  );
}

// A question the spam guard turned away (design 2e): no reply and nothing to
// retry. The pause card, in place of the question box, says until when.
function NotSent({ namespace, values }: Texts) {
  const t = useTranslations(`${namespace}.chat`);
  return <p className="self-end text-caption text-fg-muted">{t("notSent", values)}</p>;
}

function Searching({ namespace, values }: Texts) {
  const t = useTranslations(`${namespace}.chat`);
  return (
    <div role="status">
      <BotBubble>
        <span className="flex items-center gap-2.5 text-fg-muted">
          <span aria-hidden className="flex gap-1">
            {[0, 1, 2].map((dot) => (
              <span key={dot} className="size-1.5 rounded-full bg-neutral motion-safe:animate-pulse" />
            ))}
          </span>
          {t("searching", values)}
        </span>
      </BotBubble>
    </div>
  );
}

type WithDocumentsProps<A extends ChatAnswer> = Texts & {
  answer: A;
  /** The sources panel shows this question. */
  isShown: boolean;
  open: number | null;
  onShowSources: (open: number | null) => void;
  renderUsage?: (answer: A) => ReactNode;
  gapAction?: ReactNode;
  offersPassagesWhenOffTopic?: boolean;
};

// The answer with a chip per cited source, which opens its passage in the
// sources panel; or the refusal, with its hint and what Askit found.
function WithDocuments<A extends ChatAnswer>({
  namespace,
  values,
  answer,
  isShown,
  open,
  onShowSources,
  renderUsage,
  gapAction,
  offersPassagesWhenOffTopic = false,
}: WithDocumentsProps<A>) {
  const t = useTranslations(`${namespace}.chat`);
  const tc = useTranslations("citations");
  // Each chip keeps its passage's place among all those found: the panel lists them all.
  const cited = answer.passages.flatMap((passage, index) => (passage.cited ? [{ passage, index }] : []));
  const isEveryPassageShown = isShown && open === null;
  const isOffTopic = answer.refusal_kind === "off_topic";
  const offersPassages = !answer.answerable && (!isOffTopic || offersPassagesWhenOffTopic);

  return (
    <div className="flex flex-col gap-2">
      <BotBubble tone={answer.answerable ? "answer" : "refusal"}>
        <p>{answer.answer}</p>
        {cited.length > 0 && (
          <ul aria-label={t("sources", values)} className="flex flex-wrap gap-1.5">
            {cited.map(({ passage, index }) => {
              const label = locationLabel(passage.location);
              return (
                <li key={passage.chunk_id} className="max-w-full">
                  <SourceChip
                    file={passage.source_name}
                    location={label ? tc(`short.${label.key}`, label.values) : undefined}
                    active={isShown && open === index}
                    onClick={() => onShowSources(index)}
                  />
                </li>
              );
            })}
          </ul>
        )}
      </BotBubble>
      {!answer.answerable && (
        <p className="flex items-start gap-2 text-label">
          <span
            aria-hidden
            className={cx("mt-1.5 size-2 shrink-0 rounded-full", isOffTopic ? "bg-neutral" : "bg-warning")}
          />
          {t(isOffTopic ? "offTopicHint" : "refusalHint", values)}
        </p>
      )}
      {renderUsage?.(answer)}
      {offersPassages && (
        <div className="flex flex-wrap gap-1.5">
          <Button
            variant={isEveryPassageShown ? "primary" : "secondary"}
            icon={appIcons.search}
            aria-pressed={isEveryPassageShown}
            onClick={() => onShowSources(null)}
          >
            {t("seePassages", values)}
          </Button>
          {/* Nothing to add to the documents for a question about something else. */}
          {!isOffTopic && gapAction}
        </div>
      )}
    </div>
  );
}

function Failure({
  namespace,
  values,
  error,
  onRetry,
}: Texts & {
  error: AskError;
  onRetry: () => void;
}) {
  const t = useTranslations(`${namespace}.errors`);
  return (
    <div
      role="alert"
      className="flex flex-wrap items-center justify-between gap-3 rounded-md border-l-3 border-danger bg-control px-4 py-3"
    >
      <div className="flex min-w-0 flex-1 basis-60 flex-col gap-1 text-body-sm">
        <p className="font-medium">{t("title", values)}</p>
        <p>{t(error, values)}</p>
      </div>
      {canRetry(error) && (
        <Button icon={appIcons.replace} onClick={onRetry}>
          {t("retry", values)}
        </Button>
      )}
    </div>
  );
}

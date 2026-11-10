"use client";

import { useTranslations } from "next-intl";
import {
  appIcons,
  BotBubble,
  Button,
  buttonStyles,
  CustomerBubble,
  SourceChip,
} from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { locationLabel } from "@/utils/citations.helpers";
import type {
  AnswerMode,
  AskError,
  ChatTurn,
  SourcesSelection,
  TestAnswer,
} from "../test-bot.types";
import { AnswerUsage } from "./AnswerUsage";

type ChatTurnViewProps = {
  turn: ChatTurn;
  /** What the sources panel shows, to mark the open source. */
  selection: SourcesSelection | null;
  /** A passage, by its index among those found; null for all of them. */
  onShowSources: (open: number | null) => void;
  onRetry: () => void;
};

// One question and what became of it: searching, the answer, or the error.
export function ChatTurnView({ turn, selection, onShowSources, onRetry }: ChatTurnViewProps) {
  const isShown = selection?.turnId === turn.id;
  return (
    <div className="flex flex-col gap-2.5">
      <CustomerBubble>{turn.question}</CustomerBubble>
      {turn.status === "pending" && <Searching />}
      {turn.status === "answered" && (
        <Answer
          answer={turn.answer}
          mode={turn.mode}
          isShown={isShown}
          open={selection?.open ?? null}
          onShowSources={onShowSources}
        />
      )}
      {turn.status === "failed" && <Failure error={turn.error} onRetry={onRetry} />}
    </div>
  );
}

function Searching() {
  const t = useTranslations("testBot.chat");
  return (
    <div role="status">
      <BotBubble>
        <span className="flex items-center gap-2.5 text-fg-muted">
          <span aria-hidden className="flex gap-1">
            {[0, 1, 2].map((dot) => (
              <span key={dot} className="size-1.5 rounded-full bg-neutral motion-safe:animate-pulse" />
            ))}
          </span>
          {t("searching")}
        </span>
      </BotBubble>
    </div>
  );
}

const COLUMN_LABEL = "flex items-center gap-1.5 text-caption text-fg-muted";

type SourcesProps = {
  /** The sources panel shows this question. */
  isShown: boolean;
  open: number | null;
  onShowSources: (open: number | null) => void;
};

type AnswerProps = SourcesProps & { answer: TestAnswer; mode: AnswerMode };

// The answer as it was asked: with documents, or side by side with what the
// model makes up without them (design 2b; two columns from tablet up).
function Answer({ answer, mode, ...sources }: AnswerProps) {
  const t = useTranslations("testBot.chat");
  const withDocuments = <WithDocuments answer={answer} {...sources} />;
  if (mode === "documents") return withDocuments;

  return (
    <div className="grid items-start gap-x-3 gap-y-5 sm:grid-cols-2">
      <div className="flex min-w-0 flex-col gap-2">
        <span className={COLUMN_LABEL}>
          <appIcons.documents size={14} aria-hidden />
          {t("withDocuments")}
        </span>
        {withDocuments}
      </div>
      <WithoutDocuments result={answer.without_documents} />
    </div>
  );
}

// The answer with a chip per cited source, which opens its passage in the
// sources panel, and what it took; or the refusal, with what Askit found and
// where to add what's missing.
function WithDocuments({ answer, isShown, open, onShowSources }: SourcesProps & { answer: TestAnswer }) {
  const t = useTranslations("testBot");
  const tc = useTranslations("citations");
  // Each chip keeps its passage's place among all those found: the panel lists them all.
  const cited = answer.passages.flatMap((passage, index) => (passage.cited ? [{ passage, index }] : []));
  const isEveryPassageShown = isShown && open === null;
  const isOffTopic = answer.refusal_kind === "off_topic";

  return (
    <div className="flex flex-col gap-2">
      <BotBubble tone={answer.answerable ? "answer" : "refusal"}>
        <p>{answer.answer}</p>
        {cited.length > 0 && (
          <ul aria-label={t("chat.sources")} className="flex flex-wrap gap-1.5">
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
          {t(isOffTopic ? "chat.offTopicHint" : "chat.refusalHint")}
        </p>
      )}
      <AnswerUsage usage={answer.usage} />
      {!answer.answerable && (
        <div className="flex flex-wrap gap-1.5">
          <Button
            variant={isEveryPassageShown ? "primary" : "secondary"}
            icon={appIcons.search}
            aria-pressed={isEveryPassageShown}
            onClick={() => onShowSources(null)}
          >
            {t("chat.seePassages")}
          </Button>
          {/* Nothing to add to the documents for a question about something else. */}
          {!isOffTopic && (
            <Link href="/documents" className={buttonStyles({ variant: "secondary" })}>
              <appIcons.documents size={16} aria-hidden />
              {t("chat.goToDocuments")}
            </Link>
          )}
        </div>
      )}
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

function Failure({ error, onRetry }: { error: AskError; onRetry: () => void }) {
  const t = useTranslations("testBot.errors");
  return (
    <div
      role="alert"
      className="flex flex-wrap items-center justify-between gap-3 rounded-md border-l-3 border-danger bg-control px-4 py-3"
    >
      <div className="flex min-w-0 flex-1 basis-60 flex-col gap-1 text-body-sm">
        <p className="font-medium">{t("title")}</p>
        <p>{t(error)}</p>
      </div>
      {/* A signed-out owner has to reload and sign in: trying again can't help. */}
      {error !== "signedOut" && (
        <Button icon={appIcons.replace} onClick={onRetry}>
          {t("retry")}
        </Button>
      )}
    </div>
  );
}

"use client";

import { useTranslations } from "next-intl";
import { appIcons, BotBubble, Button, CustomerBubble, SourceChip } from "@/components/ui";
import { locationLabel } from "../test-bot.helpers";
import type { AskError, ChatTurn, TestAnswer } from "../test-bot.types";

// One question and what became of it: searching, the answer, or the error.
export function ChatTurnView({ turn, onRetry }: { turn: ChatTurn; onRetry: () => void }) {
  return (
    <div className="flex flex-col gap-2.5">
      <CustomerBubble>{turn.question}</CustomerBubble>
      {turn.status === "pending" && <Searching />}
      {turn.status === "answered" && <Answer answer={turn.answer} />}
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

// The answer with its sources as chips (the panel that opens them comes in
// 5d2), or the refusal with what the owner can do about it.
function Answer({ answer }: { answer: TestAnswer }) {
  const t = useTranslations("testBot");
  const cited = answer.passages.filter((passage) => passage.cited);

  return (
    <div className="flex flex-col gap-2">
      <BotBubble tone={answer.answerable ? "answer" : "refusal"}>
        <p>{answer.answer}</p>
        {cited.length > 0 && (
          <ul aria-label={t("chat.sources")} className="flex flex-wrap gap-1.5">
            {cited.map((passage) => {
              const label = locationLabel(passage.location);
              return (
                <li key={passage.chunk_id} className="max-w-full">
                  <SourceChip
                    file={passage.source_name}
                    location={label ? t(`location.${label.key}`, label.values) : undefined}
                  />
                </li>
              );
            })}
          </ul>
        )}
      </BotBubble>
      {!answer.answerable && (
        <p className="flex items-start gap-2 text-label">
          <span aria-hidden className="mt-1.5 size-2 shrink-0 rounded-full bg-warning" />
          {t("chat.refusalHint")}
        </p>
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

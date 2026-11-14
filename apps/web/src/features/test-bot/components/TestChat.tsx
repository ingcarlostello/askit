"use client";

import { useTranslations } from "next-intl";
import { Suspense, useState } from "react";
import { ChatColumns } from "@/components/chat/ChatColumns";
import { ChatComposer } from "@/components/chat/ChatComposer";
import { LimitReached, QuestionsLeft } from "@/components/chat/ChatQuota";
import { ChatSuggestions, ChatSuggestionsSkeleton } from "@/components/chat/ChatSuggestions";
import { ChatTurnView } from "@/components/chat/ChatTurnView";
import type { AnswerMode, ChatQuota, ChatTextValues } from "@/components/chat/chat.types";
import { SourcesAside } from "@/components/chat/SourcesAside";
import { SourcesSheet } from "@/components/chat/SourcesSheet";
import { useChat } from "@/components/chat/use-chat";
import { useChatFocus } from "@/components/chat/use-chat-focus";
import { useDailyQuota } from "@/components/chat/use-daily-quota";
import { useFollowLatestTurn } from "@/components/chat/use-follow-latest-turn";
import { appIcons, buttonStyles, Card, IconButton, SegmentedControl } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { askTestQuestionAction } from "../actions/ask-test-question.action";
import { AnswerUsage } from "./AnswerUsage";
import { SideBySide } from "./SideBySide";

// The shared chat's texts for the owner.
const NAMESPACE = "testBot";

// Test my bot (design 2b): the owner asks the way a customer would, typing or
// with a suggested question, and each source opens its passage beside the
// chat, or in a sheet below desktop. Each visit starts a new chat; earlier
// ones are in Conversations. Up to the day's limit (plan, 10.3): then the
// chat can still be read, and its card leads to Documents (design 2d).
export function TestChat({
  readyDocuments,
  suggestions,
  quota: loadedQuota,
  timeZone,
  business,
}: {
  readyDocuments: number;
  // Started by the page and not awaited, so the chat doesn't wait for them.
  suggestions: Promise<string[]>;
  // Today's questions when the page loaded, or null if they couldn't be read;
  // each answer brings them up to date.
  quota: ChatQuota | null;
  timeZone: string;
  // The business's name, for the off-topic hint.
  business: string;
}) {
  const t = useTranslations("testBot.chat");
  const tQuota = useTranslations("testBot.quota");
  const { quota, update, canAsk, resetTime } = useDailyQuota(loadedQuota, timeZone);
  const chat = useChat(async (input) => {
    const result = await askTestQuestionAction(input);
    update(result);
    return result;
  });
  const { turns, isPending } = chat;
  const hasAnswers = turns.length > 0;
  const values: ChatTextValues = { business };
  const { composerRef, panelRef, isSheetOpen, thenFocusComposer, openSources, closeSheet } =
    useChatFocus(chat);
  const logRef = useFollowLatestTurn(turns);
  // For the next questions: each answer keeps the mode it was asked in.
  const [mode, setMode] = useState<AnswerMode>("documents");

  const ask = thenFocusComposer((question: string) => chat.ask(question, mode));
  // Under a "not in the documents" refusal: where to add what's missing.
  const goToDocuments = (
    <Link href="/documents" className={buttonStyles({ variant: "secondary" })}>
      <appIcons.documents size={16} aria-hidden />
      {t("goToDocuments")}
    </Link>
  );

  return (
    <>
      <ChatColumns
        chat={
          <Card aria-labelledby="test-chat-title" className="flex flex-col gap-5">
            <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-3">
              <div className="flex min-w-0 grow basis-55 flex-col gap-1">
                <h2 id="test-chat-title" className="text-card-title">
                  {t("title")}
                </h2>
                <p className="text-caption text-fg-muted">{t("subtitle")}</p>
              </div>
              <div className="flex items-center gap-2">
                <SegmentedControl
                  label={t("mode")}
                  options={[
                    { value: "documents", label: t("modeDocuments") },
                    { value: "side_by_side", label: t("modeSideBySide") },
                  ]}
                  value={mode}
                  onValueChange={setMode}
                />
                <IconButton
                  icon={appIcons.newChat}
                  label={t("newChat")}
                  size={44}
                  onClick={thenFocusComposer(chat.newChat)}
                  disabled={isPending || !hasAnswers}
                />
              </div>
            </div>
            {!hasAnswers ? (
              <div className="flex flex-col items-center gap-3 rounded-lg bg-control px-5 py-6 text-center">
                <span aria-hidden className="grid size-11 place-items-center rounded-full bg-raised">
                  <appIcons.test size={18} />
                </span>
                <p className="text-card-title">{t("introTitle")}</p>
                <p className="max-w-110 text-body-sm text-fg-muted">
                  {t("introDetail", { count: readyDocuments })}
                </p>
                {canAsk && (
                  <Suspense fallback={<ChatSuggestionsSkeleton />}>
                    <ChatSuggestions
                      namespace={NAMESPACE}
                      suggestions={suggestions}
                      turns={turns}
                      layout="wrap"
                      isPending={isPending}
                      onAsk={ask}
                    />
                  </Suspense>
                )}
              </div>
            ) : (
              <div
                ref={logRef}
                role="log"
                aria-label={t("log")}
                // Taller bottom margin below desktop: the menu bar sits over the page's foot.
                className="flex flex-col gap-6 *:scroll-mt-4 *:scroll-mb-72 lg:*:scroll-mb-52"
              >
                {turns.map((turn) => (
                  <ChatTurnView
                    key={turn.id}
                    namespace={NAMESPACE}
                    values={values}
                    turn={turn}
                    selection={chat.selection}
                    onShowSources={(open) => openSources(turn.id, open)}
                    onRetry={thenFocusComposer(() => chat.retry(turn.id))}
                    renderAnswer={(answer, answerMode, withDocuments) =>
                      answerMode === "documents" ? (
                        withDocuments
                      ) : (
                        <SideBySide
                          withDocuments={withDocuments}
                          withoutDocuments={answer.without_documents}
                        />
                      )
                    }
                    renderUsage={(answer) => <AnswerUsage usage={answer.usage} />}
                    gapAction={goToDocuments}
                    offersPassagesWhenOffTopic
                  />
                ))}
              </div>
            )}
            <div className="flex flex-col gap-2.5 border-t border-separator pt-4">
              {canAsk ? (
                <>
                  {hasAnswers && (
                    <Suspense fallback={null}>
                      <ChatSuggestions
                        namespace={NAMESPACE}
                        suggestions={suggestions}
                        turns={turns}
                        layout="row"
                        isPending={isPending}
                        onAsk={ask}
                      />
                    </Suspense>
                  )}
                  <ChatComposer
                    namespace={NAMESPACE}
                    inputRef={composerRef}
                    isPending={isPending}
                    onAsk={ask}
                  />
                  {quota && <QuestionsLeft namespace={NAMESPACE} quota={quota} resetTime={resetTime} />}
                </>
              ) : (
                quota && (
                  <LimitReached
                    namespace={NAMESPACE}
                    quota={quota}
                    resetTime={resetTime}
                    hasAnswers={hasAnswers}
                    action={
                      <Link href="/documents" className={buttonStyles({ variant: "secondary", on: "inset" })}>
                        <appIcons.documents size={16} aria-hidden />
                        {tQuota("limitAction")}
                      </Link>
                    }
                  />
                )
              )}
            </div>
          </Card>
        }
        sources={
          <SourcesAside
            namespace={NAMESPACE}
            view={chat.sources}
            onToggle={chat.togglePassage}
            panelRef={panelRef}
          />
        }
      />
      <SourcesSheet
        namespace={NAMESPACE}
        open={isSheetOpen}
        view={chat.sources}
        onToggle={chat.togglePassage}
        onClose={closeSheet}
      />
    </>
  );
}

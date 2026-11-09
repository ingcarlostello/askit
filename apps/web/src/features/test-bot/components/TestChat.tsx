"use client";

import { useTranslations } from "next-intl";
import { Suspense, useRef, useState } from "react";
import { flushSync } from "react-dom";
import { appIcons, Card, IconButton, SegmentedControl } from "@/components/ui";
import { useTestChat } from "../hooks/use-test-chat";
import { DESKTOP_MEDIA_QUERY } from "../test-bot.constants";
import type { AnswerMode } from "../test-bot.types";
import { ChatComposer } from "./ChatComposer";
import { ChatSuggestions, ChatSuggestionsSkeleton } from "./ChatSuggestions";
import { ChatTurnView } from "./ChatTurnView";
import { SourcesAside } from "./SourcesAside";
import { SourcesSheet } from "./SourcesSheet";
import { TestBotColumns } from "./TestBotColumns";

// Test my bot (design 2b): the owner asks the way a customer would, typing or
// with a suggested question, and each source opens its passage beside the
// chat, or in a sheet below desktop. Each visit starts a new chat; earlier
// ones are in Conversations.
export function TestChat({
  readyDocuments,
  suggestions,
}: {
  readyDocuments: number;
  // Started by the page and not awaited, so the chat doesn't wait for them.
  suggestions: Promise<string[]>;
}) {
  const t = useTranslations("testBot.chat");
  const chat = useTestChat();
  const { turns, isPending } = chat;
  const composer = useRef<HTMLInputElement>(null);
  const panel = useRef<HTMLElement>(null);
  const [isSheetOpen, setSheetOpen] = useState(false);
  // For the next questions: each answer keeps the mode it was asked in.
  const [mode, setMode] = useState<AnswerMode>("documents");

  // Sending, trying again and starting over each disable or remove the button
  // that had the focus, so it goes back to the question box instead of the page.
  function thenFocusComposer<Args extends unknown[]>(action: (...args: Args) => void) {
    return (...args: Args) => {
      action(...args);
      composer.current?.focus();
    };
  }

  function openSources(turnId: string, open: number | null) {
    if (!window.matchMedia(DESKTOP_MEDIA_QUERY).matches) {
      chat.showSources(turnId, open);
      setSheetOpen(true);
      return;
    }
    // Rendered at once, so the focus can move to what just opened beside the chat.
    flushSync(() => chat.showSources(turnId, open));
    const opened = panel.current?.querySelector<HTMLElement>('[aria-expanded="true"]');
    (opened ?? panel.current)?.focus();
  }

  function closeSheet() {
    setSheetOpen(false);
    chat.closeSources();
  }

  const ask = thenFocusComposer((question: string) => chat.ask(question, mode));

  return (
    <>
      <TestBotColumns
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
                  disabled={isPending || turns.length === 0}
                />
              </div>
            </div>
            {turns.length === 0 ? (
              <div className="flex flex-col items-center gap-3 rounded-lg bg-control px-5 py-6 text-center">
                <span aria-hidden className="grid size-11 place-items-center rounded-full bg-raised">
                  <appIcons.test size={18} />
                </span>
                <p className="text-card-title">{t("introTitle")}</p>
                <p className="max-w-110 text-body-sm text-fg-muted">
                  {t("introDetail", { count: readyDocuments })}
                </p>
                <Suspense fallback={<ChatSuggestionsSkeleton />}>
                  <ChatSuggestions
                    suggestions={suggestions}
                    turns={turns}
                    layout="wrap"
                    isPending={isPending}
                    onAsk={ask}
                  />
                </Suspense>
              </div>
            ) : (
              <div role="log" aria-label={t("log")} className="flex flex-col gap-6">
                {turns.map((turn) => (
                  <ChatTurnView
                    key={turn.id}
                    turn={turn}
                    selection={chat.selection}
                    onShowSources={(open) => openSources(turn.id, open)}
                    onRetry={thenFocusComposer(() => chat.retry(turn.id))}
                  />
                ))}
              </div>
            )}
            <div className="flex flex-col gap-2.5 border-t border-separator pt-4">
              {turns.length > 0 && (
                <Suspense fallback={null}>
                  <ChatSuggestions
                    suggestions={suggestions}
                    turns={turns}
                    layout="row"
                    isPending={isPending}
                    onAsk={ask}
                  />
                </Suspense>
              )}
              <ChatComposer inputRef={composer} isPending={isPending} onAsk={ask} />
            </div>
          </Card>
        }
        sources={
          <SourcesAside view={chat.sources} onToggle={chat.togglePassage} panelRef={panel} />
        }
      />
      <SourcesSheet
        open={isSheetOpen}
        view={chat.sources}
        onToggle={chat.togglePassage}
        onClose={closeSheet}
      />
    </>
  );
}

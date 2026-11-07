"use client";

import { useTranslations } from "next-intl";
import { useRef } from "react";
import { appIcons, Card, IconButton } from "@/components/ui";
import { useTestChat } from "../hooks/use-test-chat";
import { ChatComposer } from "./ChatComposer";
import { ChatTurnView } from "./ChatTurnView";

// Test my bot's chat card (design 2b): the owner asks the way a customer
// would. Each visit starts a new chat; earlier ones are in Conversations.
export function TestChat({ readyDocuments }: { readyDocuments: number }) {
  const t = useTranslations("testBot.chat");
  const { turns, isPending, ask, retry, newChat } = useTestChat();
  const composer = useRef<HTMLInputElement>(null);

  // Sending, trying again and starting over each disable or remove the button
  // that had the focus, so it goes back to the question box instead of the page.
  function thenFocusComposer<Args extends unknown[]>(action: (...args: Args) => void) {
    return (...args: Args) => {
      action(...args);
      composer.current?.focus();
    };
  }

  return (
    <Card aria-labelledby="test-chat-title" className="flex flex-col gap-5">
      <div className="flex items-start justify-between gap-4">
        <div className="flex min-w-0 flex-col gap-1">
          <h2 id="test-chat-title" className="text-card-title">
            {t("title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("subtitle")}</p>
        </div>
        <IconButton
          icon={appIcons.newChat}
          label={t("newChat")}
          size={44}
          onClick={thenFocusComposer(newChat)}
          disabled={isPending || turns.length === 0}
        />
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
        </div>
      ) : (
        <div role="log" aria-label={t("log")} className="flex flex-col gap-6">
          {turns.map((turn) => (
            <ChatTurnView
              key={turn.id}
              turn={turn}
              onRetry={thenFocusComposer(() => retry(turn.id))}
            />
          ))}
        </div>
      )}
      <ChatComposer inputRef={composer} isPending={isPending} onAsk={thenFocusComposer(ask)} />
    </Card>
  );
}

"use client";

import { useTranslations } from "next-intl";
import { useRef, useState, type ReactNode, type RefObject } from "react";
import { closesChat } from "@/components/chat/chat.helpers";
import type { AskError, ClosingError, SpamBlocked } from "@/components/chat/chat.types";
import { ChatColumns } from "@/components/chat/ChatColumns";
import { ChatComposer } from "@/components/chat/ChatComposer";
import { ChatNoticeCard } from "@/components/chat/ChatNoticeCard";
import { ChatPause } from "@/components/chat/ChatPause";
import { ChatSuggestions } from "@/components/chat/ChatSuggestions";
import { ChatTurnView } from "@/components/chat/ChatTurnView";
import { SourcesAside } from "@/components/chat/SourcesAside";
import { SourcesSheet } from "@/components/chat/SourcesSheet";
import { useChat } from "@/components/chat/use-chat";
import { useChatFocus } from "@/components/chat/use-chat-focus";
import { useChatPause } from "@/components/chat/use-chat-pause";
import { useFollowLatestTurn } from "@/components/chat/use-follow-latest-turn";
import { useGuardLocaleSwitch } from "@/components/LocaleSwitchGuard";
import { appIcons, BotBubble, IconButton, SuggestedQuestions, type AppIconName } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import type { Result } from "@/lib/result.types";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { ContactAction } from "./ContactAction";
import { PoweredBy } from "./PoweredBy";
import { visitorCanRetry } from "./visitor.helpers";
import type { VisitorAnswer, VisitorPage } from "./visitor.types";
import { VisitorHeader } from "./VisitorHeader";

// The shared chat's texts for a business's visitors: the link's, which its
// widget's window shows too (design 2f).
const NAMESPACE = "link";

// What the card in place of the question box says once the chat closed.
const CLOSED_NOTICES = {
  unavailable: { icon: "chatOff", title: "unavailable.title", detail: "unavailable.detailMidChat" },
  sessionExpired: { icon: "paused", title: "sessionExpired.title", detail: "sessionExpired.detail" },
  siteNotAllowed: { icon: "siteOff", title: "siteNotAllowed.title", detail: "siteNotAllowed.detail" },
} as const satisfies Record<ClosingError, { icon: AppIconName; title: string; detail: string }>;

// A visitor's question as the chat sends it. The channel's server action adds
// its own: the link's address, or the widget's key and embed token.
export type VisitorQuestion = {
  question: string;
  locale: string;
  conversationId: string | null;
  visitorToken: string | null;
};
export type AskVisitorQuestion = (
  question: VisitorQuestion,
) => Promise<Result<VisitorAnswer, AskError> | SpamBlocked>;

// A widget's window (design 2f): its header stays in view as the chat
// scrolls, with its close button in place of "New chat".
type WindowFrame = {
  closeButton: ReactNode;
  // The question box, which the window focuses when the loader opens it.
  composerRef: RefObject<HTMLInputElement | null>;
  // A reply arrived, which the loader marks while the window is closed.
  onReply: () => void;
};

type VisitorChatProps = {
  page: VisitorPage;
  ask: AskVisitorQuestion;
  frame?: WindowFrame;
};

// A business's chat for its visitors, on its public link (design 2e) and in
// its widget's window (2f): anyone asks its assistant, with no account. Full
// screen on a phone and in the window; a card with the sources beside it on
// desktop, or in a sheet below it. Refusals carry no hint and no passages;
// "not in the documents" ones offer the business's channel. The visitor token
// stays in this page's memory, never in browser storage (ADR 0008).
export function VisitorChat({ page, ask, frame }: VisitorChatProps) {
  const t = useTranslations(NAMESPACE);
  const pause = useChatPause();
  // Why the chat stopped answering mid-chat, if it did.
  const [closedBy, setClosedBy] = useState<ClosingError | null>(null);
  const visitorToken = useRef<string | null>(null);
  const chat = useChat(
    async ({ question, locale, conversationId }) => {
      const result = await ask({ question, locale, conversationId, visitorToken: visitorToken.current });
      if (result.ok) {
        visitorToken.current = result.value.visitor_token;
        frame?.onReply();
      } else if (closesChat(result.error)) {
        setClosedBy(result.error);
      }
      pause.update(result);
      return result;
    },
    { passagesOnRefusal: false },
  );
  const { turns, isPending } = chat;
  const { composerRef, panelRef, isSheetOpen, thenFocusComposer, openSources, closeSheet } =
    useChatFocus(chat, frame?.composerRef);
  const logRef = useFollowLatestTurn(turns);
  const hasAnswers = turns.length > 0;
  // A new language starts the page again, without this chat: the switcher warns first.
  useGuardLocaleSwitch(hasAnswers);
  const values = { business: page.name };
  const askQuestion = thenFocusComposer((question: string) => chat.ask(question, "documents"));
  const newChat = hasAnswers && (
    <IconButton
      icon={appIcons.newChat}
      label={t("chat.newChat")}
      size={44}
      onClick={thenFocusComposer(chat.newChat)}
      disabled={isPending}
    />
  );
  const closed = closedBy === null ? null : CLOSED_NOTICES[closedBy];

  return (
    <>
      <VisitorHeader
        business={page.name}
        logo={page.logo}
        action={frame ? frame.closeButton : <span className="sm:hidden">{newChat}</span>}
        className={frame && "sticky top-0 z-10 bg-card"}
      />
      <ChatColumns
        fullScreenOnPhone
        chat={
          <section
            aria-labelledby="visitor-chat-title"
            className="flex flex-col gap-5 pt-4 max-sm:flex-1 sm:rounded-2xl sm:bg-card sm:p-5"
          >
            <div className="flex items-start justify-between gap-4 max-sm:sr-only">
              <div className="flex min-w-0 flex-col gap-1">
                <h1 id="visitor-chat-title" className="text-card-title">
                  {t("chat.title", values)}
                </h1>
                <p className="text-caption text-fg-muted">{t("chat.subtitle")}</p>
              </div>
              <span className="max-sm:hidden">{newChat}</span>
            </div>
            <div
              ref={logRef}
              role="log"
              aria-label={t("chat.log", values)}
              className={cx(
                "flex flex-col gap-6 px-4 *:scroll-mb-56 sm:px-0",
                // Below the window's header, which stays in view.
                frame ? "*:scroll-mt-20" : "*:scroll-mt-4",
              )}
            >
              {/* The greeting stays first, as in the Assistant's preview (design 2d). */}
              <div className="flex flex-col gap-3">
                <BotBubble>{page.greeting ?? t("greeting", values)}</BotBubble>
                {!hasAnswers && page.suggested_questions.length > 0 && (
                  <SuggestedQuestions
                    label={t("suggestions.label")}
                    questions={page.suggested_questions}
                    layout="wrap"
                    align="start"
                    onCard
                    disabled={isPending}
                    onAsk={askQuestion}
                  />
                )}
              </div>
              {turns.map((turn) => (
                <ChatTurnView
                  key={turn.id}
                  namespace={NAMESPACE}
                  values={values}
                  turn={turn}
                  selection={chat.selection}
                  onShowSources={(open) => openSources(turn.id, open)}
                  onRetry={thenFocusComposer(() => chat.retry(turn.id))}
                  hints={false}
                  passagesOnRefusal={false}
                  retryable={visitorCanRetry}
                  gapAction={page.contact && <ContactAction contact={page.contact} />}
                />
              ))}
            </div>
            <div className="sticky bottom-0 flex flex-col gap-2.5 border-t border-separator bg-card px-4 pt-3 pb-1 max-sm:mt-auto sm:static sm:px-0 sm:pt-4 sm:pb-0">
              {pause.isPaused ? (
                <ChatPause namespace={NAMESPACE} resumeTime={pause.resumeTime} />
              ) : closed ? (
                <ChatNoticeCard icon={closed.icon} title={t(closed.title)} detail={t(closed.detail)} />
              ) : (
                <>
                  {hasAnswers && (
                    <ChatSuggestions
                      namespace={NAMESPACE}
                      suggestions={page.suggested_questions}
                      turns={turns}
                      layout="row"
                      isPending={isPending}
                      onAsk={askQuestion}
                    />
                  )}
                  <ChatComposer
                    namespace={NAMESPACE}
                    values={values}
                    inputRef={composerRef}
                    isPending={isPending}
                    onAsk={askQuestion}
                    businessColor={page.color}
                  />
                  <p className="px-1 text-caption text-fg-muted">
                    {t.rich("notice", {
                      ...values,
                      more: (chunks) => (
                        <Link
                          href={{ pathname: LEGAL_PATHS.privacy, hash: "chats" }}
                          target="_blank"
                          className="text-fg underline underline-offset-2"
                        >
                          {chunks}
                        </Link>
                      ),
                    })}
                  </p>
                </>
              )}
              <PoweredBy className="sm:hidden" />
            </div>
          </section>
        }
        sources={
          <SourcesAside
            namespace={NAMESPACE}
            values={values}
            view={chat.sources}
            onToggle={chat.togglePassage}
            panelRef={panelRef}
          />
        }
      />
      <PoweredBy className="mt-auto py-3 max-sm:hidden" />
      <SourcesSheet
        namespace={NAMESPACE}
        values={values}
        open={isSheetOpen}
        view={chat.sources}
        onToggle={chat.togglePassage}
        onClose={closeSheet}
      />
    </>
  );
}

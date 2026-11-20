"use client";

import { useTranslations } from "next-intl";
import { useRef, useState } from "react";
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
import { appIcons, BotBubble, IconButton, SuggestedQuestions } from "@/components/ui";
import { PoweredBy } from "@/components/visitor/PoweredBy";
import { VisitorHeader } from "@/components/visitor/VisitorHeader";
import { Link } from "@/i18n/navigation";
import { LEGAL_PATHS } from "@/lib/site.constants";
import { askLinkQuestionAction } from "../actions/ask-link-question.action";
import { linkCanRetry } from "../link.helpers";
import type { LinkPage } from "../link.types";
import { ContactAction } from "./ContactAction";

// The shared chat's texts for a link's visitor.
const NAMESPACE = "link";

// A business's public link (design 2e): anyone asks its assistant, with no
// account. Full screen on a phone; a card with the sources beside it on
// desktop, or in a sheet below it. Refusals carry no hint and no passages;
// "not in the documents" ones offer the business's channel. The visitor token
// stays in this page's memory, never in browser storage (ADR 0008).
export function LinkChat({ slug, page }: { slug: string; page: LinkPage }) {
  const t = useTranslations("link");
  const pause = useChatPause();
  // The link stopped answering mid-chat: off, out of questions, or gone.
  const [isClosed, setClosed] = useState(false);
  const visitorToken = useRef<string | null>(null);
  const chat = useChat(
    async ({ question, locale, conversationId }) => {
      const result = await askLinkQuestionAction({
        slug,
        question,
        locale,
        conversationId,
        visitorToken: visitorToken.current,
      });
      if (result.ok) visitorToken.current = result.value.visitor_token;
      else if (result.error === "unavailable") setClosed(true);
      pause.update(result);
      return result;
    },
    { passagesOnRefusal: false },
  );
  const { turns, isPending } = chat;
  const { composerRef, panelRef, isSheetOpen, thenFocusComposer, openSources, closeSheet } =
    useChatFocus(chat);
  const logRef = useFollowLatestTurn(turns);
  const hasAnswers = turns.length > 0;
  // A new language starts the page again, without this chat: the switcher warns first.
  useGuardLocaleSwitch(hasAnswers);
  const values = { business: page.name };
  const ask = thenFocusComposer((question: string) => chat.ask(question, "documents"));
  const newChat = hasAnswers && (
    <IconButton
      icon={appIcons.newChat}
      label={t("chat.newChat")}
      size={44}
      onClick={thenFocusComposer(chat.newChat)}
      disabled={isPending}
    />
  );

  return (
    <>
      <VisitorHeader
        business={page.name}
        logo={page.logo}
        action={<span className="sm:hidden">{newChat}</span>}
      />
      <ChatColumns
        fullScreenOnPhone
        chat={
          <section
            aria-labelledby="link-chat-title"
            className="flex flex-col gap-5 pt-4 max-sm:flex-1 sm:rounded-2xl sm:bg-card sm:p-5"
          >
            <div className="flex items-start justify-between gap-4 max-sm:sr-only">
              <div className="flex min-w-0 flex-col gap-1">
                <h1 id="link-chat-title" className="text-card-title">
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
              className="flex flex-col gap-6 px-4 *:scroll-mt-4 *:scroll-mb-56 sm:px-0"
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
                    onAsk={ask}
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
                  retryable={linkCanRetry}
                  gapAction={page.contact && <ContactAction contact={page.contact} />}
                />
              ))}
            </div>
            <div className="sticky bottom-0 flex flex-col gap-2.5 border-t border-separator bg-card px-4 pt-3 pb-1 max-sm:mt-auto sm:static sm:px-0 sm:pt-4 sm:pb-0">
              {pause.isPaused ? (
                <ChatPause namespace={NAMESPACE} resumeTime={pause.resumeTime} />
              ) : isClosed ? (
                <ChatNoticeCard
                  icon="chatOff"
                  title={t("unavailable.title")}
                  detail={t("unavailable.detailMidChat")}
                />
              ) : (
                <>
                  {hasAnswers && (
                    <ChatSuggestions
                      namespace={NAMESPACE}
                      suggestions={page.suggested_questions}
                      turns={turns}
                      layout="row"
                      isPending={isPending}
                      onAsk={ask}
                    />
                  )}
                  <ChatComposer
                    namespace={NAMESPACE}
                    values={values}
                    inputRef={composerRef}
                    isPending={isPending}
                    onAsk={ask}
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

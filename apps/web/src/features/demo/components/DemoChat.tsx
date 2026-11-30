"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import { ChatColumns } from "@/components/chat/ChatColumns";
import { ChatComposer } from "@/components/chat/ChatComposer";
import { ChatPause } from "@/components/chat/ChatPause";
import { LimitReached, QuestionsLeft } from "@/components/chat/ChatQuota";
import { ChatSuggestions } from "@/components/chat/ChatSuggestions";
import { ChatTurnView } from "@/components/chat/ChatTurnView";
import type { ChatTextValues } from "@/components/chat/chat.types";
import { SourcesAside } from "@/components/chat/SourcesAside";
import { SourcesSheet } from "@/components/chat/SourcesSheet";
import { useChat } from "@/components/chat/use-chat";
import { useChatFocus } from "@/components/chat/use-chat-focus";
import { useChatPause } from "@/components/chat/use-chat-pause";
import { useDailyQuota } from "@/components/chat/use-daily-quota";
import { useFollowLatestTurn } from "@/components/chat/use-follow-latest-turn";
import { useGuardLocaleSwitch } from "@/components/LocaleSwitchGuard";
import { appIcons, buttonStyles, Card, IconButton } from "@/components/ui";
import { PRO_PATH } from "@/features/billing/billing.constants";
import type { DashboardEntry } from "@/features/billing/billing.types";
import { Link, usePathname, useRouter } from "@/i18n/navigation";
import { askDemoQuestionAction } from "../actions/ask-demo-question.action";
import type { DemoBusiness, DemoQuota } from "../demo.types";
import { BusinessAvatar } from "./BusinessAvatar";

// The shared chat's texts for a visitor.
const NAMESPACE = "demo";

type DemoChatProps = {
  business: DemoBusiness;
  // Today's questions when the page loaded; each answer brings them up to date.
  quota: DemoQuota;
  timeZone: string;
  // One of its suggested questions, picked on the businesses' page.
  initialQuestion?: string;
  // Where the day's limit leads (design 2g): Pro, or the account's dashboard.
  entry: DashboardEntry;
};

// The demo (design 2c): a signed-up visitor asks a fictional business the way
// a customer would, up to the day's limit, and each source opens its passage
// beside the chat, or in a sheet below desktop. Without what only an owner
// sees in Test my bot: relevance, cost, side by side and "Go to Documents".
// Too many messages in a row pause it for a while (design 2e).
export function DemoChat({ business, quota: loadedQuota, timeZone, initialQuestion, entry }: DemoChatProps) {
  const t = useTranslations("demo");
  const { quota, update, canAsk, resetTime } = useDailyQuota(loadedQuota, timeZone);
  const pause = useChatPause(timeZone);
  const chat = useChat(async ({ question, locale, conversationId }) => {
    const result = await askDemoQuestionAction({ business: business.slug, question, locale, conversationId });
    update(result);
    pause.update(result);
    return result;
  });
  const { turns, isPending } = chat;
  const { composerRef, panelRef, isSheetOpen, thenFocusComposer, openSources, closeSheet } =
    useChatFocus(chat);
  const logRef = useFollowLatestTurn(turns);
  const hasAnswers = turns.length > 0;
  // A new language starts the page again, without this chat: the switcher warns first.
  useGuardLocaleSwitch(hasAnswers);
  const values: ChatTextValues = {
    business: business.name,
    documentsLanguage: business.documentsLanguage,
  };
  const ask = thenFocusComposer((question: string) => chat.ask(question, "documents"));
  const router = useRouter();
  const pathname = usePathname();
  const hasAskedInitial = useRef(false);

  // A question picked on the businesses' page is asked on arrival (design
  // 2c). An effect, since sending is the browser's job. Once: it also leaves
  // the URL, so a reload doesn't spend another question.
  useEffect(() => {
    if (!initialQuestion || hasAskedInitial.current) return;
    hasAskedInitial.current = true;
    router.replace(pathname);
    if (canAsk) ask(initialQuestion);
  }, [initialQuestion, canAsk, ask, router, pathname]);

  return (
    <>
      <ChatColumns
        chat={
          <Card aria-labelledby="demo-chat-title" className="flex flex-col gap-5">
            <div className="flex items-start justify-between gap-4">
              <div className="flex min-w-0 flex-col gap-1">
                <h2 id="demo-chat-title" className="text-card-title">
                  {t("chat.title", values)}
                </h2>
                <p className="text-caption text-fg-muted">{business.description}</p>
              </div>
              {hasAnswers && (
                <IconButton
                  icon={appIcons.newChat}
                  label={t("chat.newChat")}
                  size={44}
                  onClick={thenFocusComposer(chat.newChat)}
                  disabled={isPending}
                />
              )}
            </div>
            {!hasAnswers ? (
              <div className="flex flex-col items-center gap-3 rounded-lg bg-control px-5 py-7 text-center">
                <BusinessAvatar
                  business={business.slug}
                  initials={business.initials}
                  className="size-12 text-body-sm"
                />
                <p className="text-card-title">{business.greeting}</p>
                <p className="max-w-115 text-body-sm text-fg-muted">{business.welcome}</p>
                {canAsk && (
                  <ChatSuggestions
                    namespace={NAMESPACE}
                    suggestions={business.suggestions}
                    turns={turns}
                    layout="wrap"
                    isPending={isPending}
                    onAsk={ask}
                  />
                )}
              </div>
            ) : (
              <div
                ref={logRef}
                role="log"
                aria-label={t("chat.log", values)}
                className="flex flex-col gap-6 *:scroll-mt-4 *:scroll-mb-56"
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
                  />
                ))}
              </div>
            )}
            <div className="flex flex-col gap-2.5 border-t border-separator pt-4">
              {pause.isPaused ? (
                <ChatPause namespace={NAMESPACE} resumeTime={pause.resumeTime} />
              ) : canAsk ? (
                <>
                  {hasAnswers && (
                    <ChatSuggestions
                      namespace={NAMESPACE}
                      suggestions={business.suggestions}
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
                      entry.kind === "create" ? (
                        <Link href={PRO_PATH} className={buttonStyles()}>
                          {t("quota.limitAction")}
                          <appIcons.send size={16} aria-hidden />
                        </Link>
                      ) : (
                        <Link href={entry.href} className={buttonStyles({ variant: "secondary", on: "inset" })}>
                          {t("quota.limitDashboard")}
                        </Link>
                      )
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
            values={values}
            view={chat.sources}
            onToggle={chat.togglePassage}
            panelRef={panelRef}
          />
        }
      />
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

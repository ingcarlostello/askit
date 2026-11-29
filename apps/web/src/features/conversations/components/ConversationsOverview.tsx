import { getTranslations } from "next-intl/server";
import { Suspense } from "react";
import { LoadError } from "@/components/LoadError";
import { appIcons, buttonStyles, Card, EmptyState } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { groupByDay, listHref } from "../conversations.helpers";
import {
  chosenConversationSchema,
  conversationFiltersSchema,
  conversationsCursorSchema,
} from "../conversations.schemas";
import { listConversations } from "../conversations.service";
import { ConversationDetail } from "./ConversationDetail";
import { ConversationDetailSkeleton } from "./ConversationDetailSkeleton";
import { ConversationFilters } from "./ConversationFilters";
import { ConversationList } from "./ConversationList";
import { ConversationsTitle } from "./ConversationsTitle";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

// The page (design 2b), read with the owner's session. From tablet up, the
// list and, beside it, the conversation the URL names, or else the newest.
// On a phone the list, or the chosen conversation on its own with a way back.
// The list comes 50 at a time; the URL keeps the page past the first.
export async function ConversationsOverview({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const filters = conversationFiltersSchema.parse(params);
  const query = { ...filters, before: conversationsCursorSchema.parse(params.before) };
  const chosenId = chosenConversationSchema.parse(params.conversation);
  const [result, timeZone, t] = await Promise.all([
    listConversations(query),
    getOwnerTimeZone(),
    getTranslations("conversations"),
  ]);
  if (!result.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <ConversationsTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  const { conversations, next_cursor: nextCursor } = result.value;
  const isFiltered = filters.channel !== undefined || filters.answer !== undefined;
  const isFirstPage = query.before === undefined;
  const shownId = chosenId ?? conversations[0]?.id;
  const pageLink = cx(buttonStyles({ variant: "secondary" }), "self-center");

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <ConversationsTitle className={chosenId && "hidden sm:block"} />
      {chosenId && (
        <Link
          href={listHref(query)}
          aria-label={t("detail.back")}
          className={cx(buttonStyles({ variant: "secondary" }), "self-start sm:hidden")}
        >
          <appIcons.back size={18} aria-hidden />
          {t("title")}
        </Link>
      )}
      <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-start sm:gap-4">
        <div className={cx("min-w-0 sm:grow-5 sm:basis-75", chosenId && "hidden sm:block")}>
          <Card aria-labelledby="conversations-list-title" className="flex flex-col gap-4">
            <div className="flex flex-col gap-1">
              <h2 id="conversations-list-title" className="text-card-title">
                {t("list.title")}
              </h2>
              <p className="text-caption text-fg-muted">{t("list.subtitle")}</p>
            </div>
            {conversations.length === 0 && !isFiltered && isFirstPage ? (
              <EmptyState
                message={t("empty.title")}
                detail={t("empty.detail")}
                action={
                  <Link href="/test" className={buttonStyles()}>
                    <appIcons.test size={16} aria-hidden />
                    {t("empty.action")}
                  </Link>
                }
              />
            ) : (
              <>
                <ConversationFilters filters={filters} />
                {!isFirstPage && (
                  <Link href={listHref(filters)} className={pageLink}>
                    {t("list.newest")}
                  </Link>
                )}
                {conversations.length === 0 ? (
                  <p className="rounded-lg bg-inset p-6 text-center text-body-sm text-fg-muted">
                    {t(isFirstPage ? "noMatch" : "noOlder")}
                  </p>
                ) : (
                  <ConversationList
                    groups={groupByDay(conversations, { timeZone, now: new Date() })}
                    timeZone={timeZone}
                    query={query}
                    selectedId={shownId}
                  />
                )}
                {nextCursor !== null && (
                  <Link href={listHref({ ...filters, before: nextCursor })} className={pageLink}>
                    {t("list.older")}
                  </Link>
                )}
              </>
            )}
          </Card>
        </div>
        {shownId && (
          <div className={cx("min-w-0 sm:grow-7 sm:basis-95", !chosenId && "hidden sm:block")}>
            {/* Keyed by how it was opened too: on a phone, opening the newest one
                shows its detail anew, and its title takes the focus. */}
            <Suspense
              key={`${shownId}:${chosenId ? "chosen" : "newest"}`}
              fallback={<ConversationDetailSkeleton />}
            >
              <ConversationDetail id={shownId} timeZone={timeZone} />
            </Suspense>
          </div>
        )}
      </div>
    </div>
  );
}

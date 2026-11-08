import { getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { appIcons, buttonStyles, Card, EmptyState } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { getTimeZone } from "@/lib/time-zone";
import { groupByDay } from "../conversations.helpers";
import { conversationFiltersSchema } from "../conversations.schemas";
import { listConversations } from "../conversations.service";
import { ConversationFilters } from "./ConversationFilters";
import { ConversationList } from "./ConversationList";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

// The list card (design 2b), read with the owner's session: the conversations
// by day under the URL's filters, or why there are none. With no conversation
// at all, the filters would have nothing to filter, so they wait.
export async function ConversationsOverview({ searchParams }: { searchParams: SearchParams }) {
  const filters = conversationFiltersSchema.parse(await searchParams);
  const [result, timeZone, t] = await Promise.all([
    listConversations(filters),
    getTimeZone(),
    getTranslations("conversations"),
  ]);
  if (!result.ok) return <LoadError message={t("loadError")} retryLabel={t("retry")} />;

  const conversations = result.value;
  const isFiltered = filters.channel !== undefined || filters.answer !== undefined;

  return (
    <Card aria-labelledby="conversations-list-title" className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id="conversations-list-title" className="text-card-title">
          {t("list.title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("list.subtitle")}</p>
      </div>
      {conversations.length === 0 && !isFiltered ? (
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
          {conversations.length === 0 ? (
            <p className="rounded-lg bg-inset p-6 text-center text-body-sm text-fg-muted">{t("noMatch")}</p>
          ) : (
            <ConversationList
              groups={groupByDay(conversations, { timeZone, now: new Date() })}
              timeZone={timeZone}
            />
          )}
        </>
      )}
    </Card>
  );
}

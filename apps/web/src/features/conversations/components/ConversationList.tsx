import { useFormatter, useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { appIcons } from "@/components/ui";
import { cx } from "@/lib/cx";
import { CHANNEL_ICONS } from "../conversations.constants";
import { conversationHref } from "../conversations.helpers";
import type { ConversationListQuery, ConversationSummary, DayGroup } from "../conversations.types";
import { ConversationLink } from "./ConversationLink";

type ConversationListProps = {
  groups: DayGroup[];
  timeZone: string;
  /** The list's filters and page, which opening a conversation keeps. */
  query: ConversationListQuery;
  /** The conversation in the detail, as the lime card. */
  selectedId: string | undefined;
};

// The conversations by day (design 2b): today, yesterday, then by their date,
// each with the time of its last message, all in the owner's time zone. Each
// opens in the detail.
export function ConversationList({ groups, timeZone, query, selectedId }: ConversationListProps) {
  const t = useTranslations("conversations");
  const format = useFormatter();

  return (
    <div className="flex flex-col gap-5">
      {groups.map((group) => (
        <div key={group.date.toISOString()} className="flex flex-col gap-2">
          <h3 className="text-caption font-medium text-fg-muted">
            {group.day === "earlier"
              ? format.dateTime(group.date, {
                  weekday: "long",
                  day: "numeric",
                  month: "long",
                  year: group.isPastYear ? "numeric" : undefined,
                  timeZone,
                })
              : t(`days.${group.day}`)}
          </h3>
          <ul className="flex flex-col gap-2">
            {group.conversations.map((conversation) => (
              <li key={conversation.id}>
                <ConversationLink
                  href={conversationHref(query, conversation.id)}
                  aria-current={conversation.id === selectedId ? "true" : undefined}
                  className={cx(
                    "flex flex-col gap-2 rounded-lg px-4 py-3.5 transition-colors duration-120",
                    // The one lime card of the view (rules, 13); lime stays lime in dark mode.
                    conversation.id === selectedId ? "bg-lime text-black" : "bg-inset text-fg hover:bg-control",
                  )}
                >
                  <ConversationRow
                    conversation={conversation}
                    timeZone={timeZone}
                    isSelected={conversation.id === selectedId}
                  />
                </ConversationLink>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}

type ConversationRowProps = { conversation: ConversationSummary; timeZone: string; isSelected: boolean };

// Its first question and time; its channel, languages and size; and how its
// questions went, each as a dot with its words (rules, 13).
function ConversationRow({ conversation, timeZone, isSelected }: ConversationRowProps) {
  const t = useTranslations("conversations");
  const format = useFormatter();
  const ChannelIcon = appIcons[CHANNEL_ICONS[conversation.channel]];
  const languages = format.list(conversation.languages.map((language) => t(`languages.${language}`)));
  const muted = isSelected ? undefined : "text-fg-muted";

  return (
    <>
      <span className="flex items-baseline justify-between gap-3">
        <span className="min-w-0 text-body wrap-anywhere">{conversation.first_question}</span>
        <time dateTime={conversation.updated_at} className={cx("shrink-0 text-caption tabular-nums", muted)}>
          {format.dateTime(new Date(conversation.updated_at), { timeStyle: "short", timeZone })}
        </time>
      </span>
      <span className={cx("flex flex-wrap items-center gap-x-2 gap-y-1.5 text-caption", muted)}>
        <span
          className={cx(
            "inline-flex h-6 items-center gap-1.5 rounded-full px-2.5",
            isSelected ? "bg-white/60 text-black" : "bg-raised text-fg",
          )}
        >
          <ChannelIcon size={12} aria-hidden />
          {t(`channel.${conversation.channel}`)}
        </span>
        {t("row.info", { languages, count: conversation.message_count })}
      </span>
      <span className="flex flex-wrap gap-x-3 gap-y-1 text-caption">
        {conversation.answered_count > 0 && (
          <Outcome dot={isSelected ? "bg-black" : "bg-fg"}>
            {t("row.answered", { count: conversation.answered_count })}
          </Outcome>
        )}
        {conversation.not_documented_count > 0 && (
          <Outcome dot="bg-warning">{t("row.notDocumented", { count: conversation.not_documented_count })}</Outcome>
        )}
        {conversation.off_topic_count > 0 && (
          <Outcome dot="bg-neutral">{t("row.offTopic", { count: conversation.off_topic_count })}</Outcome>
        )}
      </span>
    </>
  );
}

function Outcome({ dot, children }: { dot: string; children: ReactNode }) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <span aria-hidden className={cx("size-2 shrink-0 rounded-full", dot)} />
      {children}
    </span>
  );
}

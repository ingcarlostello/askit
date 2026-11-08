import { useFormatter, useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { appIcons } from "@/components/ui";
import { cx } from "@/lib/cx";
import { CHANNEL_ICONS } from "../conversations.constants";
import type { ConversationSummary, DayGroup } from "../conversations.types";

type ConversationListProps = { groups: DayGroup[]; timeZone: string };

// The conversations by day (design 2b): today, yesterday, then by their date,
// each with the time of its last message, all in the owner's time zone.
export function ConversationList({ groups, timeZone }: ConversationListProps) {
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
              <ConversationRow key={conversation.id} conversation={conversation} timeZone={timeZone} />
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}

// Its first question and time; its channel, languages and size; and how its
// questions went, each as a dot with its words (rules, 13).
function ConversationRow({ conversation, timeZone }: { conversation: ConversationSummary; timeZone: string }) {
  const t = useTranslations("conversations");
  const format = useFormatter();
  const ChannelIcon = appIcons[CHANNEL_ICONS[conversation.channel]];
  const languages = format.list(conversation.languages.map((language) => t(`languages.${language}`)));

  return (
    <li className="flex flex-col gap-2 rounded-lg bg-inset px-4 py-3.5">
      <div className="flex items-baseline justify-between gap-3">
        <p className="min-w-0 text-body wrap-anywhere">{conversation.first_question}</p>
        <time dateTime={conversation.updated_at} className="shrink-0 text-caption text-fg-muted tabular-nums">
          {format.dateTime(new Date(conversation.updated_at), { timeStyle: "short", timeZone })}
        </time>
      </div>
      <p className="flex flex-wrap items-center gap-x-2 gap-y-1.5 text-caption text-fg-muted">
        <span className="inline-flex h-6 items-center gap-1.5 rounded-full bg-raised px-2.5 text-fg">
          <ChannelIcon size={12} aria-hidden />
          {t(`channel.${conversation.channel}`)}
        </span>
        {t("row.info", { languages, count: conversation.message_count })}
      </p>
      <p className="flex flex-wrap gap-x-3 gap-y-1 text-caption">
        {conversation.answered_count > 0 && (
          <Outcome dot="bg-fg">{t("row.answered", { count: conversation.answered_count })}</Outcome>
        )}
        {conversation.refused_count > 0 && (
          <Outcome dot="bg-warning">{t("row.refused", { count: conversation.refused_count })}</Outcome>
        )}
      </p>
    </li>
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

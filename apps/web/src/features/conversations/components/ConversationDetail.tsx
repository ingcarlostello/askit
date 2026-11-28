import { getFormatter, getTranslations } from "next-intl/server";
import { DetailTitle } from "@/components/DetailTitle";
import { LoadError } from "@/components/LoadError";
import { appIcons, Card } from "@/components/ui";
import { dayOf } from "@/utils/day.utils";
import { CHANNEL_ICONS } from "../conversations.constants";
import { messageLanguages } from "../conversations.helpers";
import { getConversation } from "../conversations.service";
import { ConversationMessages } from "./ConversationMessages";

const TITLE_ID = "conversation-title";

// One conversation (design 2b), read with the owner's session: its channel,
// who and when (in the owner's time zone), its languages and questions, and
// for a test chat, why it counts toward nothing.
export async function ConversationDetail({ id, timeZone }: { id: string; timeZone: string }) {
  const [result, t, format] = await Promise.all([
    getConversation(id),
    getTranslations("conversations"),
    getFormatter(),
  ]);
  if (!result.ok) {
    if (result.error.code !== "CONVERSATION_NOT_FOUND") {
      return <LoadError message={t("detail.loadError")} retryLabel={t("retry")} />;
    }
    return (
      <Card>
        <p className="text-body-sm text-fg-muted">{t("detail.notFound")}</p>
      </Card>
    );
  }

  const conversation = result.value;
  const ChannelIcon = appIcons[CHANNEL_ICONS[conversation.channel]];
  const updated = new Date(conversation.updated_at);
  const { day, isPastYear } = dayOf(updated, { timeZone, now: new Date() });
  const dayLabel =
    day === "earlier"
      ? format.dateTime(updated, {
          weekday: "long",
          day: "numeric",
          month: "long",
          year: isPastYear ? "numeric" : undefined,
          timeZone,
        })
      : t(`days.${day}`);
  const languages = format.list(
    messageLanguages(conversation.messages).map((language) => t(`languages.${language}`)),
  );

  return (
    <Card aria-labelledby={TITLE_ID} className="flex flex-col gap-5">
      <div className="flex items-start gap-3">
        <span aria-hidden className="grid size-10 shrink-0 place-items-center rounded-full bg-control">
          <ChannelIcon size={18} />
        </span>
        <div className="flex min-w-0 grow flex-col gap-0.5">
          <DetailTitle id={TITLE_ID}>{t(`detail.title.${conversation.channel}`)}</DetailTitle>
          <p className="text-caption text-fg-muted">
            {t("detail.meta", {
              who: t(`detail.who.${conversation.channel}`),
              when: t("detail.when", {
                day: dayLabel,
                time: format.dateTime(updated, { timeStyle: "short", timeZone }),
              }),
              languages,
              count: conversation.messages.length,
            })}
          </p>
        </div>
        <span className="inline-flex h-7 shrink-0 items-center gap-1.5 rounded-full bg-control px-3 text-caption">
          <ChannelIcon size={12} aria-hidden />
          {t(`channel.${conversation.channel}`)}
        </span>
      </div>
      <ConversationMessages messages={conversation.messages} />
      {conversation.channel === "test" && (
        <p className="border-t border-separator pt-4 text-caption text-fg-muted">{t("detail.testNote")}</p>
      )}
    </Card>
  );
}

import { useFormatter, useLocale, useTranslations } from "next-intl";
import { appIcons } from "@/components/ui";
import { type Clock, dayOf } from "@/utils/day.utils";
import { CHANNEL_ICONS, UNCOVERED_CHANNELS } from "../uncovered.constants";
import { rowNote } from "../uncovered.helpers";
import type { GroupStatus, GroupSummary, RowNote } from "../uncovered.types";

type GroupListProps = Clock & { groups: GroupSummary[]; status: GroupStatus };

// A list's groups, most asked first (design 2h). Each goes by its first
// question, with how many times the period asked it and when it was last,
// in the owner's time zone; where and in which languages; and its note.
export function GroupList({ groups, status, timeZone, now }: GroupListProps) {
  return (
    <ul className="flex flex-col gap-2">
      {groups.map((group) => (
        <li key={group.id} className="flex flex-col gap-2 rounded-lg bg-inset px-4 py-3.5">
          <GroupRow group={group} note={rowNote(group, status)} timeZone={timeZone} now={now} />
        </li>
      ))}
    </ul>
  );
}

type GroupRowProps = Clock & { group: GroupSummary; note: RowNote | null };

function GroupRow({ group, note, timeZone, now }: GroupRowProps) {
  const t = useTranslations("uncovered");
  const format = useFormatter();
  const locale = useLocale();

  // Today and yesterday by name, else the date, with its year when another.
  function dayName(date: Date): string {
    const { day, isPastYear } = dayOf(date, { timeZone, now });
    return day === "earlier" ? dateOf(date, isPastYear) : t(`days.${day}`);
  }
  function dateOf(date: Date, isPastYear: boolean): string {
    return format.dateTime(date, { day: "numeric", month: "short", year: isPastYear ? "numeric" : undefined, timeZone });
  }

  const asked = new Date(group.last_asked_at);
  const languages = group.languages
    .map((language) => t(`languages.${language}`))
    .sort((first, second) => first.localeCompare(second, locale));

  return (
    <>
      <span className="flex items-baseline justify-between gap-3">
        <span lang={group.question_language} className="min-w-0 text-body wrap-anywhere">
          {group.question}
        </span>
        <span className="shrink-0 text-caption font-medium tabular-nums">{t("row.times", { count: group.times })}</span>
      </span>
      <span className="flex flex-wrap items-center gap-x-2 gap-y-1.5 text-caption text-fg-muted">
        <time dateTime={group.last_asked_at} className="tabular-nums">
          {t("row.lastAsked", {
            day: dayName(asked),
            time: format.dateTime(asked, { timeStyle: "short", timeZone }),
          })}
        </time>
        {UNCOVERED_CHANNELS.filter((channel) => group.channels.includes(channel)).map((channel) => {
          const ChannelIcon = appIcons[CHANNEL_ICONS[channel]];
          return (
            <span key={channel} className="inline-flex h-6 items-center gap-1.5 rounded-full bg-raised px-2.5 text-fg">
              <ChannelIcon size={12} aria-hidden />
              {t(`channel.${channel}`)}
            </span>
          );
        })}
        <span>{format.list(languages)}</span>
      </span>
      {note?.kind === "askedAgain" && (
        <span className="inline-flex items-center gap-1.5 text-caption">
          {/* Amber only as a dot, always with its words (rules, 13). */}
          <span aria-hidden className="size-2 shrink-0 rounded-full bg-warning" />
          {t("row.askedAgain")}
        </span>
      )}
      {note?.kind === "thresholdOnly" && <span className="text-caption">{t("row.thresholdOnly")}</span>}
      {note?.kind === "resolved" && (
        <span className="text-caption">
          {note.hits > 0
            ? t("row.withHits", { note: t(`row.resolved.${note.by}`), count: note.hits })
            : t(`row.resolved.${note.by}`)}
        </span>
      )}
      {note?.kind === "dismissed" && (
        <span className="text-caption">
          {t("row.dismissed", { date: dateOf(note.on, dayOf(note.on, { timeZone, now }).isPastYear) })}
        </span>
      )}
    </>
  );
}

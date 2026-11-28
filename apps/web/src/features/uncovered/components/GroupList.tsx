import { useFormatter, useLocale, useTranslations } from "next-intl";
import { DetailLink } from "@/components/DetailLink";
import { appIcons } from "@/components/ui";
import { cx } from "@/lib/cx";
import { type Clock, dayOf } from "@/utils/day.utils";
import { CHANNEL_ICONS, UNCOVERED_CHANNELS } from "../uncovered.constants";
import { rowNote, viewHref } from "../uncovered.helpers";
import type { GroupSummary, RowNote, UncoveredView } from "../uncovered.types";

type GroupListProps = Clock & {
  groups: GroupSummary[];
  /** The view the list shows, which opening a group keeps. */
  view: UncoveredView;
  /** The group in the detail, as the lime card. */
  selectedId: string | undefined;
};

// A list's groups, most asked first (design 2h). Each goes by its first
// question, with how many times the period asked it and when it was last,
// in the owner's time zone; where and in which languages; and its note. Each
// opens in the detail.
export function GroupList({ groups, view, selectedId, timeZone, now }: GroupListProps) {
  return (
    <ul className="flex flex-col gap-2">
      {groups.map((group) => {
        const isSelected = group.id === selectedId;
        return (
          <li key={group.id}>
            <DetailLink
              href={viewHref(view, group.id)}
              aria-current={isSelected ? "true" : undefined}
              className={cx(
                "flex flex-col gap-2 rounded-lg px-4 py-3.5 transition-colors duration-120",
                // The one lime card of the view (rules, 13); lime stays lime in dark mode.
                isSelected ? "bg-lime text-black" : "bg-inset text-fg hover:bg-control",
              )}
            >
              <GroupRow
                group={group}
                note={rowNote(group, view.status)}
                isSelected={isSelected}
                timeZone={timeZone}
                now={now}
              />
            </DetailLink>
          </li>
        );
      })}
    </ul>
  );
}

type GroupRowProps = Clock & { group: GroupSummary; note: RowNote | null; isSelected: boolean };

function GroupRow({ group, note, isSelected, timeZone, now }: GroupRowProps) {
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
      <span
        className={cx("flex flex-wrap items-center gap-x-2 gap-y-1.5 text-caption", !isSelected && "text-fg-muted")}
      >
        <time dateTime={group.last_asked_at} className="tabular-nums">
          {t("row.lastAsked", {
            day: dayName(asked),
            time: format.dateTime(asked, { timeStyle: "short", timeZone }),
          })}
        </time>
        {UNCOVERED_CHANNELS.filter((channel) => group.channels.includes(channel)).map((channel) => {
          const ChannelIcon = appIcons[CHANNEL_ICONS[channel]];
          return (
            <span
              key={channel}
              className={cx(
                "inline-flex h-6 items-center gap-1.5 rounded-full px-2.5",
                isSelected ? "bg-white/60 text-black" : "bg-raised text-fg",
              )}
            >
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

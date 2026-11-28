import { useFormatter, useLocale, useTranslations } from "next-intl";
import { getTranslations } from "next-intl/server";
import type { ReactNode } from "react";
import { DetailTitle } from "@/components/DetailTitle";
import { LoadError } from "@/components/LoadError";
import { PageRefresher } from "@/components/PageRefresher";
import { appIcons, buttonStyles, Card, StatusBadge } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { type Clock, dayOf } from "@/utils/day.utils";
import { CHANNEL_ICONS, FAQ_BADGES, UNCOVERED_CHANNELS, WORDINGS_SHOWN } from "../uncovered.constants";
import { detailNote, viewHref } from "../uncovered.helpers";
import { getGroup } from "../uncovered.service";
import type { Faq, Group, ResolvedBy, UncoveredView } from "../uncovered.types";
import { GroupStateButton } from "./GroupStateButton";
import { GroupWordings } from "./GroupWordings";
import { OpenGroupActions } from "./OpenGroupActions";

const TITLE_ID = "uncovered-group-title";
const STATUS_ID = "uncovered-group-status";
const RESOLVED_TITLE_ID = "uncovered-group-resolved";
const WORDINGS_TITLE_ID = "uncovered-group-wordings";
const NOTE = "flex items-start gap-2.5 rounded-lg bg-control px-4 py-3.5 text-body-sm";

type GroupDetailProps = Clock & {
  id: string;
  view: UncoveredView;
  /** The URL names the group; else it shows as the list's most asked. */
  isChosen: boolean;
};

// One group (design 2h), read with the owner's session, whatever the list's
// period. A group that's gone (its conversations were deleted) says so, and
// the list stays.
export async function GroupDetail({ id, view, isChosen, timeZone, now }: GroupDetailProps) {
  const [result, t] = await Promise.all([getGroup(id), getTranslations("uncovered")]);
  if (result.ok) {
    return <GroupCard group={result.value} view={view} isChosen={isChosen} timeZone={timeZone} now={now} />;
  }
  if (result.error.code !== "UNCOVERED_GROUP_NOT_FOUND") {
    return <LoadError message={t("detail.loadError")} retryLabel={t("retry")} />;
  }
  return (
    <Card aria-labelledby={TITLE_ID} className="flex flex-col items-center gap-3 px-6 py-12 text-center">
      <span aria-hidden className="grid size-14 place-items-center rounded-full bg-control">
        <appIcons.uncovered size={24} />
      </span>
      <DetailTitle id={TITLE_ID}>{t("detail.gone.title")}</DetailTitle>
      <p className="max-w-105 text-body text-fg-muted">{t("detail.gone.body")}</p>
      <Link href={viewHref(view)} scroll={false} className={cx(buttonStyles({ variant: "secondary" }), "mt-1")}>
        {t("detail.gone.back")}
      </Link>
    </Card>
  );
}

type GroupCardProps = Clock & { group: Group; view: UncoveredView; isChosen: boolean };

// How many times, when, where and in which languages it was asked; its note;
// how it was resolved or when it was dismissed; its wordings, each with its
// conversation; and what the owner can do with it. All in the owner's time
// zone. While its FAQ is processed, the page is read again until it's done.
function GroupCard({ group, view, isChosen, timeZone, now }: GroupCardProps) {
  const t = useTranslations("uncovered");
  const format = useFormatter();
  const locale = useLocale();

  // A date as the section says it ("Nov 25"), with its year when another.
  function dateOf(date: Date): string {
    const { isPastYear } = dayOf(date, { timeZone, now });
    return format.dateTime(date, { day: "numeric", month: "short", year: isPastYear ? "numeric" : undefined, timeZone });
  }
  function timeOf(date: Date): string {
    return format.dateTime(date, { timeStyle: "short", timeZone });
  }
  // Today and yesterday by name, else the date; then the time.
  function dayAndTime(date: Date): string {
    const { day } = dayOf(date, { timeZone, now });
    return t("row.lastAsked", { day: day === "earlier" ? dateOf(date) : t(`days.${day}`), time: timeOf(date) });
  }

  const asked = new Date(group.last_asked_at);
  const lastAsked = t("detail.lastAsked", {
    day: dayOf(asked, { timeZone, now }).day,
    date: dateOf(asked),
    time: timeOf(asked),
  });
  const channels = UNCOVERED_CHANNELS.filter((channel) => group.channels.includes(channel)).map((channel) =>
    t(`channel.${channel}`),
  );
  const languages = group.languages
    .map((language) => t(`languages.${language}`))
    .sort((first, second) => first.localeCompare(second, locale));
  const note = detailNote(group);
  const changedOn = dateOf(new Date(group.status_changed_at));
  const extra = group.wordings.length - WORDINGS_SHOWN;

  return (
    <Card aria-labelledby={TITLE_ID} className="flex flex-col gap-6">
      <div className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex h-7 items-center rounded-full bg-inverse px-3 text-caption font-medium text-on-inverse tabular-nums">
            {t("detail.times", { count: group.times })}
          </span>
          <span id={STATUS_ID}>
            <StatusBadge>{t(`detail.status.${group.status}`)}</StatusBadge>
          </span>
        </div>
        {/* Keyed by where the group is: after an action changes it, the title
            mounts again and takes the focus, read with the new status. */}
        <DetailTitle
          key={`${group.status}:${group.kind}`}
          id={TITLE_ID}
          lang={group.question_language}
          aria-describedby={STATUS_ID}
          className="text-card-title wrap-anywhere sm:text-title"
        >
          {group.question}
        </DetailTitle>
        <p className="text-body-sm text-fg-muted">
          {t("detail.meta", { lastAsked, channels: format.list(channels), languages: format.list(languages) })}
        </p>
      </div>
      {note?.kind === "askedAgain" && <AskedAgainNote after={note.after} on={dateOf(note.on)} faq={group.faq} />}
      {note?.kind === "thresholdOnly" && <ThresholdNote canMove={note.canMove} />}
      {group.status === "resolved" && group.resolved_by !== null && (
        <ResolvedBlock
          by={group.resolved_by}
          faq={group.faq}
          hits={group.hits_since_resolved}
          on={changedOn}
          reopen={<GroupStateButton groupId={group.id} view={view} isChosen={isChosen} action="reopen" />}
        />
      )}
      {group.status === "dismissed" && (
        <section
          aria-label={t("detail.dismissedLabel")}
          className="flex flex-col gap-3 rounded-lg bg-control p-4 sm:flex-row sm:flex-wrap sm:items-center sm:justify-between"
        >
          <p className="text-body-sm sm:min-w-0 sm:grow sm:basis-60">{t("detail.dismissed", { date: changedOn })}</p>
          <GroupStateButton groupId={group.id} view={view} isChosen={isChosen} action="restore" />
        </section>
      )}
      <section aria-labelledby={WORDINGS_TITLE_ID} className="flex flex-col gap-3">
        <h3 id={WORDINGS_TITLE_ID} className="text-body font-medium">
          {t("detail.wordings.title")}
        </h3>
        <GroupWordings
          shown={WORDINGS_SHOWN}
          moreLabel={t("detail.wordings.more", { count: Math.max(extra, 0) })}
          footnote={
            group.times > group.wordings.length
              ? t("detail.wordings.capped", { count: group.wordings.length })
              : undefined
          }
          items={group.wordings.map((wording) => {
            const ChannelIcon = appIcons[CHANNEL_ICONS[wording.channel]];
            const askedAt = new Date(wording.asked_at);
            return {
              key: wording.message_id,
              content: (
                <div className="flex flex-col gap-2 rounded-lg bg-inset px-4 py-3">
                  <span lang={wording.language} className="text-body wrap-anywhere">
                    {wording.question}
                  </span>
                  <span className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 text-caption text-fg-muted">
                    <span className="inline-flex h-6 items-center gap-1.5 rounded-full bg-raised px-2.5 text-fg">
                      <ChannelIcon size={12} aria-hidden />
                      {t(`channel.${wording.channel}`)}
                    </span>
                    <span>{t(`languages.${wording.language}`)}</span>
                    <time dateTime={wording.asked_at} className="tabular-nums">
                      {dayAndTime(askedAt)}
                    </time>
                    <Link
                      href={{ pathname: "/conversations", query: { conversation: wording.conversation_id } }}
                      aria-label={t("detail.wordings.seeConversationLabel", { question: wording.question })}
                      className="ml-auto inline-flex min-h-10 items-center gap-1 text-label text-fg underline-offset-2 hover:underline"
                    >
                      {t("detail.wordings.seeConversation")}
                      <appIcons.send size={14} aria-hidden />
                    </Link>
                  </span>
                </div>
              ),
            };
          })}
        />
      </section>
      {group.status === "open" && (
        <OpenGroupActions
          groupId={group.id}
          view={view}
          isChosen={isChosen}
          question={group.question}
          questionLanguage={group.question_language}
          kind={group.kind}
        />
      )}
      <PageRefresher isActive={group.faq !== null && FAQ_BADGES[group.faq.status] === "processing"} />
    </Card>
  );
}

// Where Documents shows the FAQ: its list, searched by the FAQ's name.
function documentsHref(faq: Faq) {
  return { pathname: "/documents", query: { q: faq.file_name } };
}

type AskedAgainNoteProps = { after: ResolvedBy; on: string; faq: Faq | null };

// An open group that a refusal reopened: when, after what, and what to check.
function AskedAgainNote({ after, on, faq }: AskedAgainNoteProps) {
  const t = useTranslations("uncovered.detail");

  return (
    <div role="note" className={NOTE}>
      {/* Amber only as a dot, always with its words (rules, 13). */}
      <span aria-hidden className="mt-1.5 size-2 shrink-0 rounded-full bg-warning" />
      <div className="flex min-w-0 flex-col gap-2">
        <p>{t(`askedAgain.${after}`, { date: on })}</p>
        {faq && (
          <Link href={documentsHref(faq)} className="self-start underline underline-offset-2">
            {t("seeFaq")}
          </Link>
        )}
      </div>
    </div>
  );
}

// An open group that only the threshold refused, so the assistant didn't read
// it; in Off topic, it can go to the other list.
function ThresholdNote({ canMove }: { canMove: boolean }) {
  const t = useTranslations("uncovered.detail");

  return (
    <div role="note" className={NOTE}>
      <appIcons.info size={16} aria-hidden className="mt-0.5 shrink-0" />
      <p>
        {t("thresholdOnly")}
        {canMove && ` ${t("thresholdMove")}`}
      </p>
    </div>
  );
}

type ResolvedBlockProps = { by: ResolvedBy; faq: Faq | null; hits: number; on: string; reopen: ReactNode };

// How it was resolved: with its FAQ and the FAQ's status, by marking it
// covered, or by a later answer with a source; its hits since; and "Reopen".
function ResolvedBlock({ by, faq, hits, on, reopen }: ResolvedBlockProps) {
  const t = useTranslations("uncovered.detail");

  function faqMessage(): string | null {
    if (faq === null) return t("faq.deleted");
    if (faq.status === "error") return t("faq.error");
    return FAQ_BADGES[faq.status] === "processing" ? t("faq.processing") : null;
  }
  const message = by === "faq" ? faqMessage() : t(by === "covered" ? "covered" : "answered");

  return (
    <section aria-labelledby={RESOLVED_TITLE_ID} className="flex flex-col gap-3.5 rounded-lg bg-control p-4">
      <h3 id={RESOLVED_TITLE_ID} className="flex items-center gap-2 text-body font-medium">
        <appIcons.resolved size={18} aria-hidden className="shrink-0" />
        {by === "faq" ? t("resolved.faq") : t(`resolved.${by}`, { date: on })}
      </h3>
      {by === "faq" && faq && (
        <div className="flex flex-wrap items-center gap-x-3 gap-y-2 rounded-md bg-raised py-2 pr-2.5 pl-2">
          <span className="grid h-7 w-11 shrink-0 place-items-center rounded-sm bg-control text-micro uppercase">md</span>
          <span className="min-w-0 grow basis-40 text-body-sm wrap-anywhere">{faq.file_name}</span>
          <StatusBadge status={FAQ_BADGES[faq.status]} className="shrink-0">
            {faq.status === "ready" ? t("faq.status.ready", { count: faq.chunk_count }) : t(`faq.status.${faq.status}`)}
          </StatusBadge>
        </div>
      )}
      {message && <p className="text-body-sm">{message}</p>}
      <div className="flex flex-col gap-0.5">
        <span className="text-body-sm font-medium">{hits > 0 ? t("hits", { count: hits, date: on }) : t("noHits")}</span>
        <span className="text-caption text-fg-muted">{t("hitsCaption")}</span>
      </div>
      <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap sm:items-start">
        {faq && (
          <Link href={documentsHref(faq)} className={buttonStyles({ variant: "secondary", on: "inset" })}>
            <appIcons.documents size={16} aria-hidden />
            {t("seeInDocuments")}
          </Link>
        )}
        {reopen}
      </div>
    </section>
  );
}

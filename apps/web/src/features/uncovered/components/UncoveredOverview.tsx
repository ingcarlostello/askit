import { getTranslations } from "next-intl/server";
import { connection } from "next/server";
import { Suspense } from "react";
import { LoadError } from "@/components/LoadError";
import { appIcons, buttonStyles, Card } from "@/components/ui";
import { Link } from "@/i18n/navigation";
import { cx } from "@/lib/cx";
import { getOwnerTimeZone } from "@/features/account/account.service";
import { GROUP_STATUSES, LIST_LABELS, PERIODS, UNCOVERED_LISTS } from "../uncovered.constants";
import { dailyCounts, periodStart, viewHref } from "../uncovered.helpers";
import { chosenGroupSchema, uncoveredViewSchema } from "../uncovered.schemas";
import { countQuestionsByHour, listGroups } from "../uncovered.service";
import { DayMap } from "./DayMap";
import { GroupDetail } from "./GroupDetail";
import { GroupDetailSkeleton } from "./GroupDetailSkeleton";
import { GroupList } from "./GroupList";
import { PeriodSelect } from "./PeriodSelect";
import { UncoveredTitle } from "./UncoveredTitle";
import { ViewLinks } from "./ViewLinks";

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

const MAP_TITLE_ID = "uncovered-map-title";
const LIST_TITLE_ID = "uncovered-list-title";
const FIRST_USE_ID = "uncovered-first-use";

// The section (design 2h), read with the owner's session: the two lists as
// tabs with their open groups, the period and the list's questions per day,
// in the owner's time zone; then the list's groups in a status, most asked
// first. From tablet up, beside the list, the group the URL names, or else
// the most asked; on a phone the section, or the chosen group on its own with
// a way back.
export async function UncoveredOverview({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const view = uncoveredViewSchema.parse(params);
  const chosenId = chosenGroupSchema.parse(params.group);
  const [timeZone, t] = await Promise.all([getOwnerTimeZone(), getTranslations("uncovered")]);
  // The period ends now, which only the request knows: a prefetch that already
  // has the cookies and the URL stops here (Cache Components).
  await connection();
  const now = new Date();
  const since = periodStart(Number(view.period), { timeZone, now });
  const [listed, hours] = await Promise.all([
    listGroups({ list: view.list, status: view.status, since }),
    countQuestionsByHour({ list: view.list, since }),
  ]);
  if (!listed.ok || !hours.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <UncoveredTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  const { has_groups: hasGroups, open_counts: openCounts, groups, has_more: hasMore } = listed.value;
  if (!hasGroups) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <UncoveredTitle />
        <Card aria-labelledby={FIRST_USE_ID} className="flex flex-col items-center gap-3 px-6 py-10 text-center">
          <span aria-hidden className="grid size-14 place-items-center rounded-full bg-control">
            <appIcons.uncovered size={24} />
          </span>
          <h2 id={FIRST_USE_ID} className="text-card-title">
            {t("firstUse.title")}
          </h2>
          <p className="max-w-140 text-body text-fg-muted">{t("firstUse.body")}</p>
          <Link href="/widget" className={cx(buttonStyles(), "mt-1")}>
            <appIcons.widget size={16} aria-hidden />
            {t("firstUse.action")}
          </Link>
        </Card>
      </div>
    );
  }

  const days = Number(view.period);
  const perDay = dailyCounts(hours.value.hours, days, { timeZone, now });
  // No question at all came in the period, in this list and any status.
  const isPeriodEmpty = perDay.every((day) => day.count === 0);
  const longer = PERIODS.find((period) => Number(period) > days);
  const shownId = chosenId ?? groups[0]?.id;

  return (
    <div className="flex flex-col gap-3 sm:gap-7">
      <UncoveredTitle className={cx(chosenId && "hidden sm:block")} />
      {chosenId && (
        <Link
          href={viewHref(view)}
          aria-label={t("detail.back")}
          className={cx(buttonStyles({ variant: "secondary" }), "self-start sm:hidden")}
        >
          <appIcons.back size={18} aria-hidden />
          {t("title")}
        </Link>
      )}
      <div className={cx(chosenId && "hidden sm:block")}>
        <Card aria-labelledby={MAP_TITLE_ID} className="flex flex-col gap-5">
          <div className="flex flex-col gap-4 sm:flex-row sm:flex-wrap sm:items-end sm:justify-between">
            <ViewLinks
              label={t("lists.label")}
              className="sm:min-w-0 sm:max-w-140 sm:grow"
              links={UNCOVERED_LISTS.map((list) => ({
                key: list,
                href: viewHref({ ...view, list }),
                isCurrent: list === view.list,
                label: (
                  <>
                    {t(`lists.${LIST_LABELS[list]}`)}
                    <span
                      className={cx(
                        "inline-flex h-6 min-w-6 items-center justify-center rounded-full px-2 text-caption font-medium tabular-nums",
                        list === view.list ? "bg-inverse text-on-inverse" : "bg-control text-fg",
                      )}
                    >
                      <span aria-hidden>{openCounts[list]}</span>
                      <span className="sr-only">{t("lists.openCount", { count: openCounts[list] })}</span>
                    </span>
                  </>
                ),
              }))}
            />
            <PeriodSelect view={view} />
          </div>
          <DayMap days={perDay} titleId={MAP_TITLE_ID} />
        </Card>
      </div>
      <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-start sm:gap-4">
        <div className={cx("min-w-0 sm:grow-5 sm:basis-75", chosenId && "hidden sm:block")}>
          <Card aria-labelledby={LIST_TITLE_ID} className="flex flex-col gap-4">
            <div className="flex flex-col gap-1">
              <h2 id={LIST_TITLE_ID} className="text-card-title">
                {t("list.title")}
              </h2>
              <p className="text-caption text-fg-muted">{t("list.caption")}</p>
            </div>
            <ViewLinks
              label={t("list.status")}
              isEqual
              links={GROUP_STATUSES.map((status) => ({
                key: status,
                href: viewHref({ ...view, status }),
                isCurrent: status === view.status,
                label: t(`status.${status}`),
              }))}
            />
            {groups.length > 0 ? (
              <>
                <GroupList groups={groups} view={view} selectedId={shownId} timeZone={timeZone} now={now} />
                {hasMore && <p className="text-caption text-fg-muted">{t("list.capped", { count: groups.length })}</p>}
              </>
            ) : (
              <div className="flex flex-col items-center gap-3 rounded-lg bg-inset p-6 text-center">
                <p className="text-body-sm text-fg-muted">
                  {isPeriodEmpty
                    ? t("emptyPeriod", { days })
                    : t("noMatch", { status: view.status, list: t(`lists.${LIST_LABELS[view.list]}`), days })}
                </p>
                {isPeriodEmpty && longer && (
                  <Link
                    href={viewHref({ ...view, period: longer })}
                    scroll={false}
                    className={buttonStyles({ variant: "secondary", on: "inset" })}
                  >
                    {t("seeLonger", { days: Number(longer) })}
                  </Link>
                )}
              </div>
            )}
          </Card>
        </div>
        {shownId && (
          <div className={cx("min-w-0 sm:grow-7 sm:basis-95", !chosenId && "hidden sm:block")}>
            {/* Keyed by how it was opened too: on a phone, opening the most asked
                one shows its detail anew, and its title takes the focus. */}
            <Suspense key={`${shownId}:${chosenId ? "chosen" : "first"}`} fallback={<GroupDetailSkeleton />}>
              <GroupDetail id={shownId} view={view} isChosen={chosenId !== undefined} timeZone={timeZone} now={now} />
            </Suspense>
          </div>
        )}
      </div>
    </div>
  );
}

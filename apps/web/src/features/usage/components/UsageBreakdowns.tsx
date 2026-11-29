import { useFormatter, useTranslations } from "next-intl";
import { Card, ProgressBar } from "@/components/ui";
import { cx } from "@/lib/cx";
import { BREAKDOWNS } from "../usage.constants";
import { shareOf } from "../usage.helpers";
import type { Usage } from "../usage.types";

const TITLE_ID = "usage-breakdowns-title";

type UsageBreakdownsProps = { usage: Usage; className?: string };

// The period's customer questions by channel, language and result (design
// 2i), each with its count and share. No LLM cost (rules, 17).
export function UsageBreakdowns({ usage, className }: UsageBreakdownsProps) {
  const t = useTranslations("usage.breakdowns");
  const format = useFormatter();
  const total = usage.channels.link + usage.channels.widget;
  const groups = [
    { key: "channels", rows: BREAKDOWNS.channels.map((row) => ({ key: row.key, count: usage.channels[row.field] })) },
    { key: "languages", rows: BREAKDOWNS.languages.map((row) => ({ key: row.key, count: usage.languages[row.field] })) },
    { key: "results", rows: BREAKDOWNS.results.map((row) => ({ key: row.key, count: usage.results[row.field] })) },
  ];

  return (
    <Card aria-labelledby={TITLE_ID} className={cx("flex flex-col gap-4", className)}>
      <div className="flex flex-col gap-0.5">
        <h2 id={TITLE_ID} className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{total > 0 ? t("caption") : t("empty")}</p>
      </div>
      <div className="grid gap-5 sm:grid-cols-3 sm:gap-6">
        {groups.map((group) => (
          <section key={group.key} aria-label={t(`${group.key}.title`)} className="flex flex-col gap-3">
            <h3 className="text-label text-fg-muted">{t(`${group.key}.title`)}</h3>
            <dl className="flex flex-col gap-3">
              {group.rows.map((row) => {
                const share = shareOf(row.count, total);
                return (
                  <div key={row.key} className="flex flex-col gap-1.5">
                    <div className="flex items-baseline justify-between gap-3 text-body-sm">
                      <dt>{t(`${group.key}.${row.key}`)}</dt>
                      <dd className="tabular-nums">
                        {share === null
                          ? format.number(row.count)
                          : t("countShare", { count: format.number(row.count), share })}
                      </dd>
                    </div>
                    <ProgressBar value={share ?? 0} on="card" tone="fg" />
                  </div>
                );
              })}
            </dl>
          </section>
        ))}
      </div>
    </Card>
  );
}

import { useFormatter, useTranslations } from "next-intl";
import { Card } from "@/components/ui";
import { cx } from "@/lib/cx";
import type { Usage } from "../usage.types";

const TITLE_ID = "usage-not-counted-title";

type NotCountedProps = { notCounted: Usage["not_counted"]; limit: number; className?: string };

// The period's questions that don't count toward the plan (design 2i): Test
// my bot's, and the demo's only for a demo business, which has them.
export function NotCounted({ notCounted, limit, className }: NotCountedProps) {
  const t = useTranslations("usage.notCounted");
  const format = useFormatter();
  const rows = [
    { key: "test", count: notCounted.test },
    ...(notCounted.demo > 0 ? [{ key: "demo", count: notCounted.demo }] : []),
  ];

  return (
    <Card aria-labelledby={TITLE_ID} className={cx("flex flex-col gap-4", className)}>
      <div className="flex flex-col gap-0.5">
        <h2 id={TITLE_ID} className="text-card-title">
          {t("title")}
        </h2>
        <p className="text-caption text-fg-muted">{t("caption", { limit: format.number(limit) })}</p>
      </div>
      <dl className="flex flex-col gap-2">
        {rows.map((row) => (
          <div key={row.key} className="flex items-baseline justify-between gap-3 rounded-lg bg-inset px-4 py-3">
            <dt className="text-body-sm">{t(row.key)}</dt>
            <dd className="text-body-sm tabular-nums">{t("count", { count: row.count })}</dd>
          </div>
        ))}
      </dl>
    </Card>
  );
}

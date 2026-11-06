import { getFormatter, getTranslations } from "next-intl/server";
import { Card } from "@/components/ui";
import { summarizeDocuments, toMegabytes, usedPercent } from "../documents.helpers";
import type { DocumentList } from "../documents.types";

// Mobile: the cards swipe sideways. Tablet: they share the row. Desktop: a
// three-column grid that the row below reuses, so their edges line up.
export const SUMMARY_ROW =
  "-mx-4 flex snap-x snap-mandatory gap-3 overflow-x-auto px-4 py-1 sm:mx-0 sm:flex-wrap sm:gap-4 sm:overflow-visible sm:p-0 lg:grid lg:grid-cols-3";
export const SUMMARY_CARD =
  "flex min-h-37.5 w-59 shrink-0 snap-start flex-col gap-3 sm:min-h-45 sm:w-auto sm:shrink sm:grow sm:basis-65 sm:gap-4";
const NUMBER = "text-display sm:text-kpi-hero";

// Space used (the one dark card of the view), passages the assistant can
// search, and documents that need the owner's attention.
export async function DocumentsSummary({ list }: { list: DocumentList }) {
  const t = await getTranslations("documents.summary");
  const format = await getFormatter();
  const { passages, readyCount, errorCount } = summarizeDocuments(list.documents);
  const used = usedPercent(list.storage_used_bytes, list.storage_limit_bytes);

  return (
    <div className={SUMMARY_ROW}>
      <Card tone="dark" aria-label={t("storage")} className={SUMMARY_CARD}>
        <span className="text-label text-on-inverse/60">{t("storage")}</span>
        <div className="mt-auto flex flex-col gap-2.5">
          <p className={NUMBER}>
            {t.rich("storageUsed", {
              value: toMegabytes(list.storage_used_bytes),
              unit: (chunks) => <span className="ml-1.5 text-unit">{chunks}</span>,
            })}
          </p>
          <p className="text-caption text-on-inverse/60">
            {t("storageOf", { limit: toMegabytes(list.storage_limit_bytes) })}
          </p>
          <div aria-hidden className="h-1.5 overflow-hidden rounded-full bg-on-inverse/16">
            <div className="h-full rounded-full bg-lime" style={{ width: `${used}%` }} />
          </div>
        </div>
      </Card>
      <Card aria-label={t("passages")} className={SUMMARY_CARD}>
        <span className="text-label">
          <span className="sm:hidden">{t("passagesShort")}</span>
          <span className="hidden sm:inline">{t("passages")}</span>
        </span>
        <div className="mt-auto flex flex-col gap-1.5">
          <p className={NUMBER}>{format.number(passages)}</p>
          <p className="text-caption text-fg-muted">{t("passagesFrom", { count: readyCount })}</p>
        </div>
      </Card>
      <Card aria-label={t("attention")} className={SUMMARY_CARD}>
        <span className="text-label">{t("attention")}</span>
        <div className="mt-auto flex flex-col gap-1.5">
          <p className={NUMBER}>{format.number(errorCount)}</p>
          <p className="flex items-center gap-1.5 text-caption text-fg-muted">
            {errorCount > 0 && <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />}
            {t("attentionCount", { count: errorCount })}
          </p>
        </div>
      </Card>
    </div>
  );
}

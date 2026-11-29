import { getFormatter, getTranslations } from "next-intl/server";
import { Kpi, KpiRow, ProgressBar } from "@/components/ui";
import { toMegabytes } from "@/utils/megabytes.utils";
import { summarizeDocuments, usedPercent } from "../documents.helpers";
import type { DocumentList } from "../documents.types";

// Space used (the one dark card of the view), passages the assistant can
// search, and documents that need the owner's attention. On desktop the row
// below reuses the row's three columns.
export async function DocumentsSummary({ list }: { list: DocumentList }) {
  const t = await getTranslations("documents.summary");
  const format = await getFormatter();
  const { passages, readyCount, errorCount } = summarizeDocuments(list.documents);
  const used = usedPercent(list.storage_used_bytes, list.storage_limit_bytes);

  return (
    <KpiRow>
      <Kpi
        tone="dark"
        aria-label={t("storage")}
        label={t("storage")}
        value={t.rich("storageUsed", {
          value: toMegabytes(list.storage_used_bytes),
          unit: (chunks) => <span className="ml-1.5 text-unit">{chunks}</span>,
        })}
        caption={t("storageOf", { limit: toMegabytes(list.storage_limit_bytes) })}
        footer={<ProgressBar value={used / 100} on="dark" />}
      />
      <Kpi
        aria-label={t("passages")}
        label={
          <>
            <span className="sm:hidden">{t("passagesShort")}</span>
            <span className="hidden sm:inline">{t("passages")}</span>
          </>
        }
        value={format.number(passages)}
        caption={t("passagesFrom", { count: readyCount })}
      />
      <Kpi
        aria-label={t("attention")}
        label={t("attention")}
        value={format.number(errorCount)}
        caption={
          <span className="flex items-center gap-1.5">
            {errorCount > 0 && <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />}
            {t("attentionCount", { count: errorCount })}
          </span>
        }
      />
    </KpiRow>
  );
}

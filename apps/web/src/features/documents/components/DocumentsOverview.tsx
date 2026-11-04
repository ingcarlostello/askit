import { getTranslations } from "next-intl/server";
import { Card, EmptyState } from "@/components/ui";
import { isAnyInProgress } from "../documents.helpers";
import { listDocuments } from "../documents.service";
import { DocumentsList } from "./DocumentsList";
import { DocumentsLoadError } from "./DocumentsLoadError";
import { DocumentsRefresher } from "./DocumentsRefresher";
import { DocumentsSummary } from "./DocumentsSummary";

// Everything under the page title, read with the owner's session.
export async function DocumentsOverview() {
  const result = await listDocuments();
  if (!result.ok) return <DocumentsLoadError />;

  const list = result.value;
  const t = await getTranslations("documents.list");

  return (
    <div className="flex flex-col gap-3 sm:gap-4">
      <DocumentsSummary list={list} />
      <Card aria-labelledby="documents-list-title" className="flex flex-col gap-3 sm:gap-4">
        <div className="flex flex-col gap-1">
          <h2 id="documents-list-title" className="text-card-title">
            {t("title")}
          </h2>
          <p className="text-caption text-fg-muted">{t("subtitle")}</p>
        </div>
        {list.documents.length === 0 ? (
          <EmptyState message={t("emptyTitle")} detail={t("emptyDetail")} />
        ) : (
          <DocumentsList documents={list.documents} />
        )}
      </Card>
      <DocumentsRefresher isActive={isAnyInProgress(list.documents)} />
    </div>
  );
}

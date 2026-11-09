import { getTranslations } from "next-intl/server";
import { LoadError } from "@/components/LoadError";
import { Card } from "@/components/ui";
import { isAnyInProgress } from "../documents.helpers";
import { listDocuments } from "../documents.service";
import { AddDocumentsCard } from "./AddDocumentsCard";
import { DocumentsHeader } from "./DocumentsHeader";
import { DocumentsList } from "./DocumentsList";
import { DocumentsRefresher } from "./DocumentsRefresher";
import { DocumentsSummary } from "./DocumentsSummary";
import { DocumentsTitle } from "./DocumentsTitle";
import { DocumentsWorkspace } from "./DocumentsWorkspace";
import { PasteTextCard } from "./PasteTextCard";
import { PreparationGuide } from "./PreparationGuide";

// The whole page, read with the owner's session (design 2a). Tablet and
// desktop: "Add documents" beside the list (above it on tablet); mobile: the
// list first. On desktop the row uses the summary cards' three-column grid:
// "Add documents" takes the first column and the list the other two.
export async function DocumentsOverview() {
  const result = await listDocuments();
  const t = await getTranslations("documents.list");
  if (!result.ok) {
    return (
      <div className="flex flex-col gap-3 sm:gap-7">
        <DocumentsTitle />
        <LoadError message={t("loadError")} retryLabel={t("retry")} />
      </div>
    );
  }

  const list = result.value;

  return (
    <DocumentsWorkspace usedBytes={list.storage_used_bytes} limitBytes={list.storage_limit_bytes}>
      <div className="flex flex-col gap-3 sm:gap-7">
        <DocumentsHeader />
        <div className="flex flex-col gap-3 sm:gap-4">
          <DocumentsSummary list={list} />
          <div className="flex flex-wrap items-start gap-3 sm:gap-4 lg:grid lg:grid-cols-3">
            <Card
              aria-labelledby="documents-list-title"
              className="flex min-w-0 grow-2 basis-130 flex-col gap-3 sm:gap-4 lg:col-span-2"
            >
              <div className="flex flex-col gap-1">
                <h2 id="documents-list-title" className="text-card-title">
                  {t("title")}
                </h2>
                <p className="text-caption text-fg-muted">{t("subtitle")}</p>
              </div>
              <DocumentsList documents={list.documents} />
            </Card>
            <div className="flex min-w-0 grow basis-80 flex-col gap-3 sm:order-first sm:gap-4">
              <AddDocumentsCard guide={<PreparationGuide />} />
              <PasteTextCard />
            </div>
          </div>
        </div>
      </div>
      <DocumentsRefresher isActive={isAnyInProgress(list.documents)} />
    </DocumentsWorkspace>
  );
}

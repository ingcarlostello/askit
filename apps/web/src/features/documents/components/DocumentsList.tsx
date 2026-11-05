"use client";

import { useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { appIcons, Button, ConfirmDialog, EmptyState, SegmentedControl } from "@/components/ui";
import { SEARCH_PARAM, STATUS_FILTER_PARAM, STATUS_FILTERS } from "../documents.constants";
import { countByFilter, filterDocuments, matchesQuery, parseStatusFilter } from "../documents.helpers";
import type { DocumentItem, StatusFilter } from "../documents.types";
import { useDeleteDocument } from "../hooks/use-delete-document";
import { DocumentRow } from "./DocumentRow";
import { useDocumentsWorkspace } from "./DocumentsWorkspace";
import { UploadRow } from "./UploadRow";

// Rewrites one search param in place. Next keeps useSearchParams in sync with
// history.replaceState, and the server isn't asked again: the list is here.
function replaceParam(name: string, value: string) {
  const url = new URL(window.location.href);
  if (value) url.searchParams.set(name, value);
  else url.searchParams.delete(name);
  window.history.replaceState(null, "", url);
}

// Search by name and filter by status, both in the URL (rules, 11). Files
// uploading come first and count as in progress; a document being replaced
// shows as its upload until the new version arrives.
export function DocumentsList({ documents }: { documents: DocumentItem[] }) {
  const t = useTranslations("documents.list");
  const tDelete = useTranslations("documents.delete");
  const { uploads, cancel, openFilePicker, pickReplacement } = useDocumentsWorkspace();
  const deletion = useDeleteDocument();
  const searchParams = useSearchParams();
  const filter = parseStatusFilter(searchParams.get(STATUS_FILTER_PARAM));
  // Local too, so typing never waits for the URL to update.
  const [query, setQuery] = useState(searchParams.get(SEARCH_PARAM) ?? "");
  const Search = appIcons.search;

  if (documents.length === 0 && uploads.length === 0) {
    return (
      <EmptyState
        message={t("emptyTitle")}
        detail={t("emptyDetail")}
        action={
          <Button icon={appIcons.upload} onClick={openFilePicker} className="w-full sm:w-auto">
            {t("emptyAction")}
          </Button>
        }
      />
    );
  }

  const replaced = new Set(uploads.map((upload) => upload.replaces));
  const stored = documents.filter((document) => !replaced.has(document.id));
  const counts = countByFilter(stored);
  counts.all += uploads.length;
  counts.progress += uploads.length;
  const shownUploads =
    filter === "all" || filter === "progress"
      ? uploads.filter((upload) => matchesQuery(upload.name, query))
      : [];
  const shown = filterDocuments(stored, filter, query);

  return (
    <>
      <div className="flex flex-wrap items-center gap-3">
        <label className="relative min-w-0 grow basis-65">
          <span className="sr-only">{t("searchLabel")}</span>
          <input
            type="search"
            value={query}
            placeholder={t("searchPlaceholder")}
            onChange={(event) => {
              setQuery(event.target.value);
              replaceParam(SEARCH_PARAM, event.target.value.trim() ? event.target.value : "");
            }}
            className="h-12 w-full rounded-full bg-inset pr-5 pl-12 text-body text-fg placeholder:text-fg-muted"
          />
          <Search
            size={18}
            aria-hidden
            className="pointer-events-none absolute top-1/2 left-5 -translate-y-1/2 text-fg-muted"
          />
        </label>
        <SegmentedControl<StatusFilter>
          label={t("filterLabel")}
          value={filter}
          onValueChange={(value) => replaceParam(STATUS_FILTER_PARAM, value === "all" ? "" : value)}
          options={STATUS_FILTERS.map((value) => ({
            value,
            label: t(`filters.${value}`, { count: counts[value] }),
          }))}
        />
      </div>
      {shownUploads.length + shown.length > 0 ? (
        <ul className="flex flex-col gap-2">
          {shownUploads.map((upload) => (
            <UploadRow key={upload.key} upload={upload} onCancel={() => cancel(upload.key)} />
          ))}
          {shown.map((item) => (
            <DocumentRow
              key={item.id}
              item={item}
              onReplace={() => pickReplacement(item)}
              onDelete={() => deletion.ask(item)}
            />
          ))}
        </ul>
      ) : (
        <p className="rounded-lg bg-inset p-6 text-center text-body-sm text-fg-muted">
          {query.trim() ? t("noSearchMatch") : t("noMatch")}
        </p>
      )}
      <ConfirmDialog
        open={deletion.target !== null}
        title={tDelete("title", { name: deletion.target?.file_name ?? "" })}
        description={tDelete("body")}
        confirmLabel={deletion.isPending ? tDelete("deleting") : tDelete("confirm")}
        cancelLabel={tDelete("cancel")}
        onConfirm={deletion.confirm}
        onCancel={deletion.cancel}
        isPending={deletion.isPending}
        error={deletion.error ? tDelete(`errors.${deletion.error}`) : undefined}
      />
    </>
  );
}

"use client";

import { useTranslations } from "next-intl";
import type { ReactNode } from "react";
import { Card, UploadZone } from "@/components/ui";
import { cx } from "@/lib/cx";
import { ACCEPTED_EXTENSIONS } from "../documents.constants";
import { toMegabytes } from "@/utils/megabytes.utils";
import { useDocumentsWorkspace } from "./DocumentsWorkspace";
import { UploadNotices } from "./UploadNotices";

// "Add documents": the upload zone (paused when the storage is full) and,
// below it, the guide on preparing documents (passed in from the server).
export function AddDocumentsCard({ guide, className }: { guide: ReactNode; className?: string }) {
  const t = useTranslations("documents.add");
  const { addFiles, isFull, limitBytes } = useDocumentsWorkspace();

  return (
    <Card aria-labelledby="add-documents-title" className={cx("flex flex-col gap-4", className)}>
      <h2 id="add-documents-title" className="text-card-title">
        {t("title")}
      </h2>
      <div className="hidden sm:block">
        <UploadNotices on="card" />
      </div>
      <UploadZone
        title={
          <>
            <span className="sm:hidden">{t("choose")}</span>
            <span className="hidden sm:inline">{t("drop")}</span>
          </>
        }
        formats={t("formats", { limit: toMegabytes(limitBytes) })}
        accept={ACCEPTED_EXTENSIONS.join(",")}
        onFiles={addFiles}
        disabledTitle={isFull ? t("paused") : undefined}
      />
      {guide}
    </Card>
  );
}

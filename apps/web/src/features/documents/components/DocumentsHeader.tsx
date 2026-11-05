"use client";

import { useTranslations } from "next-intl";
import { appIcons, Button } from "@/components/ui";
import { useDocumentsWorkspace } from "./DocumentsWorkspace";
import { UploadNotices } from "./UploadNotices";

// The title with "Upload files" (full width on mobile). On mobile, notices
// show here, since the upload card sits below the list.
export function DocumentsHeader() {
  const t = useTranslations("documents");
  const { isFull, openFilePicker } = useDocumentsWorkspace();

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-3">
        <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>
        <Button icon={appIcons.upload} disabled={isFull} onClick={openFilePicker} className="w-full sm:w-auto">
          {t("upload.button")}
        </Button>
      </div>
      <div className="sm:hidden">
        <UploadNotices on="page" />
      </div>
    </div>
  );
}

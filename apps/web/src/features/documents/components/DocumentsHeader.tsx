"use client";

import { useTranslations } from "next-intl";
import { appIcons, Button, buttonStyles } from "@/components/ui";
import { cx } from "@/lib/cx";
import { PASTE_SECTION_ID } from "../documents.constants";
import { useDocumentsWorkspace } from "./DocumentsWorkspace";
import { UploadNotices } from "./UploadNotices";

// The title with "Paste text" (it scrolls to its card) and "Upload files";
// on mobile the two share the width. Notices show here on mobile, since the
// upload card sits below the list.
export function DocumentsHeader() {
  const t = useTranslations("documents");
  const { isFull, openFilePicker } = useDocumentsWorkspace();
  const half = "min-w-0 flex-1 sm:flex-none";

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-3">
        <h1 className="text-heading font-light sm:text-display">{t("title")}</h1>
        <div className="flex w-full gap-2 sm:w-auto">
          {isFull ? (
            <Button variant="secondary" disabled className={half}>
              {t("paste.button")}
            </Button>
          ) : (
            <a href={`#${PASTE_SECTION_ID}`} className={cx(buttonStyles({ variant: "secondary" }), half)}>
              {t("paste.button")}
            </a>
          )}
          <Button icon={appIcons.upload} disabled={isFull} onClick={openFilePicker} className={half}>
            {t("upload.button")}
          </Button>
        </div>
      </div>
      <div className="sm:hidden">
        <UploadNotices on="page" />
      </div>
    </div>
  );
}

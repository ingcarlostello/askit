"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import { cx } from "@/lib/cx";
import type { UploadErrorKey } from "../documents.constants";
import { toMegabytes } from "@/utils/megabytes.utils";
import { fileExtension, uploadErrorKey } from "../documents.helpers";
import { useDocumentsWorkspace } from "./DocumentsWorkspace";

// Reasons about the file's format, which come with the list of formats.
const FORMAT_REASONS: readonly UploadErrorKey[] = ["legacyFormat", "unsupportedFormat", "contentMismatch"];
const NOTICE = "flex flex-col gap-1 rounded-md border-l-3 px-4 py-3 text-body-sm";

// "10 MB full" (amber) and each file turned down (red), with what to do.
// White on the page's background, grey on a card.
export function UploadNotices({ on }: { on: "page" | "card" }) {
  const t = useTranslations("documents.upload");
  const { rejections, isFull, limitBytes } = useDocumentsWorkspace();
  const notices = useRef<HTMLDivElement>(null);

  // A file turned down can be far from where the owner is looking: the API
  // answers when the upload ends, and on mobile the notices sit above the list
  // while the upload zone is below it. The notice only exists after this
  // render, hence an effect. Only the copy on screen moves (one is hidden at
  // each width), and "nearest" keeps the page still if it's already in view.
  // Instant, not smooth: when the notice appears above the screen, Chrome's
  // scroll anchoring shifts the page and can cancel a smooth scroll halfway.
  useEffect(() => {
    if (rejections.length > 0 && notices.current?.checkVisibility()) {
      notices.current.scrollIntoView({ block: "nearest", behavior: "instant" });
    }
  }, [rejections]);

  if (!isFull && rejections.length === 0) return null;

  const limit = toMegabytes(limitBytes);
  const background = on === "page" ? "bg-raised" : "bg-control";

  return (
    <div ref={notices} className="flex scroll-my-4 flex-col gap-2">
      {isFull && (
        <div role="status" className={cx(NOTICE, background, "border-warning")}>
          <p className="font-medium">{t("fullTitle", { limit })}</p>
          <p>{t("fullBody")}</p>
        </div>
      )}
      {rejections.map(({ key, name, code }) => {
        const extension = fileExtension(name);
        const reason = uploadErrorKey(code, extension);
        return (
          <div key={key} role="alert" className={cx(NOTICE, background, "border-danger")}>
            <p className="font-medium wrap-anywhere">{t("rejectedTitle", { name })}</p>
            <p>{t(`errors.${reason}`, { extension: extension.slice(1) || "none", limit })}</p>
            {FORMAT_REASONS.includes(reason) && (
              <p className="text-caption text-fg-muted">{t("formats")}</p>
            )}
          </div>
        );
      })}
    </div>
  );
}

import { useTranslations } from "next-intl";
import { appIcons, IconButton, StatusBadge, type Status } from "@/components/ui";
import { ERROR_MESSAGE_KEYS } from "../documents.constants";
import { fileSize } from "../documents.helpers";
import type { DocumentItem, DocumentStatus } from "../documents.types";

// Shared with UploadRow: rows wrap, so on mobile the status drops below the name.
export const ROW = "flex flex-wrap items-center gap-x-4 gap-y-2.5 rounded-lg bg-inset py-2.5 pr-2.5 pl-3";
export const FORMAT_CHIP =
  "grid h-8 w-13 shrink-0 place-items-center rounded-md bg-raised text-caption font-medium uppercase";
export const NAME_BLOCK = "flex min-w-0 grow basis-55 flex-col gap-0.5";

// Queued and processing share the grey dot; the text tells them apart.
const BADGE: Record<DocumentStatus, Status> = {
  ready: "ready",
  pending: "processing",
  processing: "processing",
  error: "error",
};

type DocumentRowProps = { item: DocumentItem; onReplace: () => void; onDelete: () => void };

// Format, name, size and status, with "Replace" and "Delete". A document in
// error also says why and what to do.
export function DocumentRow({ item, onReplace, onDelete }: DocumentRowProps) {
  const t = useTranslations("documents");
  const size = fileSize(item.size_bytes);
  const sizeText = t(`row.size.${size.unit}`, { value: size.value });
  const errorCode = item.error_code ?? "PROCESSING_FAILED";

  const statusText = {
    ready: () => t("row.status.ready", { count: item.chunk_count }),
    pending: () => t("row.status.pending"),
    processing: () => t("row.status.processing"),
    error: () => t(errorCode === "PROCESSING_FAILED" ? "row.status.failed" : "row.status.unreadable"),
  }[item.status]();

  return (
    <li className={ROW}>
      <span className={FORMAT_CHIP}>{item.format}</span>
      <div className={NAME_BLOCK}>
        <span className="text-body wrap-anywhere">{item.file_name}</span>
        <span className="text-caption text-fg-muted">
          {item.source === "paste" ? t("row.pasted", { size: sizeText }) : sizeText}
        </span>
        {item.status === "error" && (
          <span className="text-label">{t(`row.errors.${ERROR_MESSAGE_KEYS[errorCode]}`)}</span>
        )}
      </div>
      <StatusBadge status={BADGE[item.status]} on="inset" className="shrink-0">
        {statusText}
      </StatusBadge>
      <div className="flex shrink-0 gap-1.5">
        <IconButton
          icon={appIcons.replace}
          label={t("upload.replace", { name: item.file_name })}
          on="inset"
          onClick={onReplace}
        />
        <IconButton
          icon={appIcons.delete}
          label={t("delete.button", { name: item.file_name })}
          on="inset"
          onClick={onDelete}
        />
      </div>
    </li>
  );
}

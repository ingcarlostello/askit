import { useTranslations } from "next-intl";
import { StatusBadge, type Status } from "@/components/ui";
import { ERROR_MESSAGE_KEYS } from "../documents.constants";
import { fileSize } from "../documents.helpers";
import type { DocumentItem, DocumentStatus } from "../documents.types";

// Queued and processing share the grey dot; the text tells them apart.
const BADGE: Record<DocumentStatus, Status> = {
  ready: "ready",
  pending: "processing",
  processing: "processing",
  error: "error",
};

// Format, name, size and status; a document in error also says why and what
// to do. Rows wrap, so on mobile the status drops below the name.
export function DocumentRow({ item }: { item: DocumentItem }) {
  const t = useTranslations("documents.row");
  const size = fileSize(item.size_bytes);
  const sizeText = t(`size.${size.unit}`, { value: size.value });
  const errorCode = item.error_code ?? "PROCESSING_FAILED";

  const statusText = {
    ready: () => t("status.ready", { count: item.chunk_count }),
    pending: () => t("status.pending"),
    processing: () => t("status.processing"),
    error: () => t(errorCode === "PROCESSING_FAILED" ? "status.failed" : "status.unreadable"),
  }[item.status]();

  return (
    <li className="flex flex-wrap items-center gap-x-4 gap-y-2.5 rounded-lg bg-inset py-2.5 pr-2.5 pl-3">
      <span className="grid h-8 w-13 shrink-0 place-items-center rounded-md bg-raised text-caption font-medium uppercase">
        {item.format}
      </span>
      <div className="flex min-w-0 grow basis-55 flex-col gap-0.5">
        <span className="text-body wrap-anywhere">{item.file_name}</span>
        <span className="text-caption text-fg-muted">
          {item.source === "paste" ? t("pasted", { size: sizeText }) : sizeText}
        </span>
        {item.status === "error" && (
          <span className="text-label">{t(`errors.${ERROR_MESSAGE_KEYS[errorCode]}`)}</span>
        )}
      </div>
      <StatusBadge status={BADGE[item.status]} on="inset" className="shrink-0">
        {statusText}
      </StatusBadge>
    </li>
  );
}

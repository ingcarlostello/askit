import { useTranslations } from "next-intl";
import { appIcons, IconButton, StatusBadge } from "@/components/ui";
import { fileExtension, fileSize } from "../documents.helpers";
import type { UploadItem } from "../hooks/use-document-uploads";
import { FORMAT_CHIP, NAME_BLOCK, ROW } from "./DocumentRow";

// A file on its way to the API: a lime bar, "Uploading · 64%" and Cancel.
// It exists only in the browser (plan, Phase 4).
export function UploadRow({ upload, onCancel }: { upload: UploadItem; onCancel: () => void }) {
  const t = useTranslations("documents");
  const size = fileSize(upload.size);

  return (
    <li className={ROW}>
      <span className={FORMAT_CHIP}>{fileExtension(upload.name).slice(1)}</span>
      <div className={NAME_BLOCK}>
        <span className="text-body wrap-anywhere">{upload.name}</span>
        <span className="text-caption text-fg-muted">{t(`row.size.${size.unit}`, { value: size.value })}</span>
        <span aria-hidden className="mt-1.5 block h-1.5 overflow-hidden rounded-full bg-raised">
          <span className="block h-full rounded-full bg-lime" style={{ width: `${upload.sent * 100}%` }} />
        </span>
      </div>
      <StatusBadge status="processing" on="inset" className="shrink-0">
        {t("upload.uploading", { sent: upload.sent })}
      </StatusBadge>
      <IconButton
        icon={appIcons.close}
        label={t("upload.cancel", { name: upload.name })}
        on="inset"
        onClick={onCancel}
      />
    </li>
  );
}

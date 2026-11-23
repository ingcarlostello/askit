"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { createPortal } from "react-dom";
import { appIcons, Button, Card, IconButton } from "@/components/ui";
import { BOTTOM_BAR_ACTIONS_ID } from "@/features/dashboard/dashboard.constants";
import { cx } from "@/lib/cx";
import { WidgetPreview } from "./WidgetPreview";
import { useWidgetSettings } from "./WidgetSettingsForm";

// «Guardar cambios» and whether everything is saved (design 2f): on a desktop,
// a card under the preview that stays at the bottom of the screen until the
// page reaches it.
export function SaveCard() {
  return (
    <Card className="hidden flex-wrap items-center justify-between gap-x-4 gap-y-3 sm:py-4 lg:sticky lg:bottom-4 lg:z-10 lg:flex lg:shadow-bottom-bar">
      <SaveStatus className="flex-1 basis-40" />
      <SaveButton />
    </Card>
  );
}

// Below a desktop: a bar of its own at the bottom of a tablet's screen, and on
// a phone, above the sections in the bottom bar. Both open the preview.
export function SaveBar() {
  const t = useTranslations("widgetLink.preview");
  const [isPreviewOpen, setPreviewOpen] = useState(false);
  // The phone's bottom bar's slot for the page's actions, once in the page.
  const bottomBarSlot = useSyncExternalStore(
    noSubscription,
    () => document.getElementById(BOTTOM_BAR_ACTIONS_ID),
    () => null,
  );
  const previewButton = (
    <Button
      variant="secondary"
      icon={appIcons.preview}
      aria-haspopup="dialog"
      onClick={() => setPreviewOpen(true)}
      className="flex-1 sm:flex-none"
    >
      {t("title")}
    </Button>
  );

  return (
    <>
      {/* Its negative margin takes the page's bottom padding, so it ends at
          the bottom too. */}
      <div className="sticky bottom-0 z-10 -mx-6 mt-3 hidden flex-wrap items-center gap-x-4 gap-y-3 rounded-t-xl bg-card px-6 pt-3 pb-4 shadow-bottom-bar sm:-mb-10 sm:flex lg:hidden">
        <SaveStatus className="flex-1 basis-50" />
        {previewButton}
        <SaveButton />
      </div>
      {bottomBarSlot &&
        createPortal(
          <div className="flex flex-col gap-2.5 border-b border-separator px-4 py-3">
            <SaveStatus />
            <div className="flex gap-2">
              {previewButton}
              <SaveButton className="flex-1" />
            </div>
          </div>,
          bottomBarSlot,
        )}
      <PreviewSheet open={isPreviewOpen} onClose={() => setPreviewOpen(false)} closeLabel={t("close")} />
    </>
  );
}

function noSubscription() {
  return () => {};
}

// Everything saved, changes waiting, or no name to publish with yet.
function SaveStatus({ className }: { className?: string }) {
  const t = useTranslations("widgetLink.save");
  const { isDirty, canPublish } = useWidgetSettings();
  const status = !canPublish ? "locked" : isDirty ? "dirty" : "clean";

  return (
    <p role="status" className={cx("flex min-w-0 items-start gap-2 text-label", status !== "dirty" && "text-fg-muted", className)}>
      {status === "dirty" && <span aria-hidden className="mt-1.25 size-2 shrink-0 rounded-full bg-warning" />}
      {t(status)}
    </p>
  );
}

function SaveButton({ className }: { className?: string }) {
  const t = useTranslations("widgetLink.save");
  const { save, isDirty, isSaving, canPublish } = useWidgetSettings();

  return (
    <Button onClick={save} disabled={!canPublish || !isDirty || isSaving} className={className}>
      {isSaving ? t("saving") : t("save")}
    </Button>
  );
}

type PreviewSheetProps = { open: boolean; onClose: () => void; closeLabel: string };

// The preview in a bottom sheet over the page, at most 640px wide on a
// tablet, as the Assistant's (design 2d). A native modal <dialog> handles
// focus, Escape and the inert page behind it.
function PreviewSheet({ open, onClose, closeLabel }: PreviewSheetProps) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (open && dialog && !dialog.open) dialog.showModal();
    if (!open && dialog?.open) dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      aria-labelledby="preview-sheet-title"
      onClose={onClose}
      onClick={(event) => {
        // A click on the backdrop lands on the dialog element itself.
        if (event.target === event.currentTarget) onClose();
      }}
      className="mx-0 mt-auto mb-0 max-h-[86dvh] w-full max-w-full overflow-y-auto rounded-t-xl bg-card p-0 text-fg shadow-popover backdrop:bg-scrim sm:mx-auto sm:max-w-160"
    >
      <div className="flex flex-col gap-3.5 px-4 pt-2 pb-[max(--spacing(6),env(safe-area-inset-bottom))]">
        <span aria-hidden className="h-1 w-9 self-center rounded-full bg-inset" />
        {open && (
          <WidgetPreview
            titleId="preview-sheet-title"
            action={<IconButton icon={appIcons.close} label={closeLabel} size={44} onClick={onClose} />}
          />
        )}
      </div>
    </dialog>
  );
}

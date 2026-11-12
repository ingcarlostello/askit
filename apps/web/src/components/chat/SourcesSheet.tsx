"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import { appIcons, IconButton } from "@/components/ui";
import type { ChatNamespace, ChatTextValues, SourcesView } from "./chat.types";
import { SourcesPanel } from "./SourcesPanel";

const TITLE_ID = "sources-sheet-title";

type SourcesSheetProps = {
  namespace: ChatNamespace;
  values?: ChatTextValues;
  open: boolean;
  view: SourcesView | null;
  onToggle: (index: number) => void;
  onClose: () => void;
};

// Tablet and mobile: the sources in a bottom sheet over the chat (design 2b),
// centered and at most 640px wide on tablet. A native modal <dialog> handles
// focus, Escape and the inert page behind it, and gives the focus back to the
// source that opened it.
export function SourcesSheet({ namespace, values, open, view, onToggle, onClose }: SourcesSheetProps) {
  const t = useTranslations(`${namespace}.sources`);
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
      // The passage that was clicked gets the focus, not the close button.
      dialog.querySelector<HTMLElement>('[aria-expanded="true"]')?.focus();
    }
    if (!open && dialog.open) dialog.close();
  }, [open]);

  return (
    <dialog
      ref={ref}
      aria-labelledby={TITLE_ID}
      onClose={onClose}
      onClick={(e) => {
        // A click on the backdrop lands on the dialog element itself.
        if (e.target === e.currentTarget) onClose();
      }}
      className="mx-0 mt-auto mb-0 max-h-[86dvh] w-full max-w-full overflow-y-auto rounded-t-xl bg-card p-0 text-fg shadow-popover backdrop:bg-scrim sm:mx-auto sm:max-w-160"
    >
      <div className="flex flex-col gap-3.5 px-4 pt-2 pb-[max(--spacing(6),env(safe-area-inset-bottom))]">
        <span aria-hidden className="h-1 w-9 self-center rounded-full bg-inset" />
        <SourcesPanel
          namespace={namespace}
          values={values}
          titleId={TITLE_ID}
          view={view}
          onToggle={onToggle}
          action={<IconButton icon={appIcons.close} label={t("close", values)} size={44} onClick={onClose} />}
        />
      </div>
    </dialog>
  );
}

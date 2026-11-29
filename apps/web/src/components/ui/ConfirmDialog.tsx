"use client";

import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { Button } from "./Button";
import { TextInput } from "./TextInput";

type ConfirmDialogProps = {
  open: boolean;
  title: string;
  description: string;
  confirmLabel: string;
  cancelLabel: string;
  onConfirm: () => void;
  onCancel: () => void;
  /** While the action runs: both buttons wait. */
  isPending?: boolean;
  /** Already translated; shown above the buttons. */
  error?: string;
  /** What the action does in full, under the description (design 2j). */
  details?: ReactNode;
  /** A word to type before confirming (design 2j): ELIMINAR, DELETE. Its
   * label names it; any case counts. */
  confirmWord?: { word: string; label: string };
};

// A question before something that can't be undone. A native modal <dialog>
// handles focus, Escape and the inert background. A bottom sheet on mobile
// (confirm on top), a centered card from tablet up (confirm on the right).
export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  cancelLabel,
  onConfirm,
  onCancel,
  isPending = false,
  error,
  details,
  confirmWord,
}: ConfirmDialogProps) {
  const ref = useRef<HTMLDialogElement>(null);
  const wordRef = useRef<HTMLInputElement>(null);
  const titleId = useId();
  const descriptionId = useId();
  const [typed, setTyped] = useState("");
  const isWordTyped = !confirmWord || typed.trim().toUpperCase() === confirmWord.word.toUpperCase();

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
      // The word comes next, even when a link in the details comes first.
      wordRef.current?.focus();
    }
    if (!open && dialog.open) dialog.close();
  }, [open]);

  // Each time it opens, the word is typed again.
  const [wasOpen, setWasOpen] = useState(open);
  if (open !== wasOpen) {
    setWasOpen(open);
    if (open) setTyped("");
  }

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      aria-describedby={descriptionId}
      onClose={onCancel}
      onClick={(e) => {
        // A click on the backdrop lands on the dialog element itself.
        if (e.target === e.currentTarget && !isPending) onCancel();
      }}
      className="mx-0 mt-auto mb-0 w-full max-w-full rounded-t-xl bg-card p-0 text-fg shadow-popover backdrop:bg-scrim sm:m-auto sm:max-w-110 sm:rounded-xl"
    >
      <div className="flex flex-col gap-3 px-4 pt-6 pb-[max(--spacing(5),env(safe-area-inset-bottom))] sm:p-6">
        <h2 id={titleId} className="text-card-title wrap-anywhere">
          {title}
        </h2>
        <p id={descriptionId} className="text-body-sm text-fg-muted">
          {description}
        </p>
        {details}
        {confirmWord && (
          <TextInput
            ref={wordRef}
            label={confirmWord.label}
            value={typed}
            onChange={(event) => setTyped(event.target.value)}
            autoComplete="off"
            autoCapitalize="characters"
            spellCheck={false}
            disabled={isPending}
            className="mt-1"
          />
        )}
        {error && (
          <p role="alert" className="flex items-center gap-2 text-label">
            <span aria-hidden className="size-2 shrink-0 rounded-full bg-danger" />
            {error}
          </p>
        )}
        <div className="mt-2 flex flex-col gap-2 sm:mt-3 sm:flex-row-reverse">
          <Button onClick={onConfirm} disabled={isPending || !isWordTyped}>
            {confirmLabel}
          </Button>
          <Button variant="secondary" onClick={onCancel} disabled={isPending}>
            {cancelLabel}
          </Button>
        </div>
      </div>
    </dialog>
  );
}

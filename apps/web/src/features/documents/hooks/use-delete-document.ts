"use client";

import { useState, useTransition } from "react";
import { deleteDocumentAction } from "../actions/delete-document.action";
import type { DeleteError, DocumentItem } from "../documents.types";

// The document waiting for "Delete document" in the confirmation dialog.
// The dialog closes once the action has refreshed the list without it.
export function useDeleteDocument() {
  const [target, setTarget] = useState<DocumentItem | null>(null);
  const [error, setError] = useState<DeleteError | null>(null);
  const [isPending, startTransition] = useTransition();

  function ask(document: DocumentItem) {
    setError(null);
    setTarget(document);
  }

  function cancel() {
    if (!isPending) setTarget(null);
  }

  function confirm() {
    if (!target) return;
    startTransition(async () => {
      const result = await deleteDocumentAction(target.id);
      if (result.ok) setTarget(null);
      else setError(result.error);
    });
  }

  return { target, error, isPending, ask, cancel, confirm };
}

"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { deleteDocumentSchema } from "../documents.schemas";
import { deleteDocument } from "../documents.service";
import type { DeleteError } from "../documents.types";

// "Delete document" in the confirmation dialog. The id comes from the browser,
// so it is checked here; the API only deletes it if it is the owner's.
export async function deleteDocumentAction(documentId: string): Promise<Result<void, DeleteError>> {
  const parsed = deleteDocumentSchema.safeParse({ documentId });
  if (!parsed.success) return { ok: false, error: "failed" };

  const result = await deleteDocument(parsed.data.documentId);
  if (result.ok) refresh();
  return result;
}

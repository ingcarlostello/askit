import "server-only";
import { apiDeleteAsOwner, apiGet, apiPostAsOwner, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import { pasteErrorKey } from "./documents.helpers";
import type { PasteTextInput } from "./documents.schemas";
import type { DeleteError, DocumentList, PasteFormError } from "./documents.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The owner's documents, newest first, and the storage they use. The session
// is checked again here, next to the data (ADR 0004).
export async function listDocuments(): Promise<Result<DocumentList, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/documents", token);
}

// Saves a pasted text as a Markdown document, queued for processing.
export async function pasteText(input: PasteTextInput): Promise<Result<void, PasteFormError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "signedOut" };
  const result = await apiPostAsOwner("/documents/text", input, token);
  return result.ok ? { ok: true, value: undefined } : { ok: false, error: pasteErrorKey(result.error.code) };
}

// Deletes a document, its chunks and its original (the API does all three).
export async function deleteDocument(documentId: string): Promise<Result<void, DeleteError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: "signedOut" };
  const result = await apiDeleteAsOwner(`/documents/${encodeURIComponent(documentId)}`, token);
  // Already gone (deleted in another tab, say): that is what the owner wanted.
  if (result.ok || result.error.code === "DOCUMENT_NOT_FOUND") return { ok: true, value: undefined };
  return { ok: false, error: result.error.code === "UNAUTHORIZED" ? "signedOut" : "failed" };
}

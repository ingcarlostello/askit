import "server-only";
import { apiGet, type ApiError } from "@/lib/api/client";
import { getSessionToken } from "@/lib/auth/session";
import type { Result } from "@/lib/result.types";
import type { DocumentList } from "./documents.types";

const SIGNED_OUT: ApiError = { code: "UNAUTHORIZED" };

// The owner's documents, newest first, and the storage they use. The session
// is checked again here, next to the data (ADR 0004).
export async function listDocuments(): Promise<Result<DocumentList, ApiError>> {
  const token = await getSessionToken();
  if (token === null) return { ok: false, error: SIGNED_OUT };
  return apiGet("/documents", token);
}

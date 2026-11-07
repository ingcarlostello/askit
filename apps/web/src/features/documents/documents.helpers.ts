// Pure helpers of the Documents screen: no I/O, no clock (rules, 9).
import {
  ACCEPTED_EXTENSIONS,
  BYTES_PER_KB,
  BYTES_PER_MB,
  LEGACY_OFFICE_EXTENSIONS,
  STATUS_FILTERS,
  UPLOAD_ERROR_KEYS,
  type UploadErrorKey,
  type UploadProblem,
} from "./documents.constants";
import type { DocumentItem, DocumentStatus, PasteFormError, StatusFilter } from "./documents.types";

const IN_PROGRESS: readonly DocumentStatus[] = ["pending", "processing"];

// The filter a document falls under: queued and processing are "in progress".
function statusGroup(status: DocumentStatus): Exclude<StatusFilter, "all"> {
  if (status === "ready" || status === "error") return status;
  return "progress";
}

// Lower case without accents, so "menu" finds "Menú".
function normalize(text: string): string {
  return text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

// What the summary cards show. Only ready documents answer questions, so only
// their passages count (one being re-indexed keeps its old ones meanwhile).
export function summarizeDocuments(
  documents: readonly Pick<DocumentItem, "status" | "chunk_count">[],
): { passages: number; readyCount: number; errorCount: number } {
  const ready = documents.filter((d) => d.status === "ready");
  return {
    passages: ready.reduce((sum, d) => sum + d.chunk_count, 0),
    readyCount: ready.length,
    errorCount: documents.filter((d) => d.status === "error").length,
  };
}

export function matchesQuery(text: string, query: string): boolean {
  const wanted = normalize(query.trim());
  return wanted === "" || normalize(text).includes(wanted);
}

export function filterDocuments<T extends Pick<DocumentItem, "status" | "file_name">>(
  documents: readonly T[],
  filter: StatusFilter,
  query: string,
): T[] {
  return documents.filter(
    (d) =>
      (filter === "all" || statusGroup(d.status) === filter) && matchesQuery(d.file_name, query),
  );
}

export function countByFilter(
  documents: readonly Pick<DocumentItem, "status">[],
): Record<StatusFilter, number> {
  const counts: Record<StatusFilter, number> = { all: documents.length, ready: 0, progress: 0, error: 0 };
  for (const d of documents) counts[statusGroup(d.status)] += 1;
  return counts;
}

// The filter in the URL; anything unknown shows everything.
export function parseStatusFilter(value: string | null): StatusFilter {
  return STATUS_FILTERS.find((filter) => filter === value) ?? "all";
}

// Whether the list should keep refreshing.
export function isAnyInProgress(documents: readonly { status: DocumentStatus }[]): boolean {
  return documents.some((d) => IN_PROGRESS.includes(d.status));
}

// One decimal; a few kilobytes still count as 0.1 MB rather than 0.
export function toMegabytes(bytes: number): number {
  if (bytes <= 0) return 0;
  return Math.max(0.1, Math.round((bytes / BYTES_PER_MB) * 10) / 10);
}

// A file's size in whole KB, or in MB from 1 MB up.
export function fileSize(bytes: number): { unit: "kb" | "mb"; value: number } {
  const kilobytes = Math.round(bytes / BYTES_PER_KB);
  if (kilobytes >= BYTES_PER_MB / BYTES_PER_KB) return { unit: "mb", value: toMegabytes(bytes) };
  return { unit: "kb", value: Math.max(1, kilobytes) };
}

// Width of the storage bar, 0 to 100.
export function usedPercent(used: number, limit: number): number {
  if (limit <= 0) return 0;
  return Math.min(100, Math.max(0, (used / limit) * 100));
}

// ".pdf" from "Carta.PDF". Empty with no dot, for a hidden file like ".env",
// or for a name ending in a dot.
export function fileExtension(name: string): string {
  const dot = name.lastIndexOf(".");
  if (dot <= 0 || dot === name.length - 1) return "";
  return name.slice(dot).toLowerCase();
}

// The first reason a file can't be uploaded, before sending it: its format,
// an empty file, or no room left (the API checks it all again).
export function checkUpload(
  file: { name: string; size: number },
  roomBytes: number,
): UploadProblem | null {
  const extension = fileExtension(file.name);
  if (LEGACY_OFFICE_EXTENSIONS.includes(extension)) return "LEGACY_FORMAT";
  if (!ACCEPTED_EXTENSIONS.includes(extension)) return "UNSUPPORTED_FORMAT";
  if (file.size === 0) return "EMPTY_FILE";
  if (file.size > roomBytes) return "NO_ROOM";
  return null;
}

// Which message explains a rejected upload.
export function uploadErrorKey(code: string, extension: string): UploadErrorKey {
  if (code === "UNSUPPORTED_FORMAT" && LEGACY_OFFICE_EXTENSIONS.includes(extension)) {
    return "legacyFormat";
  }
  return UPLOAD_ERROR_KEYS[code] ?? "failed";
}

// Which message explains why a pasted text wasn't saved. The web's server
// calls the API, so even a network error is on Askit's side: "failed".
export function pasteErrorKey(code: string): PasteFormError {
  if (code === "STORAGE_LIMIT_REACHED" || code === "REQUEST_TOO_LARGE") return "noRoom";
  if (code === "UNAUTHORIZED") return "signedOut";
  return "failed";
}

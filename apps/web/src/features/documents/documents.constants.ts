import type { DocumentErrorCode } from "./documents.types";

// The list's status filter and search, kept in the URL (?status=…&q=…) so a
// view can be shared and survives a reload (rules, 11).
export const STATUS_FILTERS = ["all", "ready", "progress", "error"] as const;
export const STATUS_FILTER_PARAM = "status";
export const SEARCH_PARAM = "q";

// A pasted text, as the API takes it (apps/api, documents/constants.py).
export const PASTE_TITLE_MAX_LENGTH = 120;
export const PASTE_TEXT_MAX_CHARS = 200_000;
// The "Paste text" card, which the header's button scrolls to.
export const PASTE_SECTION_ID = "paste-text";

// "How to prepare your documents", from best to worst (plan, 5.4). The last
// one, a scanned PDF, can't be read.
export const GUIDE_ITEMS = ["markdown", "word", "sheet", "text", "pdf", "slides", "scanned"] as const;

// How often the list is read again while a document is queued or processing.
export const REFRESH_INTERVAL_MS = 4000;

// As the API counts storage: 1 MB = 1,048,576 bytes (plan, 10.3).
export const BYTES_PER_KB = 1024;
export const BYTES_PER_MB = 1024 * 1024;

// What the API accepts (apps/api, ingestion/constants.py), checked here first
// so a wrong file is turned down before it uploads.
export const ACCEPTED_EXTENSIONS: readonly string[] = [
  ".pdf",
  ".docx",
  ".pptx",
  ".xlsx",
  ".csv",
  ".md",
  ".txt",
];
// Old Office formats: the owner saves them as .docx, .xlsx or .pptx.
export const LEGACY_OFFICE_EXTENSIONS: readonly string[] = [".doc", ".xls", ".ppt"];

export type UploadProblem = "LEGACY_FORMAT" | "UNSUPPORTED_FORMAT" | "EMPTY_FILE" | "NO_ROOM";
export type UploadErrorKey =
  | "legacyFormat"
  | "unsupportedFormat"
  | "contentMismatch"
  | "fileUnreadable"
  | "emptyFile"
  | "invalidName"
  | "noRoom"
  | "signedOut"
  | "network"
  | "failed";

// The message (documents.upload.errors.*) for a problem found here or an
// error code from the API. Only a request with no answer at all blames the
// connection; any other code is on Askit's side and shows "failed".
export const UPLOAD_ERROR_KEYS: Partial<Record<string, UploadErrorKey>> = {
  LEGACY_FORMAT: "legacyFormat",
  UNSUPPORTED_FORMAT: "unsupportedFormat",
  CONTENT_MISMATCH: "contentMismatch",
  FILE_UNREADABLE: "fileUnreadable",
  EMPTY_FILE: "emptyFile",
  INVALID_FILE_NAME: "invalidName",
  NO_ROOM: "noRoom",
  STORAGE_LIMIT_REACHED: "noRoom",
  REQUEST_TOO_LARGE: "noRoom",
  UNAUTHORIZED: "signedOut",
  NETWORK_ERROR: "network",
};

// The message (documents.errors.*) for each reason the API stores on a
// document in error; the API's list of codes is closed, so none is missing.
export const ERROR_MESSAGE_KEYS = {
  UNSUPPORTED_FORMAT: "unsupportedFormat",
  CONTENT_MISMATCH: "contentMismatch",
  FILE_UNREADABLE: "fileUnreadable",
  NO_EXTRACTABLE_TEXT: "noExtractableText",
  PROCESSING_FAILED: "processingFailed",
} as const satisfies Record<DocumentErrorCode, string>;

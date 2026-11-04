import type { DocumentErrorCode } from "./documents.types";

// The list's status filter and search, kept in the URL (?status=…&q=…) so a
// view can be shared and survives a reload (rules, 11).
export const STATUS_FILTERS = ["all", "ready", "progress", "error"] as const;
export const STATUS_FILTER_PARAM = "status";
export const SEARCH_PARAM = "q";

// How often the list is read again while a document is queued or processing.
export const REFRESH_INTERVAL_MS = 4000;

// As the API counts storage: 1 MB = 1,048,576 bytes (plan, 10.3).
export const BYTES_PER_KB = 1024;
export const BYTES_PER_MB = 1024 * 1024;

// The message (documents.errors.*) for each reason the API stores on a
// document in error; the API's list of codes is closed, so none is missing.
export const ERROR_MESSAGE_KEYS = {
  UNSUPPORTED_FORMAT: "unsupportedFormat",
  CONTENT_MISMATCH: "contentMismatch",
  FILE_UNREADABLE: "fileUnreadable",
  NO_EXTRACTABLE_TEXT: "noExtractableText",
  PROCESSING_FAILED: "processingFailed",
} as const satisfies Record<DocumentErrorCode, string>;

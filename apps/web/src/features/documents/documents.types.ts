import type { components } from "@/lib/api/schema";
import type { STATUS_FILTERS } from "./documents.constants";

// From the API's OpenAPI schema, never described by hand (rules, 7).
export type DocumentItem = components["schemas"]["DocumentOut"];
export type DocumentList = components["schemas"]["DocumentListOut"];
export type DocumentStatus = components["schemas"]["DocumentStatus"];
export type DocumentErrorCode = components["schemas"]["DocumentErrorCode"];

export type StatusFilter = (typeof STATUS_FILTERS)[number];

// The "Paste text" form. Each error is a key under documents.paste.errors.
export type PasteField = "title" | "text";
export type PasteFieldError =
  | "titleRequired"
  | "titleTooLong"
  | "titleInvalid"
  | "textRequired"
  | "textTooLong";
export type PasteFormError = "noRoom" | "signedOut" | "failed";
export type PasteTextState =
  | { status: "idle" }
  | { status: "saved" }
  | {
      status: "error";
      fieldErrors: Partial<Record<PasteField, PasteFieldError>>;
      formError?: PasteFormError;
      // What the owner typed, so the form doesn't empty itself on error.
      values: { title: string; text: string };
    };

// Why a document couldn't be deleted: a key under documents.delete.errors.
export type DeleteError = "signedOut" | "failed";

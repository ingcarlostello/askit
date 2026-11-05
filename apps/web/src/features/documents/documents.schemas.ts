import { z } from "zod";
import { PASTE_TEXT_MAX_CHARS, PASTE_TITLE_MAX_LENGTH } from "./documents.constants";

// The same rules as the API's PasteTextRequest, checked first so the form can
// say what to fix. Each error message is a key under documents.paste.errors.
export const pasteTextSchema = z.object({
  title: z
    .string()
    .trim()
    .min(1, { error: "titleRequired" })
    .max(PASTE_TITLE_MAX_LENGTH, { error: "titleTooLong" })
    // One line: no line breaks or other control characters.
    .regex(/^\P{Cc}+$/u, { error: "titleInvalid" }),
  text: z
    .string()
    .trim()
    .min(1, { error: "textRequired" })
    .max(PASTE_TEXT_MAX_CHARS, { error: "textTooLong" }),
});

export type PasteTextInput = z.infer<typeof pasteTextSchema>;

export const deleteDocumentSchema = z.object({ documentId: z.uuid() });

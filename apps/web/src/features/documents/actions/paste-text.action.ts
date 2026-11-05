"use server";

import { refresh } from "next/cache";
import { pasteTextSchema } from "../documents.schemas";
import { pasteText } from "../documents.service";
import type { PasteField, PasteFieldError, PasteTextState } from "../documents.types";

function text(formData: FormData, key: string): string {
  const value = formData.get(key);
  return typeof value === "string" ? value : "";
}

// "Save as a document": checks the form, saves it through the API with the
// owner's session and refreshes the page, where it shows as queued.
export async function pasteTextAction(
  _previous: PasteTextState,
  formData: FormData,
): Promise<PasteTextState> {
  const values = { title: text(formData, "title"), text: text(formData, "text") };
  const parsed = pasteTextSchema.safeParse(values);

  if (!parsed.success) {
    const fieldErrors: Partial<Record<PasteField, PasteFieldError>> = {};
    for (const issue of parsed.error.issues) {
      const field = issue.path[0];
      if (field === "title" || field === "text") {
        // The schema only uses keys from PasteFieldError as messages.
        fieldErrors[field] ??= issue.message as PasteFieldError;
      }
    }
    return { status: "error", fieldErrors, values };
  }

  const result = await pasteText(parsed.data);
  if (!result.ok) return { status: "error", fieldErrors: {}, formError: result.error, values };
  refresh();
  return { status: "saved" };
}

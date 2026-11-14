import { z } from "zod";
import { CONTACT_CHOICES, GREETING_MAX_CHARS, NAME_MAX_CHARS } from "./assistant.constants";
import { contactError, hasHiddenCharacters, normalizeText } from "./assistant.helpers";
import type { AssistantField, AssistantInput, FieldError, FieldErrors } from "./assistant.types";

function ownerText(maxChars: number, allowsLineBreaks = false) {
  return z
    .string()
    .transform(normalizeText)
    .refine((text) => text.length <= maxChars, { error: "tooLong" })
    .refine((text) => !hasHiddenCharacters(text, allowsLineBreaks), { error: "hiddenCharacters" })
    .transform((text) => text || null);
}

const contactSchema = z
  .object({ kind: z.enum(CONTACT_CHOICES), value: z.string() })
  .superRefine(({ kind, value }, ctx) => {
    const error = contactError(kind, value);
    if (error) ctx.addIssue({ code: "custom", message: error });
  })
  .transform(({ kind, value }) => (kind === "none" ? null : { kind, value: normalizeText(value) }));

// The Assistant's form with the API's rules (assistant/schemas.py), so it can
// say what to fix, turned into what PUT /assistant takes. Each message is a
// FieldError.
export const assistantFormSchema = z.object({
  name: ownerText(NAME_MAX_CHARS),
  greeting_en: ownerText(GREETING_MAX_CHARS, true),
  greeting_es: ownerText(GREETING_MAX_CHARS, true),
  contact: contactSchema,
}) satisfies z.ZodType<AssistantInput, unknown>;

const FIELDS: readonly AssistantField[] = ["name", "greeting_en", "greeting_es", "contact"];
const FIELD_ERRORS: readonly FieldError[] = ["tooLong", "hiddenCharacters", "missing", "invalid"];

// The first reason each field can't be saved, from the schema's issues.
export function fieldErrorsOf(issues: z.ZodError["issues"]): FieldErrors {
  const errors: FieldErrors = {};
  for (const { path, message } of issues) {
    const field = FIELDS.find((name) => name === path[0]);
    const error = FIELD_ERRORS.find((reason) => reason === message);
    if (field && error) errors[field] ??= error;
  }
  return errors;
}

import { z } from "zod";
import {
  CONTACT_CHOICES,
  GREETING_MAX_CHARS,
  NAME_MAX_CHARS,
  SUGGESTION_MODES,
  SUGGESTION_SLOTS,
} from "./assistant.constants";
import {
  contactError,
  hasHiddenCharacters,
  normalizeText,
  questionErrors,
  toOwnerQuestions,
} from "./assistant.helpers";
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

// Askit's suggestions (null), or the owner's slots with the empty ones left
// out; [] when all of them are empty.
const suggestionsSchema = z
  .object({
    mode: z.enum(SUGGESTION_MODES),
    slots: z.array(z.object({ en: z.string(), es: z.string() })).max(SUGGESTION_SLOTS),
  })
  .superRefine(({ mode, slots }, ctx) => {
    if (mode === "askit") return;
    questionErrors(slots).forEach((error, index) => {
      if (error) ctx.addIssue({ code: "custom", path: ["slots", index], message: error.reason });
    });
  })
  .transform(({ mode, slots }) => (mode === "askit" ? null : toOwnerQuestions(slots)));

// The Assistant's form with the API's rules (assistant/schemas.py), so it can
// say what to fix, turned into what PUT /assistant takes. Each message is a
// FieldError, or a QuestionError's reason for a suggested question.
export const assistantFormSchema = z
  .object({
    name: ownerText(NAME_MAX_CHARS),
    greeting_en: ownerText(GREETING_MAX_CHARS, true),
    greeting_es: ownerText(GREETING_MAX_CHARS, true),
    contact: contactSchema,
    suggestions: suggestionsSchema,
  })
  .transform(({ suggestions, ...fields }) => ({ ...fields, suggested_questions: suggestions })) satisfies z.ZodType<
  AssistantInput,
  unknown
>;

const FIELDS: readonly AssistantField[] = ["name", "greeting_en", "greeting_es", "contact"];
const FIELD_ERRORS: readonly FieldError[] = ["tooLong", "hiddenCharacters", "missing", "invalid"];

// The first reason each field can't be saved, from the schema's issues. The
// suggested questions' come from questionErrors, slot by slot.
export function fieldErrorsOf(issues: z.ZodError["issues"]): FieldErrors {
  const errors: FieldErrors = {};
  for (const { path, message } of issues) {
    const field = FIELDS.find((name) => name === path[0]);
    const error = FIELD_ERRORS.find((reason) => reason === message);
    if (field && error) errors[field] ??= error;
  }
  return errors;
}

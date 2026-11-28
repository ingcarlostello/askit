"use server";

import { answerFormSchema, groupIdSchema } from "../uncovered.schemas";
import { answerGroup } from "../uncovered.service";
import type { AnswerField, AnswerFieldError, AnswerState } from "../uncovered.types";

function text(formData: FormData, key: string): string {
  const value = formData.get(key);
  return typeof value === "string" ? value : "";
}

// "Save answer" (design 2h): checks the form, then saves the answer as an FAQ
// through the API with the owner's session, which resolves the group. The id
// comes from the browser, so it is checked here too. The browser then shows
// the group as it is now (use-group-actions).
export async function answerGroupAction(
  groupId: unknown,
  _previous: AnswerState,
  formData: FormData,
): Promise<AnswerState> {
  const values = { question: text(formData, "question"), answer: text(formData, "answer") };
  const id = groupIdSchema.safeParse(groupId);
  if (!id.success) return { status: "error", fieldErrors: {}, formError: { kind: "failed" }, values };

  const parsed = answerFormSchema.safeParse(values);
  if (!parsed.success) {
    const fieldErrors: Partial<Record<AnswerField, AnswerFieldError>> = {};
    for (const issue of parsed.error.issues) {
      const field = issue.path[0];
      if (field === "question" || field === "answer") {
        // The schema only uses keys from AnswerFieldError as messages.
        fieldErrors[field] ??= issue.message as AnswerFieldError;
      }
    }
    return { status: "error", fieldErrors, values };
  }

  const result = await answerGroup(id.data, parsed.data);
  if (!result.ok) return { status: "error", fieldErrors: {}, formError: result.error, values };
  return { status: "saved" };
}

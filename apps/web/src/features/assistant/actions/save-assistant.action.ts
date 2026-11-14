"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { assistantFormSchema } from "../assistant.schemas";
import { saveAssistant } from "../assistant.service";
import type { Assistant, SaveError } from "../assistant.types";

// "Save changes" on the Assistant. The form comes from the browser, so it is
// checked here again with the rules the form shows.
export async function saveAssistantAction(form: unknown): Promise<Result<Assistant, SaveError>> {
  const parsed = assistantFormSchema.safeParse(form);
  if (!parsed.success) return { ok: false, error: "failed" };
  const result = await saveAssistant(parsed.data);
  if (result.ok) refresh();
  return result;
}

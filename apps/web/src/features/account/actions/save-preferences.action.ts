"use server";

import type { Result } from "@/lib/result.types";
import { preferencesSchema } from "../account.schemas";
import { savePreferences } from "../account.service";
import type { AccountSettings } from "../account.types";

// Account's settings, which apply at once (design 2j). The page then moves to
// the new language itself; a new zone shows on the next page it opens.
export async function savePreferencesAction(input: unknown): Promise<Result<AccountSettings, "save">> {
  const parsed = preferencesSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "save" };
  return savePreferences(parsed.data);
}

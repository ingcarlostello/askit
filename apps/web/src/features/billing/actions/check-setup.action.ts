"use server";

import { getLocale } from "next-intl/server";
import type { Result } from "@/lib/result.types";
import { checkSetupSchema } from "../billing.schemas";
import { checkSetup } from "../billing.service";
import type { SetupCheck } from "../billing.types";

// "Setting up your assistant" asks whether the payment came through. Any
// failure only means "ask again".
export async function checkSetupAction(input: unknown): Promise<Result<SetupCheck, "failed">> {
  const parsed = checkSetupSchema.safeParse(input);
  if (!parsed.success) return { ok: false, error: "failed" };
  const result = await checkSetup(parsed.data, await getLocale());
  return result.ok ? result : { ok: false, error: "failed" };
}

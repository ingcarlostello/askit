"use server";

import { getLocale } from "next-intl/server";
import type { Result } from "@/lib/result.types";
import { openPortal } from "../billing.service";

// Billing's "Manage billing", "Keep my plan" and "Update payment": Polar's
// portal address for the signed-in account. It takes nothing from the browser.
export async function openPortalAction(): Promise<Result<string, "failed">> {
  return openPortal(await getLocale());
}

"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { linkAddressSchema } from "../widget-link.schemas";
import { setLinkAddress } from "../widget-link.service";
import type { LinkChangeError, WidgetAndLink } from "../widget-link.types";

// "Save address" on the Public link card (design 2f). It comes from the
// browser, so it's checked here with the API's rules before asking it; the
// page then shows the saved link and its QR.
export async function setLinkAddressAction(address: unknown): Promise<Result<WidgetAndLink, LinkChangeError>> {
  const parsed = linkAddressSchema.safeParse(address);
  if (!parsed.success) return { ok: false, error: "format" };
  const result = await setLinkAddress(parsed.data);
  if (result.ok) refresh();
  return result;
}

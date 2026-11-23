"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { linkEnabledSchema } from "../widget-link.schemas";
import { setLinkEnabled } from "../widget-link.service";
import type { LinkChangeError, WidgetAndLink } from "../widget-link.types";

// The link's switch (design 2f), which applies at once.
export async function setLinkEnabledAction(enabled: unknown): Promise<Result<WidgetAndLink, LinkChangeError>> {
  const parsed = linkEnabledSchema.safeParse(enabled);
  if (!parsed.success) return { ok: false, error: "switch" };
  const result = await setLinkEnabled(parsed.data);
  if (result.ok) refresh();
  return result;
}

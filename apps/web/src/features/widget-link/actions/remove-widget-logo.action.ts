"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { removeWidgetLogo } from "../widget-link.service";
import type { LogoSaveError } from "../widget-link.types";

// The logo removed in the form, on «Guardar cambios» (design 2f).
export async function removeWidgetLogoAction(): Promise<Result<null, LogoSaveError>> {
  const result = await removeWidgetLogo();
  if (result.ok) refresh();
  return result;
}

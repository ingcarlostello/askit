"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { logoFileSchema } from "../widget-link.schemas";
import { uploadWidgetLogo } from "../widget-link.service";
import type { LogoSaveError } from "../widget-link.types";
import { logoFileError } from "../widget-settings.helpers";

// The logo chosen in the form, uploaded first by «Guardar cambios» (design
// 2f). Its new version, or why not.
export async function uploadWidgetLogoAction(data: FormData): Promise<Result<string | null, LogoSaveError>> {
  const parsed = logoFileSchema.safeParse(data.get("file"));
  if (!parsed.success) return { ok: false, error: "save" };
  const error = logoFileError(parsed.data);
  if (error !== null) return { ok: false, error };
  const result = await uploadWidgetLogo(parsed.data);
  if (result.ok) refresh();
  return result;
}

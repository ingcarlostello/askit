"use server";

import { refresh } from "next/cache";
import type { Result } from "@/lib/result.types";
import { widgetSettingsSchema } from "../widget-link.schemas";
import { saveWidgetSettings } from "../widget-link.service";
import type { SettingsSaveError, WidgetSettings } from "../widget-link.types";

// «Guardar cambios» (design 2f): the widget's settings, all at once.
export async function saveWidgetSettingsAction(
  settings: unknown,
): Promise<Result<WidgetSettings, SettingsSaveError>> {
  const parsed = widgetSettingsSchema.safeParse(settings);
  if (!parsed.success) return { ok: false, error: { reason: "save" } };
  const result = await saveWidgetSettings(parsed.data);
  if (result.ok) refresh();
  return result;
}

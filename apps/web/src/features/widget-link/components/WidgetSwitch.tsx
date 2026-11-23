"use client";

import { useTranslations } from "next-intl";
import { Toggle } from "@/components/ui";
import { useWidgetSettings } from "./WidgetSettingsForm";

// The widget's switch (design 2f), saved with the rest of its settings.
export function WidgetSwitch() {
  const t = useTranslations("widgetLink.widget");
  const { form, change, canPublish } = useWidgetSettings();

  return (
    <Toggle
      label={t("switch")}
      checked={form.enabled}
      onCheckedChange={(enabled) => change({ enabled })}
      disabled={!canPublish}
      className="shrink-0"
    />
  );
}

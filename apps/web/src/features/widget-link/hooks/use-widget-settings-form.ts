"use client";

import { useCallback, useState, useTransition } from "react";
import { saveWidgetSettingsAction } from "../actions/save-widget-settings.action";
import type { SettingsNotice, WidgetSettings } from "../widget-link.types";
import { hasUnsavedChanges } from "../widget-settings.helpers";

// The widget's form (design 2f): what the owner changed, all saved at once
// with «Guardar cambios», and what the save said.
export function useWidgetSettingsForm(initial: WidgetSettings) {
  const [saved, setSaved] = useState(initial);
  const [form, setForm] = useState(initial);
  const [notice, setNotice] = useState<SettingsNotice | null>(null);
  const [isSaving, startSaving] = useTransition();
  const closeNotice = useCallback(() => setNotice(null), []);

  function change(changes: Partial<WidgetSettings>) {
    setForm((current) => ({ ...current, ...changes }));
    setNotice(null);
  }

  function save() {
    startSaving(async () => {
      const result = await saveWidgetSettingsAction(form);
      if (result.ok) {
        setSaved(result.value);
        setForm(result.value);
        setNotice({ kind: "saved" });
      } else if (result.error.reason === "site") {
        setNotice({ kind: "siteRefused", site: form.allowed_origins[result.error.index] ?? "" });
      } else {
        setNotice({ kind: "failed" });
      }
    });
  }

  return { form, change, save, isSaving, isDirty: hasUnsavedChanges(form, saved), notice, closeNotice };
}

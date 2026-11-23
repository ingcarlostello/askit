"use client";

import { useCallback, useEffect, useState, useTransition } from "react";
import { logoPath } from "@/components/visitor/visitor.helpers";
import { removeWidgetLogoAction } from "../actions/remove-widget-logo.action";
import { saveWidgetSettingsAction } from "../actions/save-widget-settings.action";
import { uploadWidgetLogoAction } from "../actions/upload-widget-logo.action";
import type { LogoChange, SettingsNotice, WidgetSettings } from "../widget-link.types";
import { hasUnsavedChanges } from "../widget-settings.helpers";

type SavedWidget = { settings: WidgetSettings; publicKey: string; logoVersion: string | null };

// The widget's form (design 2f): what the owner changed, saved at once with
// «Guardar cambios» (the logo first, then the rest), and what the save said.
export function useWidgetSettingsForm({ settings: initial, publicKey, logoVersion }: SavedWidget) {
  const [saved, setSaved] = useState(initial);
  const [form, setForm] = useState(initial);
  const [savedLogo, setSavedLogo] = useState(logoVersion);
  const [logo, setLogo] = useState<LogoChange>({ kind: "keep" });
  const [notice, setNotice] = useState<SettingsNotice | null>(null);
  const [isSaving, startSaving] = useTransition();
  const closeNotice = useCallback(() => setNotice(null), []);

  // A chosen file shows from the browser until it's saved or replaced.
  useEffect(() => {
    if (logo.kind !== "upload") return;
    return () => URL.revokeObjectURL(logo.url);
  }, [logo]);

  function change(changes: Partial<WidgetSettings>) {
    setForm((current) => ({ ...current, ...changes }));
    setNotice(null);
  }

  function changeLogo(file: File | null) {
    if (file !== null) setLogo({ kind: "upload", file, url: URL.createObjectURL(file) });
    else setLogo(savedLogo === null ? { kind: "keep" } : { kind: "remove" });
    setNotice(null);
  }

  // The logo first: if it's refused, nothing else is saved.
  async function saveLogo(): Promise<boolean> {
    if (logo.kind === "keep") return true;
    const result = logo.kind === "upload" ? await uploadWidgetLogoAction(logoForm(logo.file)) : await removeWidgetLogoAction();
    if (!result.ok) {
      setNotice(result.error === "save" ? { kind: "failed" } : { kind: "logoRefused", error: result.error });
      return false;
    }
    setSavedLogo(result.value);
    setLogo({ kind: "keep" });
    return true;
  }

  function save() {
    startSaving(async () => {
      if (!(await saveLogo())) return;
      if (hasUnsavedChanges(form, saved)) {
        const result = await saveWidgetSettingsAction(form);
        if (!result.ok) {
          const { error } = result;
          const site = error.reason === "site" ? form.allowed_origins[error.index] : undefined;
          setNotice(site === undefined ? { kind: "failed" } : { kind: "siteRefused", site });
          return;
        }
        setSaved(result.value);
        setForm(result.value);
      }
      setNotice({ kind: "saved" });
    });
  }

  const logoSrc =
    logo.kind === "upload"
      ? logo.url
      : logo.kind === "keep" && savedLogo !== null
        ? logoPath({ public_key: publicKey, version: savedLogo })
        : null;
  return {
    form,
    change,
    logoSrc,
    changeLogo,
    save,
    isSaving,
    isDirty: hasUnsavedChanges(form, saved) || logo.kind !== "keep",
    notice,
    closeNotice,
  };
}

// A server action takes a file inside a form.
function logoForm(file: File): FormData {
  const data = new FormData();
  data.set("file", file);
  return data;
}

"use client";

import { useTranslations } from "next-intl";
import { createContext, use, useState, type ReactNode } from "react";
import { Toast } from "@/components/ui";
import { useWidgetSettingsForm } from "../hooks/use-widget-settings-form";
import type { WidgetPreviewContent, WidgetSettings } from "../widget-link.types";
import { shownSite } from "../widget-settings.helpers";

type SettingsForm = ReturnType<typeof useWidgetSettingsForm> & {
  // Without a name the business can't publish yet (design 2f).
  canPublish: boolean;
  // Local sites too, as on a development machine.
  allowLocalSites: boolean;
  preview: WidgetPreviewContent;
};

const SettingsFormContext = createContext<SettingsForm | null>(null);

type WidgetSettingsFormProps = {
  saved: WidgetSettings;
  publicKey: string;
  logoVersion: string | null;
  canPublish: boolean;
  allowLocalSites: boolean;
  preview: WidgetPreviewContent;
  children: ReactNode;
};

// What the widget's cards, its preview and «Guardar cambios» share: one form,
// saved at once, and the toast that says how it went (design 2f). A context
// for this section only (rules, 11).
export function WidgetSettingsForm({
  saved,
  publicKey,
  logoVersion,
  preview,
  children,
  ...section
}: WidgetSettingsFormProps) {
  const t = useTranslations("widgetLink");
  const settings = useWidgetSettingsForm({ settings: saved, publicKey, logoVersion });
  const { notice, closeNotice } = settings;
  // Saving refreshes the page, which asks for the questions again; they don't
  // change with the widget, so the first answer stays and nothing reloads.
  const [questions] = useState(preview.questions);

  return (
    <SettingsFormContext value={{ ...settings, ...section, preview: { ...preview, questions } }}>
      {children}
      <Toast
        open={notice !== null}
        onClose={closeNotice}
        tone={notice?.kind === "saved" ? "default" : "error"}
        above="bottomBarActions"
      >
        {notice?.kind === "siteRefused"
          ? t("sites.errors.invalid", { value: shownSite(notice.site) })
          : notice?.kind === "logoRefused"
            ? t(`look.logoErrors.${notice.error}`)
            : notice && t(`save.${notice.kind}`)}
      </Toast>
    </SettingsFormContext>
  );
}

export function useWidgetSettings(): SettingsForm {
  const settings = use(SettingsFormContext);
  if (!settings) throw new Error("useWidgetSettings must be used inside WidgetSettingsForm");
  return settings;
}

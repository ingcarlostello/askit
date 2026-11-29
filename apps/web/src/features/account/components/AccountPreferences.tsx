"use client";

import { useTranslations } from "next-intl";
import { Toast } from "@/components/ui";
import type { PreferencesInput, ZoneGroup } from "../account.types";
import { useAccountPreferences } from "../hooks/use-account-preferences";
import { AppearanceCard } from "./AppearanceCard";
import { LanguageZoneCard } from "./LanguageZoneCard";

type AccountPreferencesProps = {
  initial: PreferencesInput;
  zoneGroups: ZoneGroup[];
  detectedZone: string | null;
};

// Account's two cards of settings (design 2j), the language and time zone and
// the look, which share their settings and one toast.
export function AccountPreferences({ initial, zoneGroups, detectedZone }: AccountPreferencesProps) {
  const t = useTranslations("account");
  const { preferences, save, isSaving, notice, closeNotice } = useAccountPreferences(initial);

  return (
    <>
      <LanguageZoneCard
        preferences={preferences}
        onChange={save}
        isSaving={isSaving}
        zoneGroups={zoneGroups}
        detectedZone={detectedZone}
      />
      <AppearanceCard preferences={preferences} onChange={save} />
      <Toast
        open={notice !== null}
        onClose={closeNotice}
        tone={notice === "failed" ? "error" : "default"}
        above="bottomBar"
      >
        {notice !== null && t(`notices.${notice}`)}
      </Toast>
    </>
  );
}

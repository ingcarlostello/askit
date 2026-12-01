"use client";

import type { PreferencesChange, PreferencesInput, ZoneGroup } from "../account.types";
import { useDashboardPreferences } from "../hooks/use-dashboard-preferences";
import { AppearanceCard } from "./AppearanceCard";
import { LanguageZoneCard } from "./LanguageZoneCard";

type AccountPreferencesProps = {
  initial: PreferencesInput;
  zoneGroups: ZoneGroup[];
  detectedZone: string | null;
};

// Account's two cards of settings (design 2j), the language and time zone and
// the look. They show and save the dashboard's one copy of the settings, which
// the header's switchers change too (DashboardPreferences), and say each save
// in its toast. `initial` is this page's own read, for a dashboard that
// couldn't read them.
export function AccountPreferences({ initial, zoneGroups, detectedZone }: AccountPreferencesProps) {
  const dashboard = useDashboardPreferences();
  const preferences = dashboard.preferences ?? initial;
  const save = (change: PreferencesChange) => dashboard.save(change, { base: initial, isAnnounced: true });

  return (
    <>
      <LanguageZoneCard
        preferences={preferences}
        onChange={save}
        isSaving={dashboard.isSaving}
        zoneGroups={zoneGroups}
        detectedZone={detectedZone}
      />
      <AppearanceCard preferences={preferences} onChange={save} />
    </>
  );
}
